#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统功能测试脚本

验证AI机器学习低代码设计器后端系统的核心功能
"""

import sys
import logging
from datetime import datetime

# 配置日志
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def test_imports():
    """
    测试所有模块导入
    """
    logger.info("开始测试模块导入...")

    try:
        # 测试配置模块
        from config import get_config, get_redis_config, get_websocket_config

        logger.info("✓ 配置模块导入成功")

        # 测试数据库模块
        from models import db
        from models import (
            FlowInstance,
            FlowNode,
            FlowEdge,
            FlowExecution,
            NodeExecution,
            NodeType,
        )

        logger.info("✓ 数据库模型导入成功")

        # 测试服务模块
        from services.flow_instance_service import FlowInstanceService
        from services.flow_execution_service import FlowExecutionService
        from services.node_execution_engine import NodeExecutionEngine

        logger.info("✓ 服务模块导入成功")

        # 测试工具模块
        from utils.redis_manager import RedisManager, get_redis_manager
        from utils.response import success_response, error_response
        from utils.auth import require_auth, get_current_user

        logger.info("✓ 工具模块导入成功")

        # 测试路由模块
        from routes import register_blueprints
        from routes.flow_instances import flow_instances_bp
        from routes.flow_executions import flow_executions_bp
        from routes.node_types import node_types_bp

        logger.info("✓ 路由模块导入成功")

        # 测试WebSocket模块
        from websocket import init_websocket, get_websocket_manager

        logger.info("✓ WebSocket模块导入成功")

        # 测试主应用模块
        from app import create_app, create_socketio_app

        logger.info("✓ 主应用模块导入成功")

        return True

    except ImportError as e:
        logger.error(f"✗ 模块导入失败: {str(e)}")
        return False
    except Exception as e:
        logger.error(f"✗ 导入测试异常: {str(e)}")
        return False


def test_configuration():
    """
    测试配置功能
    """
    logger.info("开始测试配置功能...")

    try:
        from config import get_config, get_redis_config, get_websocket_config

        # 测试基础配置
        config = get_config("development")
        assert hasattr(config, "SECRET_KEY")
        assert hasattr(config, "SQLALCHEMY_DATABASE_URI")
        logger.info("✓ 基础配置测试通过")

        # 测试Redis配置
        redis_config = get_redis_config()
        assert "host" in redis_config
        assert "port" in redis_config
        assert "db_task_queue" in redis_config
        logger.info("✓ Redis配置测试通过")

        # 测试WebSocket配置
        ws_config = get_websocket_config()
        assert "enabled" in ws_config
        assert "cors_allowed_origins" in ws_config
        logger.info("✓ WebSocket配置测试通过")

        return True

    except Exception as e:
        logger.error(f"✗ 配置测试失败: {str(e)}")
        return False


def test_data_models():
    """
    测试数据模型
    """
    logger.info("开始测试数据模型...")

    try:
        from models import (
            FlowInstance,
            FlowNode,
            FlowEdge,
            FlowExecution,
            NodeExecution,
            NodeType,
        )

        # 测试模型类是否正确定义
        assert hasattr(FlowInstance, "to_dict")
        assert hasattr(FlowNode, "to_dict")
        assert hasattr(FlowEdge, "to_dict")
        assert hasattr(FlowExecution, "to_dict")
        assert hasattr(NodeExecution, "to_dict")
        assert hasattr(NodeType, "to_dict")
        logger.info("✓ 数据模型方法测试通过")

        # 测试模型关系
        assert hasattr(FlowInstance, "nodes")
        assert hasattr(FlowInstance, "edges")
        assert hasattr(FlowInstance, "executions")
        logger.info("✓ 数据模型关系测试通过")

        return True

    except Exception as e:
        logger.error(f"✗ 数据模型测试失败: {str(e)}")
        return False


def test_services():
    """
    测试服务类
    """
    logger.info("开始测试服务类...")

    try:
        from services.flow_instance_service import FlowInstanceService
        from services.flow_execution_service import FlowExecutionService
        from services.node_execution_engine import NodeExecutionEngine

        # 测试服务类实例化
        flow_instance_service = FlowInstanceService()
        flow_execution_service = FlowExecutionService()
        node_execution_engine = NodeExecutionEngine()

        # 测试服务类方法
        assert hasattr(flow_instance_service, "create_instance")
        assert hasattr(flow_instance_service, "get_instance")
        assert hasattr(flow_instance_service, "update_instance")
        assert hasattr(flow_instance_service, "delete_instance")
        logger.info("✓ FlowInstanceService测试通过")

        assert hasattr(flow_execution_service, "start_flow_execution")
        assert hasattr(flow_execution_service, "stop_flow_execution")
        assert hasattr(flow_execution_service, "get_execution_status")
        logger.info("✓ FlowExecutionService测试通过")

        assert hasattr(node_execution_engine, "execute_node")
        assert hasattr(node_execution_engine, "get_supported_node_types")
        logger.info("✓ NodeExecutionEngine测试通过")

        return True

    except Exception as e:
        logger.error(f"✗ 服务类测试失败: {str(e)}")
        return False


def test_redis_manager():
    """
    测试Redis管理器
    """
    logger.info("开始测试Redis管理器...")

    try:
        from utils.redis_manager import RedisManager, get_redis_manager

        # 测试Redis管理器实例化
        redis_manager = get_redis_manager()

        # 测试Redis管理器方法
        assert hasattr(redis_manager, "health_check")
        assert hasattr(redis_manager, "set_execution_status")
        assert hasattr(redis_manager, "get_execution_status")
        assert hasattr(redis_manager, "acquire_lock")
        assert hasattr(redis_manager, "release_lock")
        logger.info("✓ Redis管理器方法测试通过")

        # 注意：这里不进行实际的Redis连接测试，因为可能没有Redis服务
        logger.info("✓ Redis管理器结构测试通过")

        return True

    except Exception as e:
        logger.error(f"✗ Redis管理器测试失败: {str(e)}")
        return False


def test_api_routes():
    """
    测试API路由
    """
    logger.info("开始测试API路由...")

    try:
        from routes import register_blueprints
        from routes.flow_instances import flow_instances_bp
        from routes.flow_executions import flow_executions_bp
        from routes.node_types import node_types_bp

        # 测试蓝图对象
        assert flow_instances_bp.name == "flow_instances"
        assert flow_executions_bp.name == "flow_executions"
        assert node_types_bp.name == "node_types"
        logger.info("✓ API蓝图测试通过")

        # 测试路由注册函数
        assert callable(register_blueprints)
        logger.info("✓ 路由注册函数测试通过")

        return True

    except Exception as e:
        logger.error(f"✗ API路由测试失败: {str(e)}")
        return False


def test_websocket():
    """
    测试WebSocket功能
    """
    logger.info("开始测试WebSocket功能...")

    try:
        from websocket import init_websocket, get_websocket_manager
        from websocket.events import WebSocketManager

        # 测试WebSocket管理器类
        assert hasattr(WebSocketManager, "broadcast_flow_status_update")
        assert hasattr(WebSocketManager, "broadcast_node_status_update")
        assert hasattr(WebSocketManager, "get_connection_stats")
        logger.info("✓ WebSocket管理器类测试通过")

        # 测试初始化函数
        assert callable(init_websocket)
        logger.info("✓ WebSocket初始化函数测试通过")

        return True

    except Exception as e:
        logger.error(f"✗ WebSocket功能测试失败: {str(e)}")
        return False


def test_app_creation():
    """
    测试应用创建
    """
    logger.info("开始测试应用创建...")

    try:
        from app import create_app, create_socketio_app

        # 测试Flask应用创建
        app = create_app("testing")
        assert app is not None
        assert app.config["DEBUG"] is True
        logger.info("✓ Flask应用创建测试通过")

        # 测试应用创建函数
        assert callable(create_socketio_app)
        logger.info("✓ SocketIO应用创建函数测试通过")

        return True

    except Exception as e:
        logger.error(f"✗ 应用创建测试失败: {str(e)}")
        return False


def test_code_quality():
    """
    测试代码质量
    """
    logger.info("开始测试代码质量...")

    try:
        # 检查关键模块的抽象设计
        from services.flow_instance_service import FlowInstanceService
        from services.flow_execution_service import FlowExecutionService
        from services.node_execution_engine import NodeExecutionEngine, BaseNodeExecutor
        from utils.redis_manager import RedisManager
        from websocket.events import WebSocketManager

        # 检查抽象基类
        assert hasattr(BaseNodeExecutor, "__abstractmethod__") or hasattr(
            BaseNodeExecutor, "execute"
        )
        logger.info("✓ 抽象基类设计测试通过")

        # 检查服务类的单一职责
        flow_service_methods = [
            m for m in dir(FlowInstanceService) if not m.startswith("_")
        ]
        execution_service_methods = [
            m for m in dir(FlowExecutionService) if not m.startswith("_")
        ]

        # 确保方法数量合理（不超过20个公共方法）
        assert len(flow_service_methods) <= 20
        assert len(execution_service_methods) <= 20
        logger.info("✓ 服务类职责分离测试通过")

        # 检查配置管理
        from config import get_config, get_redis_config, get_websocket_config

        config = get_config()
        assert hasattr(config, "REDIS_HOST")
        assert hasattr(config, "WEBSOCKET_ENABLED")
        logger.info("✓ 配置管理测试通过")

        return True

    except Exception as e:
        logger.error(f"✗ 代码质量测试失败: {str(e)}")
        return False


def run_all_tests():
    """
    运行所有测试
    """
    logger.info("=" * 60)
    logger.info("AI机器学习低代码设计器后端系统测试")
    logger.info(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 60)

    tests = [
        ("模块导入", test_imports),
        ("配置功能", test_configuration),
        ("数据模型", test_data_models),
        ("服务类", test_services),
        ("Redis管理器", test_redis_manager),
        ("API路由", test_api_routes),
        ("WebSocket功能", test_websocket),
        ("应用创建", test_app_creation),
        ("代码质量", test_code_quality),
    ]

    passed = 0
    failed = 0

    for test_name, test_func in tests:
        logger.info(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if test_func():
                passed += 1
                logger.info(f"✓ {test_name} 测试通过")
            else:
                failed += 1
                logger.error(f"✗ {test_name} 测试失败")
        except Exception as e:
            failed += 1
            logger.error(f"✗ {test_name} 测试异常: {str(e)}")

    logger.info("\n" + "=" * 60)
    logger.info("测试结果汇总")
    logger.info("=" * 60)
    logger.info(f"总测试数: {len(tests)}")
    logger.info(f"通过: {passed}")
    logger.info(f"失败: {failed}")
    logger.info(f"成功率: {passed/len(tests)*100:.1f}%")

    if failed == 0:
        logger.info("\n🎉 所有测试通过！系统功能正常！")
        return True
    else:
        logger.warning(f"\n⚠️  有 {failed} 个测试失败，请检查相关功能！")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
