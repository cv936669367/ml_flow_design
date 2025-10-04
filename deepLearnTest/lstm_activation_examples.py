#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LSTM激活函数示例
展示不同任务类型下LSTM模型的激活函数使用
"""

import torch
import torch.nn as nn
import torch.nn.functional as F

class RegressionLSTM(nn.Module):
    """回归任务的LSTM - 不需要输出激活函数"""
    
    def __init__(self, input_size, hidden_size, num_layers, output_size, dropout=0.2):
        super(RegressionLSTM, self).__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        # LSTM层（内部已有sigmoid和tanh激活函数）
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            batch_first=True
        )
        
        # 全连接层 - 回归任务不需要激活函数
        self.fc = nn.Linear(hidden_size, output_size)
        self.dropout = nn.Dropout(dropout)
        
    def forward(self, x):
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        
        out, _ = self.lstm(x, (h0, c0))
        out = self.dropout(out[:, -1, :])
        out = self.fc(out)  # 直接输出，无激活函数
        
        return out

class BinaryClassificationLSTM(nn.Module):
    """二分类任务的LSTM - 使用Sigmoid激活函数"""
    
    def __init__(self, input_size, hidden_size, num_layers, output_size=1, dropout=0.2):
        super(BinaryClassificationLSTM, self).__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            batch_first=True
        )
        
        self.fc = nn.Linear(hidden_size, output_size)
        self.dropout = nn.Dropout(dropout)
        
    def forward(self, x):
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        
        out, _ = self.lstm(x, (h0, c0))
        out = self.dropout(out[:, -1, :])
        out = self.fc(out)
        out = torch.sigmoid(out)  # Sigmoid激活函数，输出0-1概率
        
        return out

class MultiClassificationLSTM(nn.Module):
    """多分类任务的LSTM - 使用Softmax激活函数"""
    
    def __init__(self, input_size, hidden_size, num_layers, num_classes, dropout=0.2):
        super(MultiClassificationLSTM, self).__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            batch_first=True
        )
        
        self.fc = nn.Linear(hidden_size, num_classes)
        self.dropout = nn.Dropout(dropout)
        
    def forward(self, x):
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        
        out, _ = self.lstm(x, (h0, c0))
        out = self.dropout(out[:, -1, :])
        out = self.fc(out)
        out = F.softmax(out, dim=1)  # Softmax激活函数，输出类别概率分布
        
        return out

class EnhancedLSTM(nn.Module):
    """增强版LSTM - 在全连接层前添加激活函数增强非线性能力"""
    
    def __init__(self, input_size, hidden_size, num_layers, output_size, dropout=0.2):
        super(EnhancedLSTM, self).__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            batch_first=True
        )
        
        # 多层全连接网络
        self.fc1 = nn.Linear(hidden_size, hidden_size // 2)
        self.fc2 = nn.Linear(hidden_size // 2, output_size)
        self.dropout = nn.Dropout(dropout)
        
    def forward(self, x):
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        
        out, _ = self.lstm(x, (h0, c0))
        out = self.dropout(out[:, -1, :])
        
        # 添加ReLU激活函数增强非线性能力
        out = F.relu(self.fc1(out))
        out = self.dropout(out)
        out = self.fc2(out)  # 最后一层根据任务决定是否需要激活函数
        
        return out

class AttentionLSTM(nn.Module):
    """带注意力机制的LSTM"""
    
    def __init__(self, input_size, hidden_size, num_layers, output_size, dropout=0.2):
        super(AttentionLSTM, self).__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            batch_first=True
        )
        
        # 注意力机制
        self.attention = nn.Linear(hidden_size, 1)
        self.fc = nn.Linear(hidden_size, output_size)
        self.dropout = nn.Dropout(dropout)
        
    def forward(self, x):
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        
        # LSTM输出所有时间步
        lstm_out, _ = self.lstm(x, (h0, c0))  # (batch, seq_len, hidden_size)
        
        # 计算注意力权重
        attention_weights = F.softmax(self.attention(lstm_out), dim=1)  # (batch, seq_len, 1)
        
        # 加权求和
        context = torch.sum(attention_weights * lstm_out, dim=1)  # (batch, hidden_size)
        
        # 输出层
        out = self.dropout(context)
        out = self.fc(out)
        
        return out

# 使用示例
def example_usage():
    """使用示例"""
    batch_size = 32
    seq_length = 50
    input_size = 10
    hidden_size = 64
    num_layers = 2
    
    # 创建测试数据
    x = torch.randn(batch_size, seq_length, input_size)
    
    print("LSTM激活函数使用示例")
    print("=" * 50)
    
    # 1. 回归任务
    print("1. 回归任务 (无输出激活函数)")
    regression_model = RegressionLSTM(input_size, hidden_size, num_layers, 1)
    regression_output = regression_model(x)
    print(f"   输出形状: {regression_output.shape}")
    print(f"   输出范围: [{regression_output.min():.3f}, {regression_output.max():.3f}]")
    
    # 2. 二分类任务
    print("\n2. 二分类任务 (Sigmoid激活函数)")
    binary_model = BinaryClassificationLSTM(input_size, hidden_size, num_layers, 1)
    binary_output = binary_model(x)
    print(f"   输出形状: {binary_output.shape}")
    print(f"   输出范围: [{binary_output.min():.3f}, {binary_output.max():.3f}] (概率)")
    
    # 3. 多分类任务
    print("\n3. 多分类任务 (Softmax激活函数)")
    num_classes = 5
    multi_model = MultiClassificationLSTM(input_size, hidden_size, num_layers, num_classes)
    multi_output = multi_model(x)
    print(f"   输出形状: {multi_output.shape}")
    print(f"   每行概率和: {multi_output.sum(dim=1)[0]:.3f} (应该接近1.0)")
    
    # 4. 增强版LSTM
    print("\n4. 增强版LSTM (中间层使用ReLU)")
    enhanced_model = EnhancedLSTM(input_size, hidden_size, num_layers, 1)
    enhanced_output = enhanced_model(x)
    print(f"   输出形状: {enhanced_output.shape}")
    print(f"   输出范围: [{enhanced_output.min():.3f}, {enhanced_output.max():.3f}]")
    
    # 5. 注意力LSTM
    print("\n5. 注意力LSTM")
    attention_model = AttentionLSTM(input_size, hidden_size, num_layers, 1)
    attention_output = attention_model(x)
    print(f"   输出形状: {attention_output.shape}")
    print(f"   输出范围: [{attention_output.min():.3f}, {attention_output.max():.3f}]")

if __name__ == "__main__":
    example_usage()