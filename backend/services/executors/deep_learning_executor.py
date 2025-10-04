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
            # 数据准备开始

            # 转换为numpy数组
            if isinstance(X, pd.DataFrame):
                self.log(f"🔍 DEBUG: X 是 DataFrame，转换为 numpy", "info")
                X = X.values
            if isinstance(y, pd.DataFrame):
                self.log(f"🔍 DEBUG: y 是 DataFrame，转换为 numpy", "info")
                y = y.values
            if isinstance(y, pd.Series):
                self.log(f"🔍 DEBUG: y 是 Series，转换为 numpy", "info")
                y = y.values

            X = np.array(X, dtype=np.float32)
            y = np.array(y)

            # 转换后的数据信息

            # 处理目标变量
            if task_type in [
                "binary_classification",
                "multiclass_classification",
                "classification",
            ]:
                # 假设分类标签已经是数值型或已经过预处理
                # 数据预处理应该由专门的预处理节点处理
                y = y.astype(np.int64)
            else:
                y = y.astype(np.float32)

            # 最终数据信息

            # 直接返回处理后的数据，不进行内部分割
            # 数据分割应该由专门的train_test_split节点处理
            return X, y

        except Exception as e:
            self.log(f"数据准备失败: {str(e)}", "error")
            raise

    def _train_model_simple(
        self, model, X_train, y_train, learning_rate, max_iter, batch_size, task_type
    ):
        """简化的模型训练方法，不使用验证集"""
        try:
            # 训练模型开始

            # 准备数据
            X_train_tensor = torch.FloatTensor(X_train).to(self.device)
            y_train_tensor = (
                torch.FloatTensor(y_train).to(self.device)
                if task_type == "regression"
                else torch.LongTensor(y_train).to(self.device)
            )

            train_dataset = TensorDataset(X_train_tensor, y_train_tensor)
            train_loader = DataLoader(
                train_dataset, batch_size=batch_size, shuffle=True
            )

            # 优化器和损失函数
            optimizer = optim.Adam(model.parameters(), lr=learning_rate)
            if task_type in [
                "binary_classification",
                "multiclass_classification",
                "classification",
            ]:
                criterion = nn.CrossEntropyLoss()
                criterion_name = "CrossEntropyLoss"
            else:
                criterion = nn.MSELoss()
                criterion_name = "MSELoss"

            # 训练循环
            loss_history = []
            training_logs = []

            # 记录训练开始信息
            training_logs.append(f"开始训练BP神经网络")
            training_logs.append(f"训练数据形状: {X_train.shape}")
            training_logs.append(
                f"批次大小: {batch_size}, 总批次数: {len(train_loader)}"
            )
            training_logs.append(f"优化器: Adam, 学习率: {learning_rate}")
            training_logs.append(f"损失函数: {criterion_name}")
            training_logs.append(f"设备: {self.device}")
            training_logs.append("=" * 50)

            training_logs.append("=" * 50)

            for epoch in range(max_iter):
                model.train()
                epoch_loss = 0.0
                batch_count = 0

                for batch_X, batch_y in train_loader:
                    optimizer.zero_grad()
                    outputs = model(batch_X)

                    if task_type == "regression":
                        loss = criterion(outputs.squeeze(), batch_y)
                    else:
                        loss = criterion(outputs, batch_y)

                    loss.backward()
                    optimizer.step()
                    epoch_loss += loss.item()
                    batch_count += 1

                avg_loss = epoch_loss / len(train_loader)
                loss_history.append(avg_loss)

                # 记录每个epoch的详细信息
                if epoch == 0 or (epoch + 1) % 10 == 0 or epoch == max_iter - 1:
                    log_msg = f"Epoch {epoch + 1:4d}/{max_iter}: Loss = {avg_loss:.6f}, 处理批次: {batch_count}"
                    training_logs.append(log_msg)
                    self.log(log_msg, "info")

                # 记录损失变化趋势
                if epoch > 0:
                    loss_change = avg_loss - loss_history[-2]
                    if epoch == 1 or (epoch + 1) % 20 == 0:
                        trend = "下降" if loss_change < 0 else "上升"
                        training_logs.append(
                            f"  损失变化: {loss_change:+.6f} ({trend})"
                        )

            # 记录训练完成信息
            training_logs.append("=" * 50)
            training_logs.append(f"训练完成! 总轮次: {max_iter}")
            training_logs.append(f"初始损失: {loss_history[0]:.6f}")
            training_logs.append(f"最终损失: {loss_history[-1]:.6f}")
            training_logs.append(f"损失降幅: {loss_history[0] - loss_history[-1]:.6f}")
            training_logs.append(
                f"损失降幅比例: {((loss_history[0] - loss_history[-1]) / loss_history[0] * 100):.2f}%"
            )

            return loss_history, training_logs

        except Exception as e:
            error_msg = f"模型训练失败: {str(e)}"
            self.log(error_msg, "error")
            raise

    def _execute_bp_neural_network(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """执行BP神经网络"""
        try:
            # BP神经网络执行开始

            # 获取配置
            task_type = self.get_config_value("task_type", "regression")
            hidden_layers = self.get_config_value("hidden_layers", "100,50")
            learning_rate = self.get_config_value("learning_rate", 0.001)
            max_iter = self.get_config_value("max_iter", 200)
            batch_size = self.get_config_value("batch_size", 32)
            early_stopping = self.get_config_value("early_stopping", True)

            # 配置信息

            # 获取数据
            X = input_data.get("X")
            y = input_data.get("y")

            # 输入数据信息

            if X is None or y is None:
                return False, "缺少训练数据X或目标变量y", {}

            # 准备数据
            X_processed, y_processed = self._prepare_data(X, y, task_type)

            # 解析隐藏层结构
            hidden_sizes = [int(x.strip()) for x in hidden_layers.split(",")]

            # 创建模型
            # 修复output_size计算逻辑，确保与CrossEntropyLoss兼容
            if task_type in [
                "binary_classification",
                "multiclass_classification",
                "classification",
            ]:
                num_classes = len(np.unique(y_processed))
                # 对于分类任务，输出维度必须等于类别数，且至少为2
                # 这确保了与CrossEntropyLoss的兼容性
                if (
                    task_type in ["binary_classification", "classification"]
                    and num_classes == 2
                ):
                    output_size = 2  # 二分类固定使用2个输出节点
                else:
                    output_size = max(num_classes, 2)  # 多分类至少2个输出节点
            else:
                # 回归任务 - 根据目标变量的列数确定输出维度
                if len(y_processed.shape) > 1:
                    output_size = y_processed.shape[1]  # 多输出回归
                else:
                    output_size = 1  # 单输出回归

            model = BPNeuralNetwork(
                input_size=X_processed.shape[1],
                hidden_sizes=hidden_sizes,
                output_size=output_size,
                task_type=task_type,
            ).to(self.device)

            # 模型创建成功

            # 训练模型 - 使用全部数据进行训练
            loss_history, training_logs = self._train_model_simple(
                model,
                X_processed,
                y_processed,
                learning_rate,
                max_iter,
                batch_size,
                task_type,
            )

            # 记录执行日志 - 整合训练过程日志
            execution_log = [
                f"BP神经网络执行开始",
                f"任务类型: {task_type}",
                f"隐藏层结构: {hidden_layers}",
                f"学习率: {learning_rate}",
                f"最大迭代次数: {max_iter}",
                f"批次大小: {batch_size}",
                f"早停: {'启用' if early_stopping else '禁用'}",
                f"设备: {self.device}",
                f"训练样本数: {len(X_processed)}",
                "",
                "=== 训练过程详情 ===",
            ]

            # 添加训练过程日志
            execution_log.extend(training_logs)

            # 添加最终总结
            execution_log.extend(
                [
                    "",
                    "=== 执行完成 ===",
                    f"BP神经网络训练完成",
                    f"最终损失: {loss_history[-1]:.6f}",
                    f"模型已保存到内存",
                ]
            )

            # 准备损失曲线数据
            loss_df = pd.DataFrame(
                {"epoch": list(range(1, len(loss_history) + 1)), "loss": loss_history}
            )

            output_data = {
                "model": self._save_model_to_minio(model, "bp_neural_network_model"),
                "loss_curve": loss_df,
                "execution_log": "\n".join(execution_log),
                "model_info": {
                    "model_type": "BP神经网络",
                    "task_type": task_type,
                    "hidden_layers": hidden_layers,
                    "learning_rate": learning_rate,
                    "max_iter": max_iter,
                    "batch_size": batch_size,
                    "early_stopping": early_stopping,
                    "n_features": X_processed.shape[1],
                    "n_samples": len(X_processed),
                    "device": str(self.device),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)
            return (
                True,
                f"BP神经网络训练完成，最终损失: {loss_history[-1]:.6f}",
                saved_output,
            )

        except Exception as e:
            self.log(f"BP神经网络执行失败: {str(e)}", level="error")
            return False, f"BP神经网络执行失败: {str(e)}", {}

    def _execute_lstm_neural_network(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """执行LSTM神经网络"""
        try:
            # 获取配置
            task_type = self.get_config_value("task_type", "regression")
            sequence_length = self.get_config_value("sequence_length", 10)
            lstm_units = self.get_config_value("lstm_units", "50,25")
            dropout_rate = self.get_config_value("dropout_rate", 0.2)
            learning_rate = self.get_config_value("learning_rate", 0.001)
            epochs = self.get_config_value("epochs", 100)
            batch_size = self.get_config_value("batch_size", 32)
            early_stopping_patience = self.get_config_value(
                "early_stopping_patience", 10
            )

            # 获取数据
            X = input_data.get("X")
            y = input_data.get("y")

            if X is None or y is None:
                return False, "缺少训练数据X或目标变量y", {}

            # 准备序列数据
            X_data, y_data = self._prepare_sequence_data(X, y, sequence_length, task_type)

            # 解析LSTM层结构
            lstm_sizes = [int(x.strip()) for x in lstm_units.split(",")]

            # 创建模型
            # 修复output_size计算逻辑，确保与CrossEntropyLoss兼容
            if task_type in [
                "binary_classification",
                "multiclass_classification",
                "classification",
            ]:
                num_classes = len(np.unique(y_data))
                # 对于分类任务，输出维度必须等于类别数，且至少为2
                # 这确保了与CrossEntropyLoss的兼容性
                if (
                    task_type in ["binary_classification", "classification"]
                    and num_classes == 2
                ):
                    output_size = 2  # 二分类固定使用2个输出节点
                else:
                    output_size = max(num_classes, 2)  # 多分类至少2个输出节点
            else:
                # 回归任务 - 根据目标变量的列数确定输出维度
                if len(y_data.shape) > 1:
                    output_size = y_data.shape[1]  # 多输出回归
                else:
                    output_size = 1  # 单输出回归

            model = LSTMNeuralNetwork(
                input_size=X_data.shape[2],
                lstm_sizes=lstm_sizes,
                output_size=output_size,
                dropout_rate=dropout_rate,
                task_type=task_type,
            ).to(self.device)

            # 训练模型
            loss_history, training_logs = self._train_lstm_model(
                model,
                X_data,
                y_data,
                learning_rate,
                epochs,
                batch_size,
                early_stopping_patience,
                task_type,
            )

            # 记录执行日志 - 整合训练过程日志
            execution_log = [
                f"LSTM神经网络执行开始",
                f"任务类型: {task_type}",
                f"序列长度: {sequence_length}",
                f"LSTM层结构: {lstm_units}",
                f"学习率: {learning_rate}",
                f"训练轮数: {epochs}",
                f"批次大小: {batch_size}",
                f"设备: {self.device}",
                f"训练样本数: {len(X_data)}",
                "",
                "=== 训练过程详情 ===",
            ]

            # 添加训练过程日志
            execution_log.extend(training_logs)

            # 添加最终总结
            execution_log.extend(
                [
                    "",
                    "=== 执行完成 ===",
                    f"LSTM神经网络训练完成",
                    f"最终损失: {loss_history[-1]:.6f}",
                    f"模型已保存到内存",
                ]
            )

            # 准备损失曲线数据
            loss_df = pd.DataFrame(
                {"epoch": list(range(1, len(loss_history) + 1)), "loss": loss_history}
            )

            output_data = {
                "model": self._save_model_to_minio(model, "lstm_neural_network_model"),
                "loss_curve": loss_df,
                "execution_log": "\n".join(execution_log),
                "model_info": {
                    "model_type": "LSTM神经网络",
                    "task_type": task_type,
                    "sequence_length": sequence_length,
                    "lstm_units": lstm_units,
                    "dropout_rate": dropout_rate,
                    "learning_rate": learning_rate,
                    "epochs": epochs,
                    "batch_size": batch_size,
                    "n_features": X_data.shape[2],
                    "n_samples": len(X_data),
                    "device": str(self.device),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)
            return (
                True,
                f"LSTM神经网络训练完成，最终损失: {loss_history[-1]:.6f}",
                saved_output,
            )

        except Exception as e:
            self.log(f"LSTM神经网络执行失败: {str(e)}", level="error")
            return False, f"LSTM神经网络执行失败: {str(e)}", {}

    def _prepare_sequence_data(self, X, y, sequence_length, task_type):
        """准备LSTM序列数据"""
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

            # 处理目标变量类型转换
            if task_type in [
                "binary_classification",
                "multiclass_classification",
                "classification",
            ]:
                # 假设分类标签已经是数值型或已经过预处理
                # 数据预处理应该由专门的预处理节点处理
                y = y.astype(np.int64)
            else:
                y = y.astype(np.float32)

            # 创建序列数据
            X_sequences = []
            y_sequences = []

            for i in range(len(X) - sequence_length + 1):
                X_sequences.append(X[i : i + sequence_length])
                y_sequences.append(y[i + sequence_length - 1])

            X_sequences = np.array(X_sequences)
            y_sequences = np.array(y_sequences)

            return X_sequences, y_sequences

        except Exception as e:
            self.log(f"序列数据准备失败: {str(e)}", "error")
            raise

    def _train_model(
        self,
        model,
        X_train,
        y_train,
        X_val,
        y_val,
        learning_rate,
        max_iter,
        batch_size,
        early_stopping,
        task_type,
    ):
        """训练BP神经网络模型"""
        # 创建数据加载器
        train_dataset = TensorDataset(
            torch.FloatTensor(X_train).to(self.device),
            (
                torch.FloatTensor(y_train).to(self.device)
                if task_type == "regression"
                else torch.LongTensor(y_train).to(self.device)
            ),
        )
        train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)

        # 定义优化器和损失函数
        optimizer = optim.Adam(model.parameters(), lr=learning_rate)
        if task_type in [
            "binary_classification",
            "multiclass_classification",
            "classification",
        ]:
            criterion = nn.CrossEntropyLoss()
        else:
            criterion = nn.MSELoss()

        # 训练循环
        loss_history = []
        best_val_loss = float("inf")
        patience_counter = 0

        for epoch in range(max_iter):
            model.train()
            epoch_loss = 0.0

            for batch_X, batch_y in train_loader:
                optimizer.zero_grad()
                outputs = model(batch_X)

                if task_type == "regression":
                    loss = criterion(outputs.squeeze(), batch_y)
                else:
                    loss = criterion(outputs, batch_y)

                loss.backward()
                optimizer.step()
                epoch_loss += loss.item()

            avg_loss = epoch_loss / len(train_loader)
            loss_history.append(avg_loss)

            # 验证
            if early_stopping:
                model.eval()
                with torch.no_grad():
                    X_val_tensor = torch.FloatTensor(X_val).to(self.device)
                    y_val_tensor = (
                        torch.FloatTensor(y_val).to(self.device)
                        if task_type == "regression"
                        else torch.LongTensor(y_val).to(self.device)
                    )
                    val_outputs = model(X_val_tensor)

                    if task_type == "regression":
                        val_loss = criterion(val_outputs.squeeze(), y_val_tensor).item()
                    else:
                        val_loss = criterion(val_outputs, y_val_tensor).item()

                    if val_loss < best_val_loss:
                        best_val_loss = val_loss
                        patience_counter = 0
                    else:
                        patience_counter += 1

                    if patience_counter >= 10:  # 早停耐心值
                        self.log(f"早停触发，在第{epoch+1}轮停止训练")
                        break

            if (epoch + 1) % 20 == 0:
                self.log(f"Epoch {epoch+1}/{max_iter}, Loss: {avg_loss:.6f}")

        return loss_history

    def _train_lstm_model(
        self,
        model,
        X_train,
        y_train,
        learning_rate,
        epochs,
        batch_size,
        early_stopping,
        task_type,
    ):
        """训练LSTM神经网络模型"""
        # 创建数据加载器
        train_dataset = TensorDataset(
            torch.FloatTensor(X_train).to(self.device),
            (
                torch.FloatTensor(y_train).to(self.device)
                if task_type == "regression"
                else torch.LongTensor(y_train).to(self.device)
            ),
        )
        train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)

        # 定义优化器和损失函数
        optimizer = optim.Adam(model.parameters(), lr=learning_rate)

        if task_type in [
            "binary_classification",
            "multiclass_classification",
            "classification",
        ]:
            criterion = nn.CrossEntropyLoss()
        else:
            criterion = nn.MSELoss()

        # 训练循环
        loss_history = []
        training_logs = []
        best_loss = float("inf")
        patience_counter = 0
        patience = 10  # 早停耐心值

        # 记录训练开始信息
        training_logs.append(f"开始训练LSTM神经网络")
        training_logs.append(f"训练数据形状: {X_train.shape}")
        training_logs.append(
            f"序列长度: {X_train.shape[1]}, 特征数: {X_train.shape[2]}"
        )
        training_logs.append(f"批次大小: {batch_size}, 总批次数: {len(train_loader)}")
        training_logs.append(f"优化器: Adam, 学习率: {learning_rate}")
        training_logs.append(
            f"损失函数: {'CrossEntropyLoss' if task_type in ['binary_classification', 'multiclass_classification', 'classification'] else 'MSELoss'}"
        )
        training_logs.append(f"早停: {'启用' if early_stopping else '禁用'}")
        training_logs.append(f"设备: {self.device}")
        training_logs.append("=" * 50)

        for epoch in range(epochs):
            model.train()
            epoch_loss = 0.0
            batch_count = 0

            for batch_X, batch_y in train_loader:
                optimizer.zero_grad()
                outputs = model(batch_X)

                if task_type == "regression":
                    loss = criterion(outputs.squeeze(), batch_y)
                else:
                    loss = criterion(outputs, batch_y)

                loss.backward()
                optimizer.step()
                epoch_loss += loss.item()
                batch_count += 1

            avg_loss = epoch_loss / len(train_loader)
            loss_history.append(avg_loss)

            # 记录每个epoch的详细信息
            if epoch == 0 or (epoch + 1) % 10 == 0 or epoch == epochs - 1:
                log_msg = f"Epoch {epoch + 1:4d}/{epochs}: Loss = {avg_loss:.6f}, 处理批次: {batch_count}"
                if early_stopping:
                    log_msg += f", 耐心计数: {patience_counter}/{patience}"
                training_logs.append(log_msg)
                self.log(log_msg, "info")

            # 早停检查
            if early_stopping:
                if avg_loss < best_loss:
                    best_loss = avg_loss
                    patience_counter = 0
                    if epoch > 0 and (epoch + 1) % 20 == 0:
                        training_logs.append(f"  新的最佳损失: {best_loss:.6f}")
                else:
                    patience_counter += 1

                if patience_counter >= patience:
                    early_stop_msg = f"早停触发，在第{epoch+1}轮停止训练"
                    training_logs.append(early_stop_msg)
                    self.log(early_stop_msg, "info")
                    break

            # 记录损失变化趋势
            if epoch > 0:
                loss_change = avg_loss - loss_history[-2]
                if epoch == 1 or (epoch + 1) % 20 == 0:
                    trend = "下降" if loss_change < 0 else "上升"
                    training_logs.append(f"  损失变化: {loss_change:+.6f} ({trend})")

        # 记录训练完成信息
        training_logs.append("=" * 50)
        training_logs.append(f"训练完成! 实际轮次: {len(loss_history)}")
        training_logs.append(f"初始损失: {loss_history[0]:.6f}")
        training_logs.append(f"最终损失: {loss_history[-1]:.6f}")
        training_logs.append(f"损失降幅: {loss_history[0] - loss_history[-1]:.6f}")
        training_logs.append(
            f"损失降幅比例: {((loss_history[0] - loss_history[-1]) / loss_history[0] * 100):.2f}%"
        )
        if early_stopping:
            training_logs.append(f"最佳损失: {best_loss:.6f}")

        return loss_history, training_logs


class BPNeuralNetwork(nn.Module):
    """BP神经网络模型"""

    def __init__(self, input_size, hidden_sizes, output_size, task_type="regression"):
        super(BPNeuralNetwork, self).__init__()
        self.task_type = task_type

        layers = []
        prev_size = input_size

        # 根据任务类型选择激活函数
        activation_fn = self._get_activation_function(task_type)

        # 添加隐藏层
        for hidden_size in hidden_sizes:
            layers.append(nn.Linear(prev_size, hidden_size))
            layers.append(activation_fn)
            layers.append(nn.Dropout(0.2))
            prev_size = hidden_size

        # 添加输出层
        layers.append(nn.Linear(prev_size, output_size))

        self.network = nn.Sequential(*layers)

    def _get_activation_function(self, task_type):
        """根据任务类型选择隐藏层激活函数"""
        # 统一使用ReLU作为隐藏层激活函数，避免梯度消失问题
        # ReLU在大多数情况下都表现良好，计算效率高
        return nn.ReLU()

    def forward(self, x):
        x = self.network(x)
        return x


class LSTMNeuralNetwork(nn.Module):
    """LSTM神经网络模型"""

    def __init__(
        self,
        input_size,
        lstm_sizes,
        output_size,
        dropout_rate=0.2,
        task_type="regression",
    ):
        super(LSTMNeuralNetwork, self).__init__()
        self.task_type = task_type

        # 根据任务类型调整dropout率
        if task_type == "regression":
            dropout_rate = min(dropout_rate, 0.1)  # 回归任务使用较低的dropout
        elif task_type == "binary_classification":
            dropout_rate = min(dropout_rate, 0.2)  # 二分类使用中等dropout
        else:  # multiclass_classification
            dropout_rate = min(dropout_rate, 0.3)  # 多分类可以使用较高dropout

        # LSTM层
        self.lstm_layers = nn.ModuleList()
        prev_size = input_size

        for i, lstm_size in enumerate(lstm_sizes):
            self.lstm_layers.append(
                nn.LSTM(
                    prev_size,
                    lstm_size,
                    batch_first=True,
                    dropout=dropout_rate if i < len(lstm_sizes) - 1 else 0,
                )
            )
            prev_size = lstm_size

        # 全连接层
        self.fc = nn.Linear(prev_size, output_size)
        self.dropout = nn.Dropout(dropout_rate)

    def forward(self, x):
        # 通过LSTM层
        for lstm in self.lstm_layers:
            x, _ = lstm(x)

        # 取最后一个时间步的输出
        x = x[:, -1, :]

        # Dropout
        x = self.dropout(x)

        # 全连接层
        x = self.fc(x)

        return x
