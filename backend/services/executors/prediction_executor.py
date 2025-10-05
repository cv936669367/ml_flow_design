#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
预测节点执行器

处理各种机器学习模型的预测任务，支持所有machine_learning_executor.py中的模型类型。
"""

import pandas as pd
import numpy as np
import joblib
import pickle
import json
import base64
import logging
from typing import Dict, Any, Tuple, List, Union
from datetime import datetime
import warnings

# PyTorch imports for deep learning model support
try:
    import torch
    import torch.nn as nn
    PYTORCH_AVAILABLE = True
except ImportError:
    PYTORCH_AVAILABLE = False

warnings.filterwarnings("ignore")

from .base_executor import BaseNodeExecutor

logger = logging.getLogger(__name__)


class PredictionExecutor(BaseNodeExecutor):
    """
    预测执行器
    支持predict_data和field_transform两种节点类型
    """

    def __init__(
        self,
        node_id: str = None,
        node_type: str = None,
        node_label: str = None,
        config: Dict[str, Any] = None,
        execution_id: str = None,
        node_config: Dict[str, Any] = None,
    ):
        # 兼容两种调用方式
        if node_config is not None:
            # 旧版本的单参数调用方式（用于测试）
            if isinstance(node_config, dict) and "node_id" in node_config:
                super().__init__(
                    node_id=node_config.get("node_id", "unknown"),
                    node_type=node_config.get("node_type", "predict_data"),
                    node_label=node_config.get("node_label", "预测节点"),
                    config=node_config.get("config", {}),
                    execution_id=node_config.get("execution_id"),
                )
            else:
                # 简化的构造函数，用于测试
                super().__init__(
                    node_id="test_node",
                    node_type="predict_data",
                    node_label="预测节点",
                    config=node_config,
                    execution_id=None,
                )
        else:
            # 新版本的多参数调用方式（用于生产环境）
            super().__init__(
                node_id=node_id or "unknown",
                node_type=node_type or "predict_data",
                node_label=node_label or "预测节点",
                config=config or {},
                execution_id=execution_id,
            )

    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行预测节点

        Args:
            input_data: 输入数据

        Returns:
            (是否成功, 消息, 输出数据)
        """
        try:
            self.log(f"开始执行预测节点: {self.node_label} ({self.node_type})")

            # 准备输入数据（从MinIO加载大型对象）
            prepared_input = self.prepare_inputs(input_data)

            # 验证输入
            is_valid, errors = self.validate_inputs(prepared_input)
            if not is_valid:
                return False, f"输入验证失败: {'; '.join(errors)}", {}

            # 根据节点类型执行相应的预测逻辑
            if self.node_type == "predict_data":
                return self._execute_predict_data(prepared_input)
            elif self.node_type == "field_transform":
                return self._execute_field_transform(prepared_input)
            else:
                return False, f"不支持的预测类型: {self.node_type}", {}

        except Exception as e:
            error_msg = f"预测执行失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _is_pytorch_model(self, model):
        """检查是否为PyTorch模型"""
        if not PYTORCH_AVAILABLE:
            return False
        
        # 检查是否是torch.nn.Module
        if isinstance(model, torch.nn.Module):
            return True
            
        # 检查是否是包含模型的字典（检查点格式）
        if isinstance(model, dict):
            # 检查是否包含'model'键
            if 'model' in model and isinstance(model['model'], torch.nn.Module):
                return True
            # 检查是否包含'model_state_dict'键（需要重建模型）
            if 'model_state_dict' in model:
                return True
                
        return False

    
    def _handle_dimension_mismatch(self, model, X_data, model_path=None):
        """处理模型和数据之间的维度不匹配问题"""
        try:
            # 获取模型期望的输入维度
            model_input_dim = None
            
            # 尝试从模型的第一层获取输入维度
            for name, param in model.named_parameters():
                if 'weight' in name and ('hidden' in name or 'fc' in name or 'linear' in name):
                    model_input_dim = param.shape[1]
                    self.log(f"🎯 从模型层 {name} 检测到期望输入维度: {model_input_dim}")
                    break
            
            if model_input_dim is None:
                self.log("⚠️  无法确定模型期望的输入维度，使用原始数据")
                return X_data
            
            # 获取实际数据维度
            if isinstance(X_data, pd.DataFrame):
                actual_dim = X_data.shape[1]
                actual_columns = list(X_data.columns)
            else:
                actual_dim = X_data.shape[1] if len(X_data.shape) > 1 else len(X_data)
                actual_columns = [f'feature_{i}' for i in range(actual_dim)]
            
            self.log(f"📊 维度比较: 模型期望={model_input_dim}, 实际数据={actual_dim}")
            
            # 如果维度匹配，直接返回
            if model_input_dim == actual_dim:
                self.log("✅ 维度匹配，无需处理")
                return X_data
            
            # 维度不匹配，需要处理
            self.log(f"⚠️  维度不匹配！开始智能特征选择...")
            
            # 策略1: 如果模型保存了特征名称，尝试匹配
            if hasattr(model, 'feature_names') and model.feature_names is not None:
                self.log(f"📝 使用模型保存的特征名称进行匹配: {model.feature_names}")
                
                if isinstance(X_data, pd.DataFrame):
                    available_features = []
                    missing_features = []
                    
                    for feature in model.feature_names:
                        if feature in X_data.columns:
                            available_features.append(feature)
                        else:
                            missing_features.append(feature)
                    
                    if len(available_features) == model_input_dim:
                        self.log(f"✅ 成功匹配所有特征: {available_features}")
                        return X_data[available_features]
                    else:
                        self.log(f"❌ 特征匹配不完整，缺失: {missing_features}")
            
            # 策略2: 选择前N个特征
            if model_input_dim <= actual_dim:
                self.log(f"📋 策略2: 选择前{model_input_dim}个特征")
                
                if isinstance(X_data, pd.DataFrame):
                    selected_columns = actual_columns[:model_input_dim]
                    self.log(f"选择的特征: {selected_columns}")
                    return X_data[selected_columns]
                else:
                    self.log(f"选择前{model_input_dim}列数据")
                    return X_data[:, :model_input_dim]
            
            # 策略3: 如果模型期望的特征更多，进行零填充
            elif model_input_dim > actual_dim:
                self.log(f"📋 策略3: 数据维度不足，进行零填充")
                
                if isinstance(X_data, pd.DataFrame):
                    # 创建新的DataFrame，添加零填充列
                    X_extended = X_data.copy()
                    for i in range(actual_dim, model_input_dim):
                        X_extended[f'padded_feature_{i}'] = 0.0
                    
                    self.log(f"✅ 零填充完成，新维度: {X_extended.shape[1]}")
                    return X_extended
                else:
                    # 对numpy数组进行零填充
                    import numpy as np
                    padding_width = model_input_dim - actual_dim
                    X_padded = np.pad(X_data, ((0, 0), (0, padding_width)), mode='constant', constant_values=0)
                    
                    self.log(f"✅ 零填充完成，新形状: {X_padded.shape}")
                    return X_padded
            
            # 如果所有策略都失败，返回原始数据并记录警告
            self.log("❌ 所有维度匹配策略都失败，使用原始数据（可能导致预测错误）", "warning")
            return X_data
            
        except Exception as e:
            self.log(f"❌ 维度匹配处理失败: {e}", "error")
            return X_data

    def _predict_pytorch_model(self, model_data, X_data):
        """使用PyTorch模型进行预测 - 修复版本"""
        try:
            # 🔧 修复: 正确处理模型格式
            actual_model = None
            scaler_X = None
            scaler_y = None
            
            if isinstance(model_data, dict):
                self.log(f"检测到字典格式模型，键: {list(model_data.keys())}")
                
                # 提取实际模型
                if 'model' in model_data:
                    actual_model = model_data['model']
                    self.log("从字典中提取'model'对象")
                elif 'model_state_dict' in model_data:
                    self.log("⚠️  检测到model_state_dict，但无法重建模型架构")
                    return None, "模型格式错误：只有state_dict无法重建完整模型"
                else:
                    return None, "模型格式错误：字典中未找到'model'或'model_state_dict'"
                
                # 提取标准化器
                scaler_X = model_data.get('scaler_X')
                scaler_y = model_data.get('scaler_y')
                
                if scaler_X:
                    self.log("找到X标准化器")
                if scaler_y:
                    self.log("找到y标准化器")
                    
            elif isinstance(model_data, torch.nn.Module):
                actual_model = model_data
                self.log("直接使用torch.nn.Module模型")
            else:
                return None, f"不支持的模型类型: {type(model_data)}"
            
            if actual_model is None:
                return None, "无法提取有效的模型对象"
            
            # 强制设置模型为评估模式
            actual_model.eval()
            
            # 验证模型确实处于评估模式
            is_training = actual_model.training
            self.log(f"模型训练状态: {is_training} (应该为False)")
            
            # 检查模型类型
            model_type = type(actual_model).__name__
            self.log(f"检测到PyTorch模型: {model_type}")
            
            # 🔧 修复1: 确保输入数据是DataFrame格式，保持列顺序
            if isinstance(X_data, np.ndarray):
                self.log("⚠️  输入数据是numpy数组，可能存在特征顺序问题")
                # 如果模型保存了特征列名，尝试重建DataFrame
                if hasattr(actual_model, 'feature_names') and actual_model.feature_names is not None:
                    self.log(f"使用模型保存的特征列名: {actual_model.feature_names}")
                    if len(actual_model.feature_names) == X_data.shape[1]:
                        X_data = pd.DataFrame(X_data, columns=actual_model.feature_names)
                    else:
                        self.log(f"⚠️  特征数量不匹配: 模型期望{len(actual_model.feature_names)}，实际{X_data.shape[1]}")
                else:
                    self.log("⚠️  模型未保存特征列名，使用默认列名")
                    X_data = pd.DataFrame(X_data, columns=[f'feature_{i}' for i in range(X_data.shape[1])])
            
            # 记录输入数据统计信息
            self.log(f"输入数据形状: {X_data.shape}")
            self.log(f"输入数据列名: {list(X_data.columns) if hasattr(X_data, 'columns') else 'N/A'}")
            self.log(f"输入数据统计 - 均值: {np.mean(X_data.values):.6f}, 标准差: {np.std(X_data.values):.6f}")
            self.log(f"输入数据范围: [{np.min(X_data.values):.6f}, {np.max(X_data.values):.6f}]")
            
            # 🔧 维度不匹配修复: 在标准化之前处理维度问题
            self.log("🔍 检查并修复维度不匹配问题...")
            X_data = self._handle_dimension_mismatch(actual_model, X_data)
            self.log(f"✅ 维度检查完成，当前数据形状: {X_data.shape}")
            
            # 🔧 修复2: 增强数据预处理和标准化验证
            # 优先使用从字典中提取的标准化器
            model_scaler = scaler_X if scaler_X is not None else (getattr(actual_model, 'scaler', None))
            
            if model_scaler is not None:
                self.log("✅ 使用模型保存的标准化器进行数据预处理")
                
                # 验证标准化器状态
                if hasattr(model_scaler, 'mean_') and hasattr(model_scaler, 'scale_'):
                    self.log(f"标准化器统计 - 均值: {np.mean(model_scaler.mean_):.6f}, 缩放: {np.mean(model_scaler.scale_):.6f}")
                
                # 🔧 修复3: 确保特征列顺序与训练时一致
                if hasattr(actual_model, 'feature_names') and actual_model.feature_names is not None:
                    if hasattr(X_data, 'columns'):
                        # 重新排序列以匹配训练时的顺序
                        missing_cols = set(actual_model.feature_names) - set(X_data.columns)
                        extra_cols = set(X_data.columns) - set(actual_model.feature_names)
                        
                        if missing_cols:
                            self.log(f"⚠️  缺少特征列: {missing_cols}", "warning")
                        if extra_cols:
                            self.log(f"⚠️  额外特征列: {extra_cols}", "warning")
                        
                        # 只使用训练时的特征列，并按正确顺序排列
                        available_features = [col for col in actual_model.feature_names if col in X_data.columns]
                        if len(available_features) == len(actual_model.feature_names):
                            X_data = X_data[actual_model.feature_names]
                            self.log(f"✅ 特征列已重新排序: {list(X_data.columns)}")
                        else:
                            self.log(f"❌ 特征列不匹配，无法重新排序", "error")
                
                # 🔍 标准化前的数据分析
                self.log("🔍 标准化前数据分析:")
                self.log(f"  - 原始数据形状: {X_data.shape}")
                
                # 确保数据是numpy数组格式进行统计
                if hasattr(X_data, 'values'):
                    data_values = X_data.values
                else:
                    data_values = X_data
                    
                self.log(f"  - 原始数据均值: {np.mean(data_values):.6f}")
                self.log(f"  - 原始数据标准差: {np.std(data_values):.6f}")
                self.log(f"  - 原始数据范围: [{np.min(data_values):.6f}, {np.max(data_values):.6f}]")
                
                # 显示原始数据的前几行
                self.log(f"  - 原始数据前3行样本:")
                for i, row in enumerate(data_values[:3]):
                    row_str = ", ".join([f"{val:.6f}" for val in row])
                    self.log(f"    行{i}: [{row_str}]")
                
                X_scaled = model_scaler.transform(X_data)
                
                # 🔍 标准化后的数据分析
                self.log("🔍 标准化后数据分析:")
                self.log(f"  - 标准化后数据形状: {X_scaled.shape}")
                self.log(f"  - 标准化后均值: {np.mean(X_scaled):.6f}")
                self.log(f"  - 标准化后标准差: {np.std(X_scaled):.6f}")
                self.log(f"  - 标准化后范围: [{np.min(X_scaled):.6f}, {np.max(X_scaled):.6f}]")
                
                # 显示标准化后数据的前几行
                self.log(f"  - 标准化后数据前3行样本:")
                for i, row in enumerate(X_scaled[:3]):
                    row_str = ", ".join([f"{val:.6f}" for val in row])
                    self.log(f"    行{i}: [{row_str}]")
                
                # 🔍 标准化器信息分析
                if hasattr(model_scaler, 'mean_') and hasattr(model_scaler, 'scale_'):
                    self.log("🔍 标准化器参数:")
                    self.log(f"  - 标准化器均值: {model_scaler.mean_}")
                    self.log(f"  - 标准化器缩放: {model_scaler.scale_}")
                    
                    # 检查是否所有特征的缩放参数都相同（可能导致预测结果相同）
                    if len(set(model_scaler.scale_)) == 1:
                        self.log(f"  - ⚠️  警告: 所有特征的缩放参数相同: {model_scaler.scale_[0]:.6f}", "warning")
                    if len(set(model_scaler.mean_)) == 1:
                        self.log(f"  - ⚠️  警告: 所有特征的均值相同: {model_scaler.mean_[0]:.6f}", "warning")
                
                # 🔧 修复4: 验证标准化结果的合理性
                if abs(np.mean(X_scaled)) > 0.1:
                    self.log(f"⚠️  标准化后均值偏离0较多: {np.mean(X_scaled):.6f}", "warning")
                if abs(np.std(X_scaled) - 1.0) > 0.1:
                    self.log(f"⚠️  标准化后标准差偏离1较多: {np.std(X_scaled):.6f}", "warning")
                    
            else:
                self.log("❌ 未找到标准化器，使用原始数据")
                X_scaled = X_data.values if hasattr(X_data, 'values') else X_data
            
            # 根据模型类型处理输入数据
            if model_type == "LSTMNeuralNetwork":
                # LSTM需要序列数据
                sequence_length = getattr(model, 'sequence_length', 10)
                self.log(f"LSTM模型，序列长度: {sequence_length}")
                
                # 创建序列数据
                if len(X_scaled) < sequence_length:
                    return None, f"输入数据长度 {len(X_scaled)} 小于序列长度 {sequence_length}"
                
                X_sequences = []
                for i in range(len(X_scaled) - sequence_length + 1):
                    X_sequences.append(X_scaled[i:i + sequence_length])
                
                X_tensor = torch.FloatTensor(np.array(X_sequences))
                
            elif model_type == "BPNeuralNetwork":
                # BP神经网络使用标准输入
                self.log("BP神经网络模型")
                X_tensor = torch.FloatTensor(X_scaled)
                
                # 🔧 修复5: 详细检查BP网络的Dropout层状态
                dropout_layers = []
                for name, module in actual_model.named_modules():
                    if isinstance(module, torch.nn.Dropout):
                        dropout_layers.append((name, module))
                        self.log(f"Dropout层 {name}: training={module.training}, p={module.p}")
                
                if not dropout_layers:
                    self.log("✅ 未发现Dropout层")
                elif any(module.training for _, module in dropout_layers):
                    self.log("❌ 发现Dropout层仍处于训练模式！", "error")
                else:
                    self.log(f"✅ 所有{len(dropout_layers)}个Dropout层都处于评估模式")
                        
            else:
                # 其他PyTorch模型
                self.log(f"其他PyTorch模型: {model_type}")
                X_tensor = torch.FloatTensor(X_scaled)
            
            # 移动到正确的设备
            device = next(actual_model.parameters()).device
            X_tensor = X_tensor.to(device)
            
            # 🔍 输入张量分析
            self.log("🔍 输入张量分析:")
            self.log(f"  - 输入张量形状: {X_tensor.shape}")
            self.log(f"  - 输入张量设备: {X_tensor.device}")
            self.log(f"  - 输入张量数据类型: {X_tensor.dtype}")
            self.log(f"  - 输入张量统计:")
            self.log(f"    - 均值: {X_tensor.mean().item():.6f}")
            self.log(f"    - 标准差: {X_tensor.std().item():.6f}")
            self.log(f"    - 最小值: {X_tensor.min().item():.6f}")
            self.log(f"    - 最大值: {X_tensor.max().item():.6f}")
            
            # 显示输入张量的前几行
            self.log(f"  - 输入张量前3行样本:")
            tensor_sample = X_tensor[:3].cpu().numpy()
            for i, row in enumerate(tensor_sample):
                if len(row.shape) == 1:  # 1D tensor
                    row_str = ", ".join([f"{val:.6f}" for val in row])
                    self.log(f"    行{i}: [{row_str}]")
                else:  # 2D tensor (for LSTM sequences)
                    self.log(f"    行{i}: 序列形状{row.shape}")
                    # 只显示序列的第一行和最后一行
                    first_row_str = ", ".join([f"{val:.6f}" for val in row[0]])
                    last_row_str = ", ".join([f"{val:.6f}" for val in row[-1]])
                    self.log(f"      首行: [{first_row_str}]")
                    self.log(f"      末行: [{last_row_str}]")
            
            self.log(f"数据已移动到设备: {device}")
            
            # 🔧 修复6: 增强预测过程监控
            self.log(f"输入张量形状: {X_tensor.shape}")
            self.log(f"输入张量统计 - 均值: {X_tensor.mean().item():.6f}, 标准差: {X_tensor.std().item():.6f}")
            
            # 🔍 模型参数分析
            self.log("🔍 模型参数分析:")
            total_params = sum(p.numel() for p in actual_model.parameters())
            trainable_params = sum(p.numel() for p in actual_model.parameters() if p.requires_grad)
            self.log(f"  - 总参数数量: {total_params}")
            self.log(f"  - 可训练参数数量: {trainable_params}")
            self.log(f"  - 模型训练状态: {actual_model.training}")
            
            # 检查模型权重是否有异常
            weight_stats = []
            for name, param in actual_model.named_parameters():
                if param.requires_grad:
                    weight_mean = param.data.mean().item()
                    weight_std = param.data.std().item()
                    weight_stats.append((name, weight_mean, weight_std))
                    if abs(weight_mean) > 10 or weight_std > 10:
                        self.log(f"  - ⚠️  异常权重 {name}: 均值={weight_mean:.6f}, 标准差={weight_std:.6f}", "warning")
            
            self.log(f"  - 权重层数量: {len(weight_stats)}")
            if weight_stats:
                avg_weight_mean = np.mean([stat[1] for stat in weight_stats])
                avg_weight_std = np.mean([stat[2] for stat in weight_stats])
                self.log(f"  - 平均权重均值: {avg_weight_mean:.6f}")
                self.log(f"  - 平均权重标准差: {avg_weight_std:.6f}")
            
            # 执行预测
            self.log("🚀 开始模型推理...")
            with torch.no_grad():
                predictions = actual_model(X_tensor)
                
                # 🔧 修复7: 详细的预测结果验证
                self.log("🔍 原始预测结果分析:")
                self.log(f"  - 原始预测张量形状: {predictions.shape}")
                self.log(f"  - 原始预测设备: {predictions.device}")
                self.log(f"  - 原始预测数据类型: {predictions.dtype}")
                self.log(f"  - 原始预测统计:")
                self.log(f"    - 均值: {predictions.mean().item():.6f}")
                self.log(f"    - 标准差: {predictions.std().item():.6f}")
                self.log(f"    - 最小值: {predictions.min().item():.6f}")
                self.log(f"    - 最大值: {predictions.max().item():.6f}")
                
                # 显示原始预测的前几行
                self.log(f"  - 原始预测前3行样本:")
                pred_sample = predictions[:3].cpu().numpy()
                for i, row in enumerate(pred_sample):
                    if len(row.shape) == 0:  # scalar
                        self.log(f"    行{i}: {row:.6f}")
                    else:  # vector
                        row_str = ", ".join([f"{val:.6f}" for val in row])
                        self.log(f"    行{i}: [{row_str}]")
                
                # 检查预测结果是否有异常模式
                predictions_cpu = predictions.cpu()
                unique_predictions = torch.unique(predictions_cpu)
                self.log(f"  - 唯一预测值数量: {len(unique_predictions)}")
                
                if len(unique_predictions) == 1:
                    self.log(f"  - ❌ 严重警告: 所有预测值完全相同: {unique_predictions[0].item():.6f}", "error")
                elif len(unique_predictions) <= 3:
                    self.log(f"  - ⚠️  警告: 预测值种类极少: {[v.item() for v in unique_predictions]}", "warning")
                else:
                    self.log(f"  - ✅ 预测值多样性正常")
                
                # 检查预测值的多样性 (修复MPS兼容性)
                # 将数据移到CPU进行round操作，避免MPS设备兼容性问题
                predictions_cpu = predictions.cpu()
                unique_values = torch.unique(torch.round(predictions_cpu * 10000) / 10000)
                self.log(f"预测值唯一数量: {len(unique_values)}")
                
                if len(unique_values) == 1:
                    self.log(f"❌ 严重问题: 所有预测值都相同: {unique_values[0].item():.6f}", "error")
                    
                    # 额外诊断信息
                    self.log("🔍 开始额外诊断...")
                    
                    # 检查模型权重
                    for name, param in actual_model.named_parameters():
                        if 'weight' in name:
                            self.log(f"权重 {name}: 均值={param.mean().item():.6f}, 标准差={param.std().item():.6f}")
                    
                    # 检查中间层输出
                    if hasattr(actual_model, 'network') and isinstance(actual_model.network, torch.nn.Sequential):
                        x = X_tensor
                        for i, layer in enumerate(actual_model.network):
                            x = layer(x)
                            if isinstance(layer, (torch.nn.Linear, torch.nn.ReLU, torch.nn.Dropout)):
                                self.log(f"第{i}层 {type(layer).__name__} 输出统计: 均值={x.mean().item():.6f}, 标准差={x.std().item():.6f}")
                    
                elif len(unique_values) <= 5:
                    self.log(f"⚠️  警告: 预测值种类较少，唯一值: {[v.item() for v in unique_values[:5]]}", "warning")
                elif len(unique_values) <= 10:
                    self.log(f"⚠️  警告: 预测值种类偏少: {len(unique_values)}", "warning")
                else:
                    self.log(f"✅ 预测值多样性良好，唯一值数量: {len(unique_values)}")
                
                # 将预测结果移回CPU并转换为numpy
                predictions = predictions.cpu().numpy()
            
            # 🔍 详细的预测结果分析
            self.log("=" * 60)
            self.log("🔍 详细预测结果分析")
            self.log("=" * 60)
            
            self.log(f"最终预测结果形状: {predictions.shape}")
            self.log(f"预测结果数据类型: {predictions.dtype}")
            
            # 分析每一列的预测结果
            if len(predictions.shape) == 2:
                for col_idx in range(predictions.shape[1]):
                    col_data = predictions[:, col_idx]
                    unique_col_values = np.unique(np.round(col_data, 6))
                    self.log(f"第{col_idx}列预测统计:")
                    self.log(f"  - 唯一值数量: {len(unique_col_values)}")
                    self.log(f"  - 数值范围: [{col_data.min():.6f}, {col_data.max():.6f}]")
                    self.log(f"  - 均值: {col_data.mean():.6f}")
                    self.log(f"  - 标准差: {col_data.std():.6f}")
                    
                    if len(unique_col_values) <= 5:
                        self.log(f"  - ❌ 警告: 第{col_idx}列所有预测值: {unique_col_values}")
                    else:
                        self.log(f"  - ✅ 第{col_idx}列预测值多样性正常")
                        self.log(f"  - 前5个唯一值: {unique_col_values[:5]}")
            else:
                # 一维预测结果
                unique_values = np.unique(np.round(predictions, 6))
                self.log(f"预测结果统计:")
                self.log(f"  - 唯一值数量: {len(unique_values)}")
                self.log(f"  - 数值范围: [{predictions.min():.6f}, {predictions.max():.6f}]")
                self.log(f"  - 均值: {predictions.mean():.6f}")
                self.log(f"  - 标准差: {predictions.std():.6f}")
                
                if len(unique_values) <= 5:
                    self.log(f"  - ❌ 警告: 所有预测值: {unique_values}")
                else:
                    self.log(f"  - ✅ 预测值多样性正常")
                    self.log(f"  - 前5个唯一值: {unique_values[:5]}")
            
            # 显示前10行和后10行的预测结果
            self.log("\n📊 预测结果样本:")
            if len(predictions) >= 20:
                self.log("前10行预测结果:")
                for i in range(10):
                    if len(predictions.shape) == 2:
                        row_str = ", ".join([f"{val:.6f}" for val in predictions[i]])
                        self.log(f"  行{i}: [{row_str}]")
                    else:
                        self.log(f"  行{i}: {predictions[i]:.6f}")
                
                self.log("后10行预测结果:")
                for i in range(len(predictions)-10, len(predictions)):
                    if len(predictions.shape) == 2:
                        row_str = ", ".join([f"{val:.6f}" for val in predictions[i]])
                        self.log(f"  行{i}: [{row_str}]")
                    else:
                        self.log(f"  行{i}: {predictions[i]:.6f}")
            else:
                self.log("所有预测结果:")
                for i in range(len(predictions)):
                    if len(predictions.shape) == 2:
                        row_str = ", ".join([f"{val:.6f}" for val in predictions[i]])
                        self.log(f"  行{i}: [{row_str}]")
                    else:
                        self.log(f"  行{i}: {predictions[i]:.6f}")
            
            self.log("=" * 60)
            self.log(f"PyTorch模型预测完成，输出形状: {predictions.shape}")
            return predictions, None
            
        except Exception as e:
            error_msg = f"PyTorch模型预测失败: {str(e)}"
            self.log(error_msg, "error")
            import traceback
            self.log(f"详细错误信息: {traceback.format_exc()}", "error")
            return None, error_msg

    def _execute_predict_data(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行数据预测
        支持所有machine_learning_executor.py中的模型类型：
        - 随机森林 (RandomForest)
        - 决策树 (DecisionTree)
        - 主成分分析 (PCA)
        - 偏最小二乘 (PLS)
        - 时间序列 (SARIMA)
        - XGBoost
        - LightGBM
        - BP神经网络 (BPNeuralNetwork)
        - LSTM神经网络 (LSTMNeuralNetwork)
        """
        try:
            # 获取输入数据
            model_data = input_data.get("model")
            X = input_data.get("X_data")
            y_columns = input_data.get("y_columns", [])

            if model_data is None:
                return False, "缺少训练好的模型", {}

            if X is None:
                return False, "缺少输入数据X_data", {}

            if not isinstance(X, pd.DataFrame):
                return False, "输入数据X_data必须是DataFrame格式", {}

            # 记录y_columns信息
            if y_columns:
                self.log(f"接收到目标列信息: {y_columns}")
            else:
                self.log("未提供目标列信息，将使用默认预测列名")

            # 数据清洗和验证
            try:
                # 检查并处理缺失值
                self.log(f"原始数据形状: {X.shape}")
                self.log(f"缺失值统计: {X.isnull().sum().sum()}")

                # 如果有缺失值，进行处理
                if X.isnull().any().any():
                    self.log("检测到缺失值，正在进行数据清洗", level="warning")
                    # 对数值列使用均值填充，对分类列使用众数填充
                    X_cleaned = X.copy()
                    for col in X_cleaned.columns:
                        if X_cleaned[col].dtype in ["float64", "int64"]:
                            # 数值列用均值填充
                            X_cleaned[col] = X_cleaned[col].fillna(
                                X_cleaned[col].mean()
                            )
                        else:
                            # 非数值列用众数填充，如果没有众数则用0
                            mode_val = X_cleaned[col].mode()
                            if len(mode_val) > 0:
                                X_cleaned[col] = X_cleaned[col].fillna(mode_val[0])
                            else:
                                X_cleaned[col] = X_cleaned[col].fillna(0)
                else:
                    X_cleaned = X.copy()

                # 检查是否还有无穷大值
                if np.isinf(X_cleaned.select_dtypes(include=[np.number])).any().any():
                    self.log("检测到无穷大值，正在处理", level="warning")
                    X_cleaned = X_cleaned.replace([np.inf, -np.inf], np.nan)
                    # 再次填充可能产生的NaN
                    for col in X_cleaned.select_dtypes(include=[np.number]).columns:
                        X_cleaned[col] = X_cleaned[col].fillna(X_cleaned[col].mean())

                self.log(f"清洗后数据形状: {X_cleaned.shape}")
                self.log(f"清洗后缺失值: {X_cleaned.isnull().sum().sum()}")

            except Exception as e:
                return False, f"数据清洗失败: {str(e)}", {}

            # 从MinIO加载模型
            if (
                isinstance(model_data, dict)
                and "object_name" in model_data
                and "bucket_name" in model_data
            ):
                # 使用DataManager直接从MinIO加载模型
                self.log(f"从MinIO加载模型: {model_data['object_name']}")
                model = self.data_manager.load_data(model_data)
                self.log(f"成功从MinIO加载模型: {type(model).__name__}")
            else:
                # 如果已经是模型对象，直接使用
                model = model_data

            # 获取配置参数
            output_column = self.get_config_value("output_column", "prediction")
            include_probability = self.get_config_value("include_probability", False)

            self.log(
                f"开始模型预测，数据形状: {X_cleaned.shape}，模型类型: {type(model).__name__}"
            )

            # 执行预测
            try:
                # 检查是否为PyTorch模型
                if self._is_pytorch_model(model):
                    self.log("检测到PyTorch深度学习模型，使用专用预测方法")
                    predictions, error_msg = self._predict_pytorch_model(model, X_cleaned.values)
                    if error_msg:
                        return False, error_msg, {}
                else:
                    # 传统机器学习模型
                    self.log("使用传统机器学习模型预测方法")
                    predictions = model.predict(X_cleaned)
                
                self.log(
                    f"预测完成，预测结果形状: {predictions.shape if hasattr(predictions, 'shape') else len(predictions)}"
                )
            except ValueError as e:
                if "Input contains NaN" in str(e):
                    return False, f"输入数据仍包含NaN值，数据清洗失败: {str(e)}", {}
                elif "Input contains infinity" in str(e):
                    return False, f"输入数据包含无穷大值: {str(e)}", {}
                else:
                    return False, f"模型预测时数据格式错误: {str(e)}", {}
            except Exception as e:
                return False, f"模型预测失败: {str(e)}", {}
            
            # 创建结果DataFrame
            result_df = pd.DataFrame()

            # 处理预测结果形状
            if (
                hasattr(predictions, "shape")
                and len(predictions.shape) > 1
                and predictions.shape[1] > 1
            ):
                # 多输出预测结果
                self.log(f"检测到多输出预测结果，输出维度: {predictions.shape[1]}")
                output_columns = []
                for i in range(predictions.shape[1]):
                    # 如果有y_columns信息且索引有效，使用原始列名，否则使用默认命名
                    if y_columns and i < len(y_columns):
                        col_name = f"{y_columns[i]}"
                        self.log(
                            f"使用目标列名 '{y_columns[i]}' 创建预测列 '{col_name}'"
                        )
                    else:
                        col_name = f"{output_column}_{i+1}"
                        self.log(f"使用默认命名创建预测列 '{col_name}'")

                    result_df[col_name] = predictions[:, i]
                    output_columns.append(col_name)
            else:
                # 单输出预测结果
                if hasattr(predictions, "shape") and len(predictions.shape) > 1:
                    # 如果是2D但只有一列，展平为1D
                    predictions = predictions.flatten()

                # 如果有y_columns信息，使用第一个目标列名，否则使用默认命名
                if y_columns and len(y_columns) > 0:
                    col_name = f"{y_columns[0]}"
                    self.log(f"使用目标列名 '{y_columns[0]}' 创建预测列 '{col_name}'")
                else:
                    col_name = output_column
                    self.log(f"使用默认命名创建预测列 '{col_name}'")

                result_df[col_name] = predictions
                output_columns = [col_name]
            
            # 准备输出数据
            output_data = {
                "pred_data": result_df,  # 添加pred_data端口以匹配连线配置
                "prediction_info": {
                    "n_samples": X_cleaned.shape[0],
                    "n_features": X_cleaned.shape[1],
                    "model_type": type(model).__name__,
                    "output_column": output_column,
                    "output_columns": output_columns,
                    "y_columns": y_columns,  # 添加原始目标列信息
                    "prediction_time": datetime.now().isoformat(),
                    "has_probabilities": False,
                    "is_pytorch_model": self._is_pytorch_model(model),
                },
            }

            # 如果是分类模型且需要概率预测（仅适用于传统机器学习模型）
            if include_probability and hasattr(model, "predict_proba") and not self._is_pytorch_model(model):
                try:
                    probabilities = model.predict_proba(X_cleaned)
                    output_data["prediction_info"]["has_probabilities"] = True

                    # 获取类别标签
                    if hasattr(model, "classes_"):
                        class_labels = model.classes_
                        # 为每个类别添加概率列
                        for i, class_label in enumerate(class_labels):
                            prob_column = f"prob_{class_label}"
                            result_df[prob_column] = probabilities[:, i]

                        output_data["class_labels"] = class_labels.tolist()
                    else:
                        # 如果没有类别标签，使用索引
                        for i in range(probabilities.shape[1]):
                            prob_column = f"prob_class_{i}"
                            result_df[prob_column] = probabilities[:, i]

                    # 添加最大概率作为置信度
                    confidence_scores = np.max(probabilities, axis=1)
                    result_df["confidence"] = confidence_scores

                    output_data["probabilities"] = probabilities.tolist()
                    output_data["confidence_scores"] = confidence_scores.tolist()

                except Exception as e:
                    self.log(f"概率预测失败: {str(e)}", "warning")
                    output_data["prediction_info"]["has_probabilities"] = False

            # 更新预测结果
            output_data["predictions"] = result_df

            # 计算预测统计信息
            if hasattr(predictions, "dtype") and np.issubdtype(
                predictions.dtype, np.number
            ):
                # 数值预测统计
                pred_stats = {
                    "mean": float(np.mean(predictions)),
                    "std": float(np.std(predictions)),
                    "min": float(np.min(predictions)),
                    "max": float(np.max(predictions)),
                    "median": float(np.median(predictions)),
                }
                output_data["prediction_statistics"] = pred_stats
            else:
                # 分类预测统计
                unique_preds, counts = np.unique(predictions, return_counts=True)
                pred_stats = {
                    "unique_predictions": unique_preds.tolist(),
                    "prediction_counts": counts.tolist(),
                    "prediction_distribution": dict(
                        zip(unique_preds.tolist(), counts.tolist())
                    ),
                }
                output_data["prediction_statistics"] = pred_stats

            self.log(f"模型预测完成，预测样本数: {len(predictions)}")

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return True, f"模型预测成功，预测样本数: {len(predictions)}", saved_output

        except Exception as e:
            error_msg = f"数据预测失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_field_transform(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行字段转换
        基于字典映射进行字段值转换
        """
        try:
            # 获取输入数据
            data = input_data.get("data")

            if data is None:
                return False, "缺少输入数据", {}

            if not isinstance(data, pd.DataFrame):
                return False, "输入数据必须是DataFrame格式", {}

            # 获取配置参数
            target_column = self.get_config_value("target_column")
            mapping_type = self.get_config_value("mapping_type", "value_to_label")
            mapping_dict_str = self.get_config_value("mapping_dict", "{}")
            output_column = self.get_config_value(
                "output_column", f"{target_column}_transformed"
            )

            if not target_column:
                return False, "缺少目标列配置", {}

            if target_column not in data.columns:
                return False, f"目标列 '{target_column}' 不存在于数据中", {}

            # 解析映射字典
            try:
                mapping_dict = json.loads(mapping_dict_str)
            except json.JSONDecodeError as e:
                return False, f"映射字典格式错误: {str(e)}", {}

            if not isinstance(mapping_dict, dict):
                return False, "映射字典必须是字典格式", {}

            self.log(f"开始字段转换，目标列: {target_column}，映射类型: {mapping_type}")

            # 创建结果DataFrame
            result_df = data.copy()

            # 执行转换
            if mapping_type == "value_to_label":
                # 值到标签的转换
                result_df[output_column] = result_df[target_column].map(mapping_dict)
            elif mapping_type == "label_to_value":
                # 标签到值的转换（反向映射）
                reverse_mapping = {v: k for k, v in mapping_dict.items()}
                result_df[output_column] = result_df[target_column].map(reverse_mapping)
            else:
                return False, f"不支持的映射类型: {mapping_type}", {}

            # 检查转换结果
            null_count = result_df[output_column].isnull().sum()
            total_count = len(result_df)
            success_rate = (total_count - null_count) / total_count * 100

            # 准备输出数据
            output_data = {
                "data": result_df,
                "transform_info": {
                    "target_column": target_column,
                    "output_column": output_column,
                    "mapping_type": mapping_type,
                    "mapping_dict": mapping_dict,
                    "total_records": total_count,
                    "successful_transforms": total_count - null_count,
                    "failed_transforms": null_count,
                    "success_rate": success_rate,
                    "transform_time": datetime.now().isoformat(),
                },
            }

            # 如果有转换失败的记录，记录详细信息
            if null_count > 0:
                failed_values = result_df[result_df[output_column].isnull()][
                    target_column
                ].unique()
                output_data["transform_info"]["failed_values"] = failed_values.tolist()
                self.log(
                    f"字段转换警告: {null_count}个记录转换失败，失败值: {failed_values.tolist()}",
                    "warning",
                )

            self.log(f"字段转换完成，成功率: {success_rate:.2f}%")

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return True, f"字段转换成功，成功率: {success_rate:.2f}%", saved_output

        except Exception as e:
            error_msg = f"字段转换失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}
