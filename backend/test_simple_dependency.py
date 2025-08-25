#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化的依赖管理测试
"""

import sys
import os
import logging

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from models import db
from models import FlowInstance, FlowNode, FlowEdge
from services.flow_execution_service import FlowExecutionService
from utils.redis_manager import get_redis_manager

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_dependency_check():
    """
    测试依赖检查逻辑
    """
    logger.info("开始测试依赖检查逻辑...")
    
    try:
        # 清理可能存在的测试数据
        from models import FlowInstance, FlowNode, FlowEdge, FlowExecution, NodeExecution
        
        # 删除所有可能存在的NodeExecution记录（包括execution_id为None的）
        from sqlalchemy import text
        db.session.execute(text("DELETE FROM node_executions WHERE execution_id IS NULL OR execution_id = 'test_execution'"))
        
        # 删除可能存在的测试执行记录
        existing_exec = FlowExecution.query.get("test_execution")
        if existing_exec:
            db.session.delete(existing_exec)
        
        db.session.commit()
        
        # 创建流程实例
        instance = FlowInstance(
            name="简单依赖测试",
            description="测试依赖检查",
            canvas_data={}
        )
        db.session.add(instance)
        db.session.flush()
        
        # 创建节点A
        node_a = FlowNode(
            instance_id=instance.id,
            canvas_id="node_a",
            node_type="csv_import",
            label="节点A",
            position={"x": 100, "y": 100},
            parameters={},
            input_schema={},
            output_schema={"x": {"type": "dataframe"}}
        )
        db.session.add(node_a)
        
        # 创建节点B
        node_b = FlowNode(
            instance_id=instance.id,
            canvas_id="node_b",
            node_type="data_cleaning",
            label="节点B",
            position={"x": 300, "y": 100},
            parameters={},
            input_schema={"data": {"type": "dataframe", "required": True}},
            output_schema={"cleaned_data": {"type": "dataframe"}}
        )
        db.session.add(node_b)
        
        db.session.flush()
        
        # 创建连线：A -> B
        edge = FlowEdge(
            instance_id=instance.id,
            source_node_id=node_a.id,
            target_node_id=node_b.id,
            source_port="x",
            target_port="data",
            data_type="dataframe",
            is_required=True,
            canvas_id="edge_a_b"
        )
        db.session.add(edge)
        db.session.commit()
        
        # 创建执行服务
        execution_service = FlowExecutionService()
        
        # 测试依赖检查
        logger.info("测试节点B的依赖检查（应该失败，因为A还没执行）")
        try:
            has_deps = execution_service._check_node_dependencies("test_execution", node_b.id)
            
            if not has_deps:
                logger.info("✓ 依赖检查正确：节点B依赖节点A，A未执行时B不能执行")
            else:
                logger.error("✗ 依赖检查错误：节点B不应该能执行")
                return False
        except Exception as e:
            logger.error(f"依赖检查异常: {str(e)}")
            import traceback
            logger.error(f"异常详情: {traceback.format_exc()}")
            return False
        
        # 创建流程执行记录
        from models import FlowExecution
        # 先检查是否已存在
        existing_exec = FlowExecution.query.get("test_execution")
        if existing_exec:
            db.session.delete(existing_exec)
            db.session.flush()
        
        flow_exec = FlowExecution(
            id="test_execution",
            instance_id=instance.id,
            execution_status="running",
            variables={}
        )
        db.session.add(flow_exec)
        db.session.flush()
        
        # 模拟节点A执行完成
        redis_manager = get_redis_manager()
        redis_manager.set_node_variables("test_execution", node_a.id, {
            "x": {"type": "dataframe", "rows": 100}
        })
        
        # 模拟节点A的执行记录
        from models import NodeExecution
        # 先检查是否已存在
        existing_node_exec = NodeExecution.query.filter_by(
            execution_id="test_execution", node_id=node_a.id
        ).first()
        if existing_node_exec:
            db.session.delete(existing_node_exec)
            db.session.flush()
        
        node_exec_a = NodeExecution(
            execution_id="test_execution",
            node_id=node_a.id,
            node_status="success",
            input_data={},
            output_data={"x": {"type": "dataframe", "rows": 100}}
        )
        db.session.add(node_exec_a)
        
        # 设置Redis中的节点状态
        redis_manager.set_node_status(node_a.id, "test_execution", {
            "status": "success",
            "output": {"x": {"type": "dataframe", "rows": 100}}
        })
        
        db.session.commit()
        
        logger.info("测试节点B的依赖检查（应该成功，因为A已执行）")
        has_deps = execution_service._check_node_dependencies("test_execution", node_b.id)
        
        if has_deps:
            logger.info("✓ 依赖检查正确：节点A执行完成后，节点B可以执行")
        else:
            logger.error("✗ 依赖检查错误：节点B应该能执行")
            return False
        
        # 测试输入解析
        logger.info("测试节点B的输入解析")
        inputs = execution_service._resolve_node_inputs("test_execution", node_b.id)
        
        if "data" in inputs:
            logger.info(f"✓ 输入解析正确：节点B获得输入 {inputs}")
        else:
            logger.error("✗ 输入解析错误：节点B没有获得输入")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"依赖检查测试异常: {str(e)}")
        return False


def test_lock_mechanism():
    """
    测试锁机制
    """
    logger.info("开始测试锁机制...")
    
    try:
        redis_manager = get_redis_manager()
        
        # 测试获取锁
        resource_id = "test_resource"
        execution_id = "test_execution"
        
        # 第一次获取锁应该成功
        result1 = redis_manager.acquire_lock(resource_id, execution_id, timeout=10)
        if result1:
            logger.info("✓ 第一次获取锁成功")
        else:
            logger.error("✗ 第一次获取锁失败")
            return False
        
        # 第二次获取同一个锁应该失败
        result2 = redis_manager.acquire_lock(resource_id, "other_execution", timeout=10)
        if not result2:
            logger.info("✓ 第二次获取锁被正确阻止")
        else:
            logger.error("✗ 第二次获取锁应该失败")
            return False
        
        # 释放锁
        result3 = redis_manager.release_lock(resource_id, execution_id)
        if result3:
            logger.info("✓ 释放锁成功")
        else:
            logger.error("✗ 释放锁失败")
            return False
        
        # 释放后再次获取应该成功
        result4 = redis_manager.acquire_lock(resource_id, "other_execution", timeout=10)
        if result4:
            logger.info("✓ 释放后再次获取锁成功")
            # 清理
            redis_manager.release_lock(resource_id, "other_execution")
        else:
            logger.error("✗ 释放后再次获取锁失败")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"锁机制测试异常: {str(e)}")
        return False


def main():
    """
    主测试函数
    """
    logger.info("开始简化依赖管理测试")
    logger.info("=" * 50)
    
    # 创建应用上下文
    app = create_app('testing')
    
    with app.app_context():
        # 创建数据库表
        db.create_all()
        
        # 清理Redis
        redis_manager = get_redis_manager()
        redis_manager.clear_all()
        
        test_results = []
        
        # 测试1：依赖检查
        logger.info("\n测试1：依赖检查逻辑")
        logger.info("-" * 30)
        result1 = test_dependency_check()
        test_results.append(('依赖检查逻辑', result1))
        
        # 测试2：锁机制
        logger.info("\n测试2：锁机制")
        logger.info("-" * 30)
        result2 = test_lock_mechanism()
        test_results.append(('锁机制', result2))
        
        # 汇总结果
        logger.info("\n" + "=" * 50)
        logger.info("测试结果汇总")
        logger.info("=" * 50)
        
        passed = 0
        total = len(test_results)
        
        for test_name, result in test_results:
            status = "✓ 通过" if result else "✗ 失败"
            logger.info(f"{test_name}: {status}")
            if result:
                passed += 1
        
        logger.info(f"\n总测试数: {total}")
        logger.info(f"通过: {passed}")
        logger.info(f"失败: {total - passed}")
        logger.info(f"成功率: {passed/total*100:.1f}%")
        
        if passed == total:
            logger.info("\n🎉 所有测试通过！")
            return True
        else:
            logger.warning(f"\n⚠️  有 {total - passed} 个测试失败！")
            return False


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)