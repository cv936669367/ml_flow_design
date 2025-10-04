#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PyTorch LSTM GPU测试文件
测试LSTM模型的创建、训练，并检测GPU可用性
"""

import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import os

class SimpleLSTM(nn.Module):
    """简单的LSTM模型"""
    
    def __init__(self, input_size, hidden_size, num_layers, output_size, dropout=0.2):
        super(SimpleLSTM, self).__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        # LSTM层
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            batch_first=True
        )
        
        # 全连接层
        self.fc = nn.Linear(hidden_size, output_size)
        self.dropout = nn.Dropout(dropout)
        
    def forward(self, x):
        # 初始化隐藏状态
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        
        # LSTM前向传播
        out, _ = self.lstm(x, (h0, c0))
        
        # 取最后一个时间步的输出
        out = self.dropout(out[:, -1, :])
        out = self.fc(out)
        
        return out

def check_gpu_availability():
    """检查GPU可用性"""
    print("=" * 50)
    print("GPU 可用性检测")
    print("=" * 50)
    
    # 检查CUDA是否可用
    cuda_available = torch.cuda.is_available()
    print(f"CUDA 可用: {cuda_available}")
    
    if cuda_available:
        # 获取GPU数量
        gpu_count = torch.cuda.device_count()
        print(f"GPU 数量: {gpu_count}")
        
        # 获取当前GPU信息
        current_device = torch.cuda.current_device()
        gpu_name = torch.cuda.get_device_name(current_device)
        print(f"当前GPU: {current_device}")
        print(f"GPU 名称: {gpu_name}")
        
        # 获取GPU内存信息
        memory_allocated = torch.cuda.memory_allocated(current_device) / 1024**3
        memory_reserved = torch.cuda.memory_reserved(current_device) / 1024**3
        print(f"已分配内存: {memory_allocated:.2f} GB")
        print(f"已保留内存: {memory_reserved:.2f} GB")
        
        device = torch.device('cuda')
    else:
        print("将使用CPU进行计算")
        device = torch.device('cpu')
    
    print(f"使用设备: {device}")
    print("=" * 50)
    
    return device

def generate_sample_data(seq_length=50, num_samples=1000, input_size=1):
    """生成示例时间序列数据"""
    print("生成示例数据...")
    
    # 生成正弦波数据
    x = np.linspace(0, 100, num_samples + seq_length)
    y = np.sin(x) + 0.1 * np.random.randn(len(x))
    
    # 创建序列数据
    X, Y = [], []
    for i in range(num_samples):
        X.append(y[i:i+seq_length])
        Y.append(y[i+seq_length])
    
    X = np.array(X).reshape(-1, seq_length, input_size)
    Y = np.array(Y).reshape(-1, 1)
    
    # 转换为PyTorch张量
    X_tensor = torch.FloatTensor(X)
    Y_tensor = torch.FloatTensor(Y)
    
    print(f"数据形状: X={X_tensor.shape}, Y={Y_tensor.shape}")
    
    return X_tensor, Y_tensor

def train_lstm_model(device):
    """训练LSTM模型"""
    print("\n开始训练LSTM模型...")
    
    # 模型参数
    input_size = 1
    hidden_size = 64
    num_layers = 2
    output_size = 1
    seq_length = 50
    num_epochs = 100
    learning_rate = 0.001
    batch_size = 32
    
    # 生成数据
    X, Y = generate_sample_data(seq_length=seq_length, num_samples=1000, input_size=input_size)
    
    # 数据分割
    train_size = int(0.8 * len(X))
    X_train, X_test = X[:train_size], X[train_size:]
    Y_train, Y_test = Y[:train_size], Y[train_size:]
    
    # 移动数据到设备
    X_train = X_train.to(device)
    Y_train = Y_train.to(device)
    X_test = X_test.to(device)
    Y_test = Y_test.to(device)
    
    # 创建模型
    model = SimpleLSTM(input_size, hidden_size, num_layers, output_size)
    model = model.to(device)
    
    # 损失函数和优化器
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)
    
    # 训练记录
    train_losses = []
    test_losses = []
    
    print(f"模型参数数量: {sum(p.numel() for p in model.parameters())}")
    print(f"训练设备: {device}")
    print(f"训练数据: {X_train.shape}, 测试数据: {X_test.shape}")
    
    # 训练循环
    model.train()
    for epoch in range(num_epochs):
        # 批量训练
        total_loss = 0
        num_batches = len(X_train) // batch_size
        
        for i in range(0, len(X_train), batch_size):
            batch_X = X_train[i:i+batch_size]
            batch_Y = Y_train[i:i+batch_size]
            
            # 前向传播
            outputs = model(batch_X)
            loss = criterion(outputs, batch_Y)
            
            # 反向传播
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
        
        avg_train_loss = total_loss / num_batches
        train_losses.append(avg_train_loss)
        
        # 测试
        model.eval()
        with torch.no_grad():
            test_outputs = model(X_test)
            test_loss = criterion(test_outputs, Y_test).item()
            test_losses.append(test_loss)
        model.train()
        
        # 打印进度
        if (epoch + 1) % 20 == 0:
            print(f'Epoch [{epoch+1}/{num_epochs}], Train Loss: {avg_train_loss:.6f}, Test Loss: {test_loss:.6f}')
    
    print("训练完成!")
    
    # 最终评估
    model.eval()
    with torch.no_grad():
        train_pred = model(X_train)
        test_pred = model(X_test)
        
        final_train_loss = criterion(train_pred, Y_train).item()
        final_test_loss = criterion(test_pred, Y_test).item()
        
        print(f"最终训练损失: {final_train_loss:.6f}")
        print(f"最终测试损失: {final_test_loss:.6f}")
    
    # 绘制损失曲线
    plt.figure(figsize=(12, 4))
    
    plt.subplot(1, 2, 1)
    plt.plot(train_losses, label='Train Loss')
    plt.plot(test_losses, label='Test Loss')
    plt.title('Training and Test Loss')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.legend()
    plt.grid(True)
    
    # 绘制预测结果
    plt.subplot(1, 2, 2)
    # 取前100个测试样本进行可视化
    n_samples = min(100, len(Y_test))
    y_true = Y_test[:n_samples].cpu().numpy().flatten()
    y_pred = test_pred[:n_samples].cpu().numpy().flatten()
    
    plt.plot(y_true, label='True', alpha=0.7)
    plt.plot(y_pred, label='Predicted', alpha=0.7)
    plt.title('Prediction vs True Values')
    plt.xlabel('Sample')
    plt.ylabel('Value')
    plt.legend()
    plt.grid(True)
    
    plt.tight_layout()
    
    # 保存图片
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    plot_path = f"/Users/linzhiyuan/Documents/ZT/product/AI/AI_CRAFT/ai_flow_design/backend/lstm_results_{timestamp}.png"
    plt.savefig(plot_path, dpi=300, bbox_inches='tight')
    print(f"结果图片已保存: {plot_path}")
    
    plt.show()
    
    return model, final_train_loss, final_test_loss

def performance_benchmark(device):
    """性能基准测试"""
    print("\n=" * 50)
    print("性能基准测试")
    print("=" * 50)
    
    # 创建测试数据
    batch_size = 64
    seq_length = 100
    input_size = 50
    hidden_size = 128
    
    # 生成随机数据
    x = torch.randn(batch_size, seq_length, input_size).to(device)
    
    # 创建模型
    model = SimpleLSTM(input_size, hidden_size, 2, 1).to(device)
    
    # 预热
    for _ in range(10):
        _ = model(x)
    
    # 计时测试
    import time
    
    torch.cuda.synchronize() if device.type == 'cuda' else None
    start_time = time.time()
    
    num_iterations = 100
    for _ in range(num_iterations):
        output = model(x)
        if device.type == 'cuda':
            torch.cuda.synchronize()
    
    end_time = time.time()
    
    avg_time = (end_time - start_time) / num_iterations * 1000  # 转换为毫秒
    
    print(f"平均推理时间: {avg_time:.2f} ms")
    print(f"批次大小: {batch_size}")
    print(f"序列长度: {seq_length}")
    print(f"输入维度: {input_size}")
    print(f"隐藏层大小: {hidden_size}")
    
    if device.type == 'cuda':
        memory_used = torch.cuda.max_memory_allocated() / 1024**3
        print(f"最大GPU内存使用: {memory_used:.2f} GB")

def main():
    """主函数"""
    print("PyTorch LSTM GPU 测试")
    print(f"PyTorch 版本: {torch.__version__}")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 检查GPU可用性
    device = check_gpu_availability()
    
    try:
        # 训练LSTM模型
        model, train_loss, test_loss = train_lstm_model(device)
        
        # 性能基准测试
        performance_benchmark(device)
        
        print("\n" + "=" * 50)
        print("测试总结")
        print("=" * 50)
        print(f"设备: {device}")
        print(f"最终训练损失: {train_loss:.6f}")
        print(f"最终测试损失: {test_loss:.6f}")
        print("LSTM模型测试成功完成!")
        
    except Exception as e:
        print(f"测试过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()
    
    finally:
        # 清理GPU内存
        if device.type == 'cuda':
            torch.cuda.empty_cache()
            print("GPU内存已清理")

if __name__ == "__main__":
    main()