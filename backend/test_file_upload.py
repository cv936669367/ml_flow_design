#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试文件上传API的简单脚本
"""

import requests
import os
from io import BytesIO

def test_upload_api():
    """测试上传API"""
    # 创建一个测试文件
    test_content = "这是一个测试文件内容\n测试时间: 2024-01-01"
    test_file = BytesIO(test_content.encode('utf-8'))
    
    # 准备上传数据
    files = {
        'file': ('test.txt', test_file, 'text/plain')
    }
    
    data = {
        'bucket': 'test-bucket',
        'path': 'uploads/test'
    }
    
    # 发送上传请求
    try:
        response = requests.post(
            'http://localhost:5000/api/file-storage/upload',
            files=files,
            data=data
        )
        
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        
        if response.status_code == 200:
            print("✅ 上传测试成功!")
            return response.json()
        else:
            print("❌ 上传测试失败!")
            return None
            
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return None

def test_download_api(bucket, object_name):
    """测试下载API"""
    try:
        response = requests.get(
            f'http://localhost:5000/api/file-storage/download/{bucket}/{object_name}'
        )
        
        print(f"下载URL状态码: {response.status_code}")
        print(f"下载URL响应: {response.json()}")
        
        if response.status_code == 200:
            print("✅ 获取下载URL成功!")
            return response.json()
        else:
            print("❌ 获取下载URL失败!")
            return None
            
    except Exception as e:
        print(f"❌ 获取下载URL失败: {e}")
        return None

if __name__ == "__main__":
    print("开始测试文件上传API...")
    
    # 测试上传
    upload_result = test_upload_api()
    
    if upload_result and 'data' in upload_result:
        data = upload_result['data']
        bucket = data.get('bucket')
        object_name = data.get('objectName')
        
        if bucket and object_name:
            print(f"\n测试下载API...")
            # 测试下载
            download_result = test_download_api(bucket, object_name)
    
    print("\n测试完成!")