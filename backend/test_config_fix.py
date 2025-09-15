#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试配置参数传递修复
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.node_execution_engine import NodeExecutionEngine
import pandas as pd

def test_excel_import_config():
    """
    测试Excel导入节点的配置参数传递
    """
    print("=== 测试Excel导入节点配置参数传递 ===")
    
    engine = NodeExecutionEngine()
    
    # 模拟flow_execution_service.py中的配置合并过程
    node_options = {
        "inputs": [],
        "outputs": []
    }
    
    # 模拟从flow_data.json中获取的配置
    node_config = {
        "bucket": "ai-instance-files",
        "object_name": "test_file.xlsx",
        "file_name": "test_file.xlsx",
        "sheet_name": "Sheet1"
    }
    
    # 合并配置（config优先级更高）
    merged_options = {**node_options, **node_config}
    
    print(f"node_options: {node_options}")
    print(f"node_config: {node_config}")
    print(f"merged_options: {merged_options}")
    
    try:
        # 测试新的execute_node方法
        success, message, output_data = engine.execute_node(
            node_id="test_excel_import",
            node_type="excel_import",
            node_label="测试Excel导入",
            input_data={},
            node_options=node_options,
            config=merged_options
        )
        
        print(f"\n执行结果:")
        print(f"成功: {success}")
        print(f"消息: {message}")
        print(f"输出数据键: {list(output_data.keys()) if isinstance(output_data, dict) else 'N/A'}")
        
        # 检查是否正确获取到了配置参数
        if "缺少object_name参数" not in message:
            print("✅ 配置参数传递修复成功！")
        else:
            print("❌ 配置参数传递仍有问题")
            
    except Exception as e:
        print(f"测试过程中出现异常: {str(e)}")
        import traceback
        traceback.print_exc()

def test_data_completion_config():
    """
    测试数据补全节点的配置参数传递
    """
    print("\n=== 测试数据补全节点配置参数传递 ===")
    
    engine = NodeExecutionEngine()
    
    # 创建测试DataFrame
    test_df = pd.DataFrame({
        'A': [1, 2, None, 4, 5],
        'B': [10, None, 30, 40, 50],
        'C': ['x', 'y', 'z', 'x', 'y']
    })
    
    node_options = {
        "inputs": [],
        "outputs": []
    }
    
    node_config = {
        "method": "mean",
        "handle_columns": "A,B"
    }
    
    merged_options = {**node_options, **node_config}
    
    try:
        success, message, output_data = engine.execute_node(
            node_id="test_data_completion",
            node_type="data_completion",
            node_label="测试数据补全",
            input_data={'data': test_df},
            node_options=node_options,
            config=merged_options
        )
        
        print(f"执行结果:")
        print(f"成功: {success}")
        print(f"消息: {message}")
        print(f"输出数据键: {list(output_data.keys()) if isinstance(output_data, dict) else 'N/A'}")
        
        if success:
            print("✅ 数据补全节点配置参数传递正常！")
        else:
            print("❌ 数据补全节点仍有问题")
            
    except Exception as e:
        print(f"测试过程中出现异常: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_excel_import_config()
    test_data_completion_config()
    print("\n=== 测试完成 ===")