#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
变量管理器测试脚本（简化版）

测试VariableManager的核心功能，不依赖外部MinIO服务：
- 数据类型识别
- Redis键结构
- 基础类型存储和读取
"""

import sys
import os
import logging
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from datetime import datetime

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_data_type_detection():
    """测试数据类型检测功能"""
    logger.info("=== 测试数据类型检测功能 ===")
    
    try:
        from services.variable_manager import VariableManager
        vm = VariableManager()
        
        # 测试基础类型
        test_cases = [
            ("hello", "basic"),
            (123, "basic"),
            (3.14, "basic"),
            (True, "basic"),
            ([1, 2, 3], "basic"),
            ({"key": "value"}, "basic"),
            (None, "basic"),
        ]
        
        for value, expected_type in test_cases:
            detected_type = vm.detect_data_type(value)
            status = "✓" if detected_type == expected_type else "✗"
            logger.info(f"{status} {type(value).__name__}: {detected_type} (期望: {expected_type})")
        
        # 测试复杂类型
        try:
            # DataFrame
            df = pd.DataFrame({'A': [1, 2, 3], 'B': [4, 5, 6]})
            df_type = vm.detect_data_type(df)
            status = "✓" if df_type == "dataframe" else "✗"
            logger.info(f"{status} DataFrame: {df_type} (期望: dataframe)")
            
            # NumPy数组
            arr = np.array([[1, 2], [3, 4]])
            arr_type = vm.detect_data_type(arr)
            status = "✓" if arr_type == "numpy" else "✗"
            logger.info(f"{status} NumPy数组: {arr_type} (期望: numpy)")
            
            # 机器学习模型
            model = LinearRegression()
            model_type = vm.detect_data_type(model)
            status = "✓" if model_type == "model" else "✗"
            logger.info(f"{status} 机器学习模型: {model_type} (期望: model)")
            
        except Exception as e:
            logger.error(f"复杂类型测试失败: {e}")
            
    except Exception as e:
        logger.error(f"数据类型检测测试失败: {e}")


def test_storage_strategy():
    """测试存储策略选择"""
    logger.info("=== 测试存储策略选择 ===")
    
    try:
        from services.variable_manager import VariableManager
        vm = VariableManager()
        
        # 测试基础类型（应该存储到Redis）
        basic_values = ["hello", 123, True, [1, 2, 3]]
        for value in basic_values:
            data_type = vm.detect_data_type(value)
            should_minio = vm.should_store_in_minio(value, data_type)
            status = "✓" if not should_minio else "✗"
            logger.info(f"{status} {type(value).__name__} -> Redis (MinIO: {should_minio})")
        
        # 测试复杂类型（应该存储到MinIO）
        df = pd.DataFrame({'A': [1, 2, 3]})
        arr = np.array([1, 2, 3])
        model = LinearRegression()
        
        complex_values = [(df, "dataframe"), (arr, "numpy"), (model, "model")]
        for value, expected_type in complex_values:
            data_type = vm.detect_data_type(value)
            should_minio = vm.should_store_in_minio(value, data_type)
            status = "✓" if should_minio and data_type == expected_type else "✗"
            logger.info(f"{status} {type(value).__name__} -> MinIO (类型: {data_type})")
            
    except Exception as e:
        logger.error(f"存储策略测试失败: {e}")


def test_redis_key_generation():
    """测试Redis键生成"""
    logger.info("=== 测试Redis键生成 ===")
    
    try:
        from services.variable_manager import VariableManager
        vm = VariableManager()
        
        execution_id = "test_exec_123"
        node_id = "node_456"
        
        # 测试键生成方法
        params_key = vm._get_node_params_key(execution_id, node_id)
        expected_params = f"flow:variables:{execution_id}:node:{node_id}:params"
        status = "✓" if params_key == expected_params else "✗"
        logger.info(f"{status} 节点参数键: {params_key}")
        
        outputs_key = vm._get_node_outputs_key(execution_id, node_id)
        expected_outputs = f"flow:variables:{execution_id}:node:{node_id}:outputs"
        status = "✓" if outputs_key == expected_outputs else "✗"
        logger.info(f"{status} 节点输出键: {outputs_key}")
        
        global_key = vm._get_global_variables_key(execution_id)
        expected_global = f"flow:variables:{execution_id}:global"
        status = "✓" if global_key == expected_global else "✗"
        logger.info(f"{status} 全局变量键: {global_key}")
        
        cache_key = vm._get_cache_key(execution_id, node_id)
        expected_cache = f"flow:cache:{execution_id}:{node_id}"
        status = "✓" if cache_key == expected_cache else "✗"
        logger.info(f"{status} 缓存键: {cache_key}")
        
    except Exception as e:
        logger.error(f"Redis键生成测试失败: {e}")


def test_minio_key_generation():
    """测试MinIO对象键生成"""
    logger.info("=== 测试MinIO对象键生成 ===")
    
    try:
        from services.variable_manager import VariableManager
        vm = VariableManager()
        
        execution_id = "test_exec_123"
        node_id = "node_456"
        param_name = "test_param"
        
        # 测试不同数据类型的键生成
        data_types = ["dataframe", "numpy", "model"]
        for data_type in data_types:
            minio_key = vm._generate_minio_key(execution_id, node_id, param_name, data_type)
            
            # 检查键格式
            expected_prefix = f"flow_vars/{execution_id}/{node_id}/{param_name}_"
            if minio_key.startswith(expected_prefix):
                logger.info(f"✓ {data_type}键格式正确: {minio_key}")
            else:
                logger.error(f"✗ {data_type}键格式错误: {minio_key}")
        
    except Exception as e:
        logger.error(f"MinIO键生成测试失败: {e}")


def test_metadata_creation():
    """测试元数据创建"""
    logger.info("=== 测试元数据创建 ===")
    
    try:
        from services.variable_manager import VariableManager
        vm = VariableManager()
        
        # 测试DataFrame元数据
        df = pd.DataFrame({
            'A': [1, 2, 3, 4, 5],
            'B': ['a', 'b', 'c', 'd', 'e']
        })
        
        metadata = vm._create_metadata(df, "dataframe")
        logger.info(f"✓ DataFrame元数据: {metadata}")
        
        # 验证元数据字段
        required_fields = ['type', 'created_at', 'shape', 'columns']
        for field in required_fields:
            if field in metadata:
                logger.info(f"  ✓ {field}: {metadata[field]}")
            else:
                logger.error(f"  ✗ 缺少字段: {field}")
        
        # 测试NumPy数组元数据
        arr = np.random.rand(10, 5)
        metadata = vm._create_metadata(arr, "numpy")
        logger.info(f"✓ NumPy元数据: {metadata}")
        
        # 测试基础类型元数据
        metadata = vm._create_metadata("hello world", "basic")
        logger.info(f"✓ 基础类型元数据: {metadata}")
        
    except Exception as e:
        logger.error(f"元数据创建测试失败: {e}")


def test_basic_functionality():
    """测试基础功能（不依赖外部服务）"""
    logger.info("=== 测试基础功能 ===")
    
    try:
        from services.variable_manager import VariableManager
        
        # 创建一个模拟的VariableManager，不连接真实的Redis和MinIO
        class MockRedis:
            def __init__(self):
                self.data = {}
            
            def hmset(self, key, mapping):
                self.data[key] = mapping
                return True
            
            def expire(self, key, ttl):
                return True
            
            def hmget(self, key, fields):
                if key in self.data:
                    return [self.data[key].get(field) for field in fields]
                return [None] * len(fields)
            
            def exists(self, key):
                return key in self.data
            
            def hgetall(self, key):
                return self.data.get(key, {})
            
            def keys(self, pattern):
                return [k for k in self.data.keys() if pattern.replace('*', '') in k]
            
            def delete(self, *keys):
                for key in keys:
                    self.data.pop(key, None)
                return len(keys)
        
        class MockMinIO:
            def __init__(self):
                self.is_available = False
        
        class MockRedisManager:
            def __init__(self):
                self.variables = MockRedis()
        
        # 创建模拟的VariableManager
        vm = VariableManager(
            redis_manager=MockRedisManager(),
            minio_storage=MockMinIO()
        )
        
        execution_id = "test_exec_mock"
        node_id = "test_node_mock"
        
        # 测试基础类型参数设置和获取
        logger.info("测试基础类型参数...")
        success = vm.set_node_param(execution_id, node_id, "learning_rate", 0.01)
        if success:
            logger.info("✓ 基础类型参数设置成功")
            
            success, value = vm.get_node_param(execution_id, node_id, "learning_rate")
            if success and abs(float(value) - 0.01) < 1e-6:
                logger.info("✓ 基础类型参数获取成功")
            else:
                logger.error(f"✗ 基础类型参数获取失败: {value}")
        else:
            logger.error("✗ 基础类型参数设置失败")
        
        # 测试全局变量
        logger.info("测试全局变量...")
        config = {"batch_size": 32, "epochs": 100}
        success = vm.set_global_variable(execution_id, "config", config)
        if success:
            logger.info("✓ 全局变量设置成功")
            
            success, loaded_config = vm.get_global_variable(execution_id, "config")
            if success:
                logger.info(f"✓ 全局变量获取成功: {loaded_config}")
            else:
                logger.error("✗ 全局变量获取失败")
        else:
            logger.error("✗ 全局变量设置失败")
        
        logger.info("✓ 基础功能测试完成")
        
    except Exception as e:
        logger.error(f"基础功能测试失败: {e}")


def main():
    """主测试函数"""
    logger.info("开始测试VariableManager核心功能")
    
    try:
        # 运行所有测试
        test_data_type_detection()
        test_storage_strategy()
        test_redis_key_generation()
        test_minio_key_generation()
        test_metadata_creation()
        test_basic_functionality()
        
        logger.info("=== 测试完成 ===")
        
    except Exception as e:
        logger.error(f"测试过程中发生错误: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)