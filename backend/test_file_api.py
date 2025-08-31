#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件存储API测试脚本
"""

import sys
import os
import requests
import json
from io import BytesIO

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 测试配置
BASE_URL = "http://localhost:5000"
API_PREFIX = "/api/file-storage"


def test_upload_temp_file():
    """
    测试临时文件上传API
    """
    print("测试临时文件上传API...")
    
    # 创建测试文件
    test_content = b"This is a test file for API testing."
    files = {
        'file': ('test_api.txt', BytesIO(test_content), 'text/plain')
    }
    
    data = {
        'file_path': 'api-test/test_file.txt'
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}{API_PREFIX}/upload-temp",
            files=files,
            data=data
        )
        
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("✓ 临时文件上传成功")
                return result['data']['object_name']
            else:
                print(f"✗ 临时文件上传失败: {result.get('message')}")
                return None
        else:
            print(f"✗ API调用失败: {response.status_code}")
            return None
            
    except requests.exceptions.ConnectionError:
        print("✗ 无法连接到API服务器，请确保Flask应用正在运行")
        return None
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        return None


def test_move_to_formal(temp_file_path):
    """
    测试移动到正式存储API
    """
    print("测试移动到正式存储API...")
    
    data = {
        'temp_file_path': temp_file_path,
        'formal_file_path': 'documents/api_test_file.txt'
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}{API_PREFIX}/move-to-formal",
            json=data,
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("✓ 文件移动到正式存储成功")
                return result['data']['target_path']
            else:
                print(f"✗ 文件移动失败: {result.get('message')}")
                return None
        else:
            print(f"✗ API调用失败: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        return None


def test_get_file_url(formal_file_path):
    """
    测试获取文件下载URL API
    """
    print("测试获取文件下载URL API...")
    
    try:
        response = requests.get(
            f"{BASE_URL}{API_PREFIX}/download-url",
            params={
                'bucket': 'formal-files',
                'file_path': formal_file_path
            }
        )
        
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("✓ 获取文件下载URL成功")
                print(f"下载URL: {result['data']['download_url']}")
                return True
            else:
                print(f"✗ 获取文件下载URL失败: {result.get('message')}")
                return False
        else:
            print(f"✗ API调用失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        return False


def test_list_temp_files():
    """
    测试列出临时文件API
    """
    print("测试列出临时文件API...")
    
    try:
        response = requests.get(
            f"{BASE_URL}{API_PREFIX}/list-temp",
            params={'prefix': 'api-test/'}
        )
        
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("✓ 列出临时文件成功")
                print(f"文件数量: {len(result['data']['files'])}")
                return True
            else:
                print(f"✗ 列出临时文件失败: {result.get('message')}")
                return False
        else:
            print(f"✗ API调用失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        return False


def main():
    """
    主测试函数
    """
    print("=== 文件存储API测试开始 ===")
    print(f"测试服务器: {BASE_URL}")
    print()
    
    # 测试临时文件上传
    temp_file_path = test_upload_temp_file()
    if not temp_file_path:
        print("临时文件上传测试失败，终止测试")
        return False
    
    print()
    
    # 测试移动到正式存储
    formal_file_path = test_move_to_formal(temp_file_path)
    if not formal_file_path:
        print("文件移动测试失败")
        return False
    
    print()
    
    # 测试获取文件下载URL
    url_success = test_get_file_url(formal_file_path)
    if not url_success:
        print("获取文件URL测试失败")
    
    print()
    
    # 测试列出临时文件
    list_success = test_list_temp_files()
    if not list_success:
        print("列出临时文件测试失败")
    
    print()
    print("=== 文件存储API测试完成 ===")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)