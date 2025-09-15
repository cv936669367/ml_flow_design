#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试Excel导入和数据补全修复
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.node_execution_engine import NodeExecutionEngine
from services.minio_storage_service import MinIOStorageService
import pandas as pd

def test_excel_import_and_data_completion():
    """
    测试Excel导入和数据补全的完整流程
    """
    print("=== 测试Excel导入和数据补全修复 ===")
    
    # 创建执行引擎
    engine = NodeExecutionEngine()
    
    # 测试Excel导入节点
    print("\n1. 测试Excel导入节点")
    excel_config = {
        'bucket': 'ai-instance-files',
        'object_name': '6f1f0caf03e04766bf707a65e65dd7be/node_1757904204343_2lfotndgn/训练数据.xlsx',
        'file_name': '训练数据.xlsx',
        'sheet_name': 'Sheet1',
        'column_name_row': 2,
        'data_start_row': 3,
        'data_start_col': 2
    }
    
    excel_options = {
        'column_name_row': '2',
        'column_row': '1',
        'data_start_col': '2',
        'data_start_row': '3',
        'sheet_name': 'Sheet1'
    }
    
    # 合并配置参数
    merged_config = {**excel_config, **excel_options}
    
    success, message, output = engine.execute_node(
        node_id="test_excel_node",
        node_type="excel_import",
        node_label="Excel导入测试",
        input_data={},
        config=merged_config
    )
    
    print(f"Excel导入结果: {success}")
    print(f"消息: {message}")
    if success:
        print(f"输出键: {list(output.keys())}")
        if 'data' in output:
            data_info = output['data']
            if isinstance(data_info, dict) and 'bucket' in data_info:
                print(f"DataFrame已存储到MinIO: {data_info['bucket']}/{data_info['object_name']}")
            else:
                print(f"数据类型: {type(data_info)}")
    else:
        print("Excel导入失败，无法继续测试")
        return
    
    # 测试数据补全节点
    print("\n2. 测试数据补全节点")
    # 使用实际的列名
    actual_columns = output.get('columns', [])
    print(f"实际列名: {actual_columns}")
    
    # 选择前3个数值列进行测试
    test_columns = actual_columns[:3] if len(actual_columns) >= 3 else actual_columns
    
    completion_config = {
        'method': 'mean',
        'handle_columns': test_columns
    }
    
    completion_options = {
        'method': 'mean',
        'handle_columns': ','.join(test_columns)
    }
    
    # 使用Excel导入的输出作为数据补全的输入
    input_data = {
        'data': output.get('data'),
        'columns': output.get('columns')
    }
    
    # 合并配置参数
    merged_completion_config = {**completion_config, **completion_options}
    
    success2, message2, output2 = engine.execute_node(
        node_id="test_completion_node",
        node_type="data_completion",
        node_label="数据补全测试",
        input_data=input_data,
        config=merged_completion_config
    )
    
    print(f"数据补全结果: {success2}")
    print(f"消息: {message2}")
    if success2:
        print(f"输出键: {list(output2.keys())}")
        if 'completion_info' in output2:
            info = output2['completion_info']
            print(f"补全信息: 方法={info.get('method')}, 处理列={info.get('handle_columns')}, 填充数量={info.get('filled_count')}")
    
    # 检查MinIO存储
    print("\n3. 检查MinIO存储")
    minio = MinIOStorageService()
    objects = list(minio.client.list_objects('ai-execution-data', recursive=True))
    print(f"ai-execution-data bucket中共有 {len(objects)} 个文件:")
    for obj in objects[-5:]:  # 显示最新的5个文件
        print(f"  {obj.object_name} ({obj.size} bytes, {obj.last_modified})")
    
    print("\n=== 测试完成 ===")
    return success and success2

if __name__ == "__main__":
    test_excel_import_and_data_completion()