#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import json

def test_execute_node():
    """测试execute_node接口"""
    url = "http://localhost:5000/api/flows/execute-node"
    
    # 测试数据 - 一个简单的CSV导入节点
    test_data = {
        "node_data": {
            "id": "test_node_1",
            "type": "csv_import",
            "params": {
                "file_path": "test_data.csv",
                "encoding": "utf-8",
                "separator": ","
            }
        },
        "input_data": {}
    }
    
    try:
        print("正在测试execute_node接口...")
        response = requests.post(url, json=test_data, timeout=10)
        
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print("\n✅ execute_node接口测试成功!")
            print(f"节点ID: {result.get('node_id')}")
            print(f"执行状态: {result.get('status')}")
            if result.get('status') == 'error':
                print(f"错误信息: {result.get('error')}")
        else:
            print(f"\n❌ 接口调用失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到后端服务器，请确保服务器正在运行")
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")

if __name__ == "__main__":
    test_execute_node()