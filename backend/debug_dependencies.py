#!/usr/bin/env python3
"""
节点依赖诊断工具
用于分析"节点依赖未满足"的具体原因
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import db, FlowInstance, FlowExecution, NodeExecution
from utils.redis_manager import get_redis_manager
from app import create_app
import json

def diagnose_node_dependencies(execution_id=None, node_id=None):
    """诊断节点依赖问题"""
    
    app = create_app()
    with app.app_context():
        redis_manager = get_redis_manager()
        
        # 如果没有指定execution_id，查找最新的执行记录
        if not execution_id:
            latest_execution = FlowExecution.query.order_by(FlowExecution.create_time.desc()).first()
            if not latest_execution:
                print("❌ 没有找到任何执行记录")
                return
            execution_id = latest_execution.id
            print(f"🔍 使用最新的执行记录: {execution_id}")
        
        # 获取执行记录
        execution = FlowExecution.query.get(execution_id)
        if not execution:
            print(f"❌ 执行记录不存在: {execution_id}")
            return
            
        print(f"📋 执行记录信息:")
        print(f"   ID: {execution.id}")
        print(f"   状态: {execution.execution_status}")
        print(f"   实例ID: {execution.instance_id}")
        print(f"   创建时间: {execution.create_time}")
        
        # 获取流程实例
        instance = FlowInstance.query.get(execution.instance_id)
        if not instance or not instance.flow_data:
            print(f"❌ 流程实例不存在或无数据: {execution.instance_id}")
            return
            
        flow_data = instance.flow_data
        nodes = flow_data.get("nodes", [])
        edges = flow_data.get("edges", [])
        
        print(f"\n📊 流程数据概览:")
        print(f"   节点数量: {len(nodes)}")
        print(f"   连线数量: {len(edges)}")
        
        # 获取所有节点执行记录
        node_executions = NodeExecution.query.filter_by(execution_id=execution_id).all()
        execution_status = {ne.node_canvas_id: ne.node_status for ne in node_executions}
        
        print(f"\n🔄 节点执行状态:")
        for node in nodes:
            node_id_current = node["id"]
            status = execution_status.get(node_id_current, "未知")
            node_label = node.get("text", node["data"]["type"])
            print(f"   {node_id_current} ({node_label}): {status}")
        
        # 分析每个节点的依赖
        print(f"\n🔗 节点依赖分析:")
        for node in nodes:
            node_id_current = node["id"]
            node_label = node.get("text", node["data"]["type"])
            
            # 查找输入连线
            incoming_edges = [edge for edge in edges if edge.get("to") == node_id_current]
            
            if not incoming_edges:
                print(f"   ✅ {node_id_current} ({node_label}): 无依赖")
                continue
                
            print(f"   🔍 {node_id_current} ({node_label}): 有 {len(incoming_edges)} 个依赖")
            
            all_deps_satisfied = True
            for edge in incoming_edges:
                source_node_id = edge.get("from")
                from_port = edge.get("fromPort")
                to_port = edge.get("toPort")
                
                # 检查源节点状态
                source_status = execution_status.get(source_node_id, "未知")
                source_node = next((n for n in nodes if n["id"] == source_node_id), None)
                source_label = source_node.get("text", source_node["data"]["type"]) if source_node else "未知"
                
                print(f"      📌 依赖: {source_node_id} ({source_label}).{from_port} -> {to_port}")
                print(f"         源节点状态: {source_status}")
                
                if source_status != "success":
                    print(f"         ❌ 源节点未成功执行")
                    all_deps_satisfied = False
                    continue
                
                # 检查输出数据
                source_output = redis_manager.get_node_variables(execution_id, source_node_id)
                if not source_output:
                    print(f"         ❌ 源节点无输出数据")
                    all_deps_satisfied = False
                    continue
                    
                print(f"         📦 源节点输出数据键: {list(source_output.keys())}")
                
                if from_port and from_port not in source_output:
                    print(f"         ❌ 缺少输出端口: {from_port}")
                    all_deps_satisfied = False
                else:
                    print(f"         ✅ 输出端口存在: {from_port}")
            
            if all_deps_satisfied:
                print(f"   ✅ {node_id_current} ({node_label}): 所有依赖已满足")
            else:
                print(f"   ❌ {node_id_current} ({node_label}): 依赖未满足")
        
        # 如果指定了特定节点，提供详细分析
        if node_id:
            print(f"\n🎯 详细分析节点: {node_id}")
            target_node = next((n for n in nodes if n["id"] == node_id), None)
            if not target_node:
                print(f"❌ 节点不存在: {node_id}")
                return
                
            incoming_edges = [edge for edge in edges if edge.get("to") == node_id]
            if not incoming_edges:
                print(f"✅ 节点无依赖，可以执行")
                return
                
            for edge in incoming_edges:
                source_node_id = edge.get("from")
                from_port = edge.get("fromPort")
                to_port = edge.get("toPort")
                
                print(f"\n🔗 连线详情: {source_node_id}.{from_port} -> {node_id}.{to_port}")
                
                # 源节点执行记录
                source_execution = NodeExecution.query.filter_by(
                    execution_id=execution_id, node_canvas_id=source_node_id
                ).first()
                
                if not source_execution:
                    print(f"❌ 源节点执行记录不存在")
                    continue
                    
                print(f"📋 源节点执行记录:")
                print(f"   状态: {source_execution.node_status}")
                print(f"   开始时间: {source_execution.started_at}")
                print(f"   结束时间: {source_execution.completed_at}")
                if source_execution.error_message:
                    print(f"   错误信息: {source_execution.error_message}")
                
                # Redis数据
                source_output = redis_manager.get_node_variables(execution_id, source_node_id)
                if source_output:
                    print(f"📦 Redis输出数据:")
                    for key, value in source_output.items():
                        if isinstance(value, dict) and "object_name" in value:
                            print(f"   {key}: MinIO引用 -> {value['object_name']}")
                        else:
                            print(f"   {key}: {type(value)} ({str(value)[:100]}...)")
                else:
                    print(f"❌ Redis中无输出数据")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="诊断节点依赖问题")
    parser.add_argument("--execution-id", help="执行ID")
    parser.add_argument("--node-id", help="特定节点ID")
    
    args = parser.parse_args()
    
    diagnose_node_dependencies(args.execution_id, args.node_id)