#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
深度学习节点执行器

处理各种深度学习节点，包括BP神经网络、LSTM神经网络等。
支持跨平台GPU/MPS加速。
"""

import pandas as pd
import numpy as np
import platform
import logging
from typing import Dict, Any, Tuple, List
from datetime import datetime
import warnings

# PyTorch imports
try:
    import torch
    import torch.nn as nn
    import torch.optim as optim
    from torch.utils.data import DataLoader, TensorDataset

    PYTORCH_AVAILABLE = True
except ImportError:
    PYTORCH_AVAILABLE = False

warnings.filterwarnings("ignore")

from .machine_learning_executor import MachineLearningExecutor
from .data_manager import DataManager

logger = logging.getLogger(__name__)


class BPNeuralNetwork(nn.Module):
    """BP神经网络模型"""

    def __init__(self, input_size, hidden_layers, output_size, task_type="regression"):
        super(BPNeuralNetwork, self).__init__()
        self.task_type = task_type
        self.input_size = input_size
        self.output_size = output_size
        self.hidden_layers = hidden_layers

        # 构建网络层
        layers = []
        prev_size = input_size

        # 隐藏层
        for hidden_size in hidden_layers:
            linear_layer = nn.Linear(prev_size, hidden_size)
            layers.append(linear_layer)
            layers.append(nn.ReLU())
            layers.append(nn.Dropout(0.2))
            prev_size = hidden_size

        # 输出层
        output_layer = nn.Linear(prev_size, output_size)
        layers.append(output_layer)

        # 根据任务类型添加激活函数
        if task_type == "binary_classification":
            layers.append(nn.Sigmoid())
        elif task_type == "multiclass_classification":
            layers.append(nn.Softmax(dim=1))
        # 回归任务不需要激活函数

        self.network = nn.Sequential(*layers)

        # 初始化权重
        self._initialize_weights()

    def _initialize_weights(self):
        """初始化网络权重"""
        for module in self.modules():
            if isinstance(module, nn.Linear):
                # 使用Xavier/Glorot初始化
                nn.init.xavier_uniform_(module.weight)
                if module.bias is not None:
                    nn.init.constant_(module.bias, 0.0)

    def forward(self, x):
        return self.network(x)


class LSTMNeuralNetwork(nn.Module):
    """LSTM神经网络模型"""

    def __init__(
        self,
        input_size,
        lstm_units,
        output_size,
        dropout_rate=0.2,
        task_type="regression",
    ):
        super(LSTMNeuralNetwork, self).__init__()
        self.task_type = task_type
        self.input_size = input_size
        self.output_size = output_size
        self.lstm_units = lstm_units
        self.dropout_rate = dropout_rate

        # LSTM层
        self.lstm_layers = nn.ModuleList()
        prev_size = input_size

        for i, units in enumerate(lstm_units):
            self.lstm_layers.append(
                nn.LSTM(
                    prev_size,
                    units,
                    batch_first=True,
                    dropout=dropout_rate if i < len(lstm_units) - 1 else 0,
                )
            )
            prev_size = units

        # 输出层
        self.fc = nn.Linear(lstm_units[-1], output_size)
        self.dropout = nn.Dropout(dropout_rate)

        # 根据任务类型添加激活函数
        if task_type == "binary_classification":
            self.activation = nn.Sigmoid()
        elif task_type == "multiclass_classification":
            self.activation = nn.Softmax(dim=1)
        else:
            self.activation = nn.Identity()

    def forward(self, x):
        # x shape: (batch_size, sequence_length, input_size)
        for lstm in self.lstm_layers:
            x, _ = lstm(x)

        # 取最后一个时间步的输出
        x = x[:, -1, :]  # (batch_size, hidden_size)
        x = self.dropout(x)
        x = self.fc(x)

        # 对于 TorchScript 兼容性，直接调用激活函数
        # nn.Identity() 不会改变输出，其他激活函数会应用相应变换
        x = self.activation(x)

        return x


class DeepLearningExecutor(MachineLearningExecutor):
    """
    深度学习节点执行器

    支持的节点类型：
    - bp_neural_network: BP神经网络
    - lstm_neural_network: LSTM神经网络
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.device = self._get_device()
        self.log(f"使用设备: {self.device}")

    def _get_device(self):
        """检测并返回最佳可用设备"""
        if not PYTORCH_AVAILABLE:
            return "cpu"

        system = platform.system().lower()

        if system == "darwin":  # macOS
            if torch.backends.mps.is_available():
                self.log("检测到macOS MPS支持，使用MPS加速")
                return torch.device("mps")
            else:
                self.log("macOS MPS不可用，使用CPU")
                return torch.device("cpu")
        elif system in ["linux", "windows"]:  # Linux or Windows
            if torch.cuda.is_available():
                device_count = torch.cuda.device_count()
                self.log(f"检测到CUDA支持，使用GPU加速 (设备数量: {device_count})")
                return torch.device("cuda")
            else:
                self.log("CUDA不可用，使用CPU")
                return torch.device("cpu")
        else:
            self.log(f"未知系统 {system}，使用CPU")
            return torch.device("cpu")

    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行深度学习节点

        Args:
            input_data: 输入数据

        Returns:
            (是否成功, 消息, 输出数据)
        """
        try:
            if not PYTORCH_AVAILABLE:
                return False, "PyTorch库未安装，请安装torch", {}

            self.log(f"开始执行深度学习节点: {self.node_label} ({self.node_type})")

            # 准备输入数据（从MinIO加载大型对象）
            prepared_input = self.prepare_inputs(input_data)

            # 验证输入
            is_valid, errors = self.validate_inputs(prepared_input)
            if not is_valid:
                return False, f"输入验证失败: {'; '.join(errors)}", {}

            # 根据节点类型执行相应的处理逻辑
            if self.node_type == "bp_neural_network":
                return self._execute_bp_neural_network(prepared_input)
            elif self.node_type == "lstm_neural_network":
                return self._execute_lstm_neural_network(prepared_input)
            else:
                return False, f"不支持的深度学习类型: {self.node_type}", {}

        except Exception as e:
            error_msg = f"深度学习执行失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _prepare_data(self, X, y, task_type):
        """准备数据"""
        try:
            # 转换为numpy数组
            if isinstance(X, pd.DataFrame):
                X = X.values
            if isinstance(y, pd.DataFrame):
                y = y.values
            if isinstance(y, pd.Series):
                y = y.values

            X = np.array(X, dtype=np.float32)
            y = np.array(y)

            # 检查和处理 NaN 值
            nan_count_X = np.isnan(X).sum()
            nan_count_y = np.isnan(y).sum() if y.dtype.kind == "f" else 0

            if nan_count_X > 0 or nan_count_y > 0:
                self.log(
                    f"⚠️  发现NaN值: X中{nan_count_X}个, y中{nan_count_y}个，正在清理...",
                    "warning",
                )

                # 删除包含 NaN 的行
                if nan_count_X > 0:
                    nan_rows = np.isnan(X).any(axis=1)
                    valid_rows = ~nan_rows
                    X = X[valid_rows]
                    y = y[valid_rows]

                if nan_count_y > 0:
                    valid_y = (
                        ~np.isnan(y)
                        if y.dtype.kind == "f"
                        else np.ones(len(y), dtype=bool)
                    )
                    X = X[valid_y]
                    y = y[valid_y]

                # 验证清理结果
                final_nan_X = np.isnan(X).sum()
                final_nan_y = np.isnan(y).sum() if y.dtype.kind == "f" else 0

                if final_nan_X > 0 or final_nan_y > 0:
                    raise ValueError(
                        f"数据清理后仍有 NaN 值: X={final_nan_X}, y={final_nan_y}"
                    )

                self.log(f"✅ NaN清理完成，剩余数据: {X.shape[0]}行", "info")

            # 处理目标变量
            if task_type in [
                "binary_classification",
                "multiclass_classification",
                "classification",
            ]:
                y = y.astype(np.int64)
            else:
                y = y.astype(np.float32)

            return X, y

        except Exception as e:
            self.log(f"数据准备失败: {str(e)}", "error")
            raise

    def _debug_data_info(self, X_processed, y_processed):
        """简化的数据质量检查，只显示关键警告信息"""
        try:
            # 计算NaN数量
            if isinstance(X_processed, pd.DataFrame):
                total_nan_X = X_processed.isna().sum().sum()
            else:
                total_nan_X = np.isnan(X_processed).sum()

            if isinstance(y_processed, pd.Series):
                total_nan_y = y_processed.isna().sum()
            else:
                total_nan_y = np.isnan(y_processed).sum()

            # 只在有问题时输出警告
            if total_nan_X > 0 or total_nan_y > 0:
                self.log(
                    f"⚠️  数据质量警告: X中有{total_nan_X}个NaN, y中有{total_nan_y}个NaN",
                    "warning",
                )
                self.log("⚠️  这可能导致训练过程中出现NaN权重!", "warning")

        except Exception as e:
            self.log(f"❌ 数据检查失败: {str(e)}", "error")

    def _create_sequences(self, X, y, sequence_length):
        """为LSTM创建序列数据"""
        try:
            X_sequences = []
            y_sequences = []

            for i in range(len(X) - sequence_length + 1):
                X_sequences.append(X[i : i + sequence_length])
                y_sequences.append(y[i + sequence_length - 1])

            return np.array(X_sequences), np.array(y_sequences)
        except Exception as e:
            self.log(f"序列创建失败: {str(e)}", "error")
            raise

    def _execute_bp_neural_network(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """执行BP神经网络训练"""
        try:
            # 获取输入数据
            X = input_data.get("X")
            y = input_data.get("y")

            if X is None or y is None:
                return False, "缺少输入数据X或y", {}

            # 获取配置参数
            task_type = self.get_config_value("task_type", "regression")
            hidden_layers_str = self.get_config_value("hidden_layers", "100,50")
            learning_rate = self.get_config_value("learning_rate", 0.001)
            max_iter = self.get_config_value("max_iter", 200)
            batch_size = self.get_config_value("batch_size", 32)
            early_stopping = self.get_config_value("early_stopping", True)

            self.log(
                f"BP神经网络配置: task_type={task_type}, hidden_layers={hidden_layers_str}, lr={learning_rate}"
            )

            # 解析隐藏层结构
            try:
                hidden_layers = [
                    int(x.strip()) for x in hidden_layers_str.split(",") if x.strip()
                ]
            except ValueError:
                return False, f"隐藏层结构格式错误: {hidden_layers_str}", {}

            # 准备数据
            X_processed, y_processed = self._prepare_data(X, y, task_type)

            # 详细的数据检查和调试信息
            self._debug_data_info(X_processed, y_processed)

            # 确定输出维度
            if task_type == "regression":
                if len(y_processed.shape) == 1:
                    output_size = 1
                    y_processed = y_processed.reshape(-1, 1)
                else:
                    output_size = y_processed.shape[1]
            elif task_type == "binary_classification":
                output_size = 1
                y_processed = y_processed.reshape(-1, 1).astype(np.float32)
            else:  # multiclass_classification
                output_size = len(np.unique(y_processed))

            # 创建模型
            input_size = X_processed.shape[1]
            model = BPNeuralNetwork(input_size, hidden_layers, output_size, task_type)
            model = model.to(self.device)

            # 创建数据加载器
            X_tensor = torch.FloatTensor(X_processed).to(self.device)
            y_tensor = torch.FloatTensor(y_processed).to(self.device)

            if task_type == "multiclass_classification":
                y_tensor = torch.LongTensor(y_processed.flatten()).to(self.device)

            dataset = TensorDataset(X_tensor, y_tensor)
            dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)

            # 定义损失函数和优化器
            if task_type == "regression":
                criterion = nn.MSELoss()
            elif task_type == "binary_classification":
                criterion = nn.BCELoss()
            else:  # multiclass_classification
                criterion = nn.CrossEntropyLoss()

            optimizer = optim.Adam(model.parameters(), lr=learning_rate)

            # 训练模型
            loss_history = []
            best_loss = float("inf")
            patience_counter = 0
            patience = 10

            self.log(f"开始训练BP神经网络，最大迭代次数: {max_iter}")

            for epoch in range(max_iter):
                model.train()
                epoch_loss = 0.0

                for batch_X, batch_y in dataloader:
                    optimizer.zero_grad()
                    outputs = model(batch_X)

                    if task_type == "multiclass_classification":
                        loss = criterion(outputs, batch_y)
                    else:
                        loss = criterion(outputs, batch_y)

                    loss.backward()
                    optimizer.step()
                    epoch_loss += loss.item()

                avg_loss = epoch_loss / len(dataloader)
                loss_history.append(avg_loss)

                if (epoch + 1) % 10 == 0:
                    self.log(f"Epoch {epoch + 1}/{max_iter}, Loss: {avg_loss:.6f}")

                # 早停检查
                if early_stopping:
                    if avg_loss < best_loss:
                        best_loss = avg_loss
                        patience_counter = 0
                    else:
                        patience_counter += 1
                        if patience_counter >= patience:
                            self.log(f"早停触发，在第 {epoch + 1} 轮停止训练")
                            break

            # 保存模型并设置评估模式
            model.eval()
            model.task_type = task_type
            model.feature_names = list(X.columns) if hasattr(X, "columns") else None

            # 创建损失曲线数据
            loss_df = pd.DataFrame(
                {"epoch": range(1, len(loss_history) + 1), "loss": loss_history}
            )

            # 准备输出数据
            output_data = {
                "model": model,
                "loss_curve": loss_df,
                "execution_log": f"BP神经网络训练完成，共训练 {len(loss_history)} 轮，最终损失: {loss_history[-1]:.6f}",
                "model_info": {
                    "model_type": "BPNeuralNetwork",
                    "task_type": task_type,
                    "input_size": input_size,
                    "hidden_layers": hidden_layers,
                    "output_size": output_size,
                    "final_loss": loss_history[-1],
                    "epochs_trained": len(loss_history),
                    "device": str(self.device),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            self.log(f"BP神经网络训练完成，最终损失: {loss_history[-1]:.6f}")
            return (
                True,
                f"BP神经网络训练成功，训练 {len(loss_history)} 轮",
                saved_output,
            )

        except Exception as e:
            error_msg = f"BP神经网络训练失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_lstm_neural_network(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """执行LSTM神经网络训练"""
        try:
            # 获取输入数据
            X = input_data.get("X")
            y = input_data.get("y")

            if X is None or y is None:
                return False, "缺少输入数据X或y", {}

            # 获取配置参数
            task_type = self.get_config_value("task_type", "regression")
            sequence_length = self.get_config_value("sequence_length", 10)
            lstm_units_str = self.get_config_value("lstm_units", "50,25")
            dropout_rate = self.get_config_value("dropout_rate", 0.2)
            learning_rate = self.get_config_value("learning_rate", 0.001)
            epochs = self.get_config_value("epochs", 100)
            batch_size = self.get_config_value("batch_size", 32)
            early_stopping_patience = self.get_config_value(
                "early_stopping_patience", 10
            )
            optimizer_name = self.get_config_value("optimizer", "adam")

            self.log(
                f"LSTM配置: task_type={task_type}, sequence_length={sequence_length}, lstm_units={lstm_units_str}"
            )

            # 解析LSTM层结构
            try:
                lstm_units = [
                    int(x.strip()) for x in lstm_units_str.split(",") if x.strip()
                ]
            except ValueError:
                return False, f"LSTM层结构格式错误: {lstm_units_str}", {}

            # 准备数据
            X_processed, y_processed = self._prepare_data(X, y, task_type)

            # 创建序列数据
            X_sequences, y_sequences = self._create_sequences(
                X_processed, y_processed, sequence_length
            )

            if len(X_sequences) == 0:
                return False, f"序列长度 {sequence_length} 太大，无法创建有效序列", {}

            self.log(
                f"创建序列数据: {X_sequences.shape}, 目标数据: {y_sequences.shape}"
            )

            # 确定输出维度
            if task_type == "regression":
                if len(y_sequences.shape) == 1:
                    output_size = 1
                    y_sequences = y_sequences.reshape(-1, 1)
                else:
                    output_size = y_sequences.shape[1]
            elif task_type == "binary_classification":
                output_size = 1
                y_sequences = y_sequences.reshape(-1, 1).astype(np.float32)
            else:  # multiclass_classification
                output_size = len(np.unique(y_sequences))

            # 创建模型
            input_size = X_sequences.shape[2]  # 特征维度
            model = LSTMNeuralNetwork(
                input_size, lstm_units, output_size, dropout_rate, task_type
            )
            model = model.to(self.device)

            # 创建数据加载器
            X_tensor = torch.FloatTensor(X_sequences).to(self.device)
            y_tensor = torch.FloatTensor(y_sequences).to(self.device)

            if task_type == "multiclass_classification":
                y_tensor = torch.LongTensor(y_sequences.flatten()).to(self.device)

            dataset = TensorDataset(X_tensor, y_tensor)
            dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)

            # 定义损失函数和优化器
            if task_type == "regression":
                criterion = nn.MSELoss()
            elif task_type == "binary_classification":
                criterion = nn.BCELoss()
            else:  # multiclass_classification
                criterion = nn.CrossEntropyLoss()

            # 选择优化器
            if optimizer_name == "adam":
                optimizer = optim.Adam(model.parameters(), lr=learning_rate)
            elif optimizer_name == "rmsprop":
                optimizer = optim.RMSprop(model.parameters(), lr=learning_rate)
            elif optimizer_name == "sgd":
                optimizer = optim.SGD(model.parameters(), lr=learning_rate)
            else:
                optimizer = optim.Adam(model.parameters(), lr=learning_rate)

            # 训练模型
            loss_history = []
            best_loss = float("inf")
            patience_counter = 0

            self.log(f"开始训练LSTM神经网络，最大轮数: {epochs}")

            for epoch in range(epochs):
                model.train()
                epoch_loss = 0.0

                for batch_X, batch_y in dataloader:
                    optimizer.zero_grad()
                    outputs = model(batch_X)

                    if task_type == "multiclass_classification":
                        loss = criterion(outputs, batch_y)
                    else:
                        loss = criterion(outputs, batch_y)

                    loss.backward()
                    optimizer.step()
                    epoch_loss += loss.item()

                avg_loss = epoch_loss / len(dataloader)
                loss_history.append(avg_loss)

                if (epoch + 1) % 10 == 0:
                    self.log(f"Epoch {epoch + 1}/{epochs}, Loss: {avg_loss:.6f}")

                # 早停检查
                if avg_loss < best_loss:
                    best_loss = avg_loss
                    patience_counter = 0
                else:
                    patience_counter += 1
                    if patience_counter >= early_stopping_patience:
                        self.log(f"早停触发，在第 {epoch + 1} 轮停止训练")
                        break

            # 保存LSTM模型并设置评估模式
            model.eval()
            model.sequence_length = sequence_length
            model.task_type = task_type
            model.feature_names = list(X.columns) if hasattr(X, "columns") else None
            model.input_size = X_processed.shape[1]
            model.output_size = output_size

            # 创建损失曲线数据
            loss_df = pd.DataFrame(
                {"epoch": range(1, len(loss_history) + 1), "loss": loss_history}
            )

            # 准备输出数据
            output_data = {
                "model": model,
                "loss_curve": loss_df,
                "execution_log": f"LSTM神经网络训练完成，共训练 {len(loss_history)} 轮，最终损失: {loss_history[-1]:.6f}",
                "model_info": {
                    "model_type": "LSTMNeuralNetwork",
                    "task_type": task_type,
                    "input_size": input_size,
                    "lstm_units": lstm_units,
                    "output_size": output_size,
                    "sequence_length": sequence_length,
                    "final_loss": loss_history[-1],
                    "epochs_trained": len(loss_history),
                    "device": str(self.device),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            self.log(f"LSTM神经网络训练完成，最终损失: {loss_history[-1]:.6f}")
            return (
                True,
                f"LSTM神经网络训练成功，训练 {len(loss_history)} 轮",
                saved_output,
            )

        except Exception as e:
            error_msg = f"LSTM神经网络训练失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}
