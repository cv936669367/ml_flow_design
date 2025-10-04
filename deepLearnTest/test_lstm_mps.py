#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PyTorch LSTM MPS (Apple Silicon GPU) 测试文件
专为Mac Apple Silicon芯片优化的GPU加速测试
"""

import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import time
import platform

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

def check_mac_gpu_support():
    """检查Mac GPU支持情况"""
    print("=" * 60)
    print("Mac GPU 支持检测")
    print("=" * 60)
    
    # 系统信息
    print(f"系统: {platform.system()} {platform.release()}")
    print(f"处理器: {platform.processor()}")
    print(f"机器类型: {platform.machine()}")
    
    # PyTorch版本
    print(f"PyTorch 版本: {torch.__version__}")
    
    # 检查MPS支持
    mps_available = torch.backends.mps.is_available()
    print(f"MPS 可用: {mps_available}")
    
    if mps_available:
        print("✅ 检测到Apple Silicon GPU支持!")
        print("✅ 可以使用MPS后端进行GPU加速")
        device = torch.device('mps')
    else:
        print("❌ MPS不可用")
        if platform.machine() == 'arm64':
            print("💡 您使用的是Apple Silicon Mac，但MPS不可用")
            print("   请确保:")
            print("   - macOS 12.3+ (Monterey)")
            print("   - PyTorch 1.12+")
        else:
            print("💡 您使用的是Intel Mac")
            print("   Intel Mac不支持MPS，建议:")
            print("   - 使用外接eGPU (需要NVIDIA GPU)")
            print("   - 考虑云端GPU服务")
        device = torch.device('cpu')
    
    # 检查CUDA支持（外接GPU情况）
    cuda_available = torch.cuda.is_available()
    if cuda_available:
        print("✅ 检测到CUDA支持（可能是外接GPU）")
        gpu_count = torch.cuda.device_count()
        for i in range(gpu_count):
            gpu_name = torch.cuda.get_device_name(i)
            print(f"   GPU {i}: {gpu_name}")
        if not mps_available:  # 如果MPS不可用，优先使用CUDA
            device = torch.device('cuda')
    
    print(f"使用设备: {device}")
    print("=" * 60)
    
    return device

def performance_comparison():
    """性能对比测试"""
    print("\n性能对比测试")
    print("=" * 60)
    
    # 测试参数
    batch_size = 64
    seq_length = 100
    input_size = 50
    hidden_size = 128
    num_iterations = 50
    
    # 创建测试数据
    x_cpu = torch.randn(batch_size, seq_length, input_size)
    
    # CPU测试
    print("🔄 CPU性能测试...")
    model_cpu = SimpleLSTM(input_size, hidden_size, 2, 1)
    
    # 预热
    for _ in range(5):
        _ = model_cpu(x_cpu)
    
    # CPU计时
    start_time = time.time()
    for _ in range(num_iterations):
        output = model_cpu(x_cpu)
    cpu_time = time.time() - start_time
    
    print(f"✅ CPU 平均时间: {cpu_time/num_iterations*1000:.2f} ms")
    
    # GPU测试（如果可用）
    device = check_mac_gpu_support()
    
    if device.type in ['mps', 'cuda']:
        print(f"🔄 {device.type.upper()} 性能测试...")
        
        try:
            x_gpu = x_cpu.to(device)
            model_gpu = SimpleLSTM(input_size, hidden_size, 2, 1).to(device)
            
            # 预热
            for _ in range(5):
                _ = model_gpu(x_gpu)
            
            # 同步（对于CUDA）
            if device.type == 'cuda':
                torch.cuda.synchronize()
            
            # GPU计时
            start_time = time.time()
            for _ in range(num_iterations):
                output = model_gpu(x_gpu)
                
            # 同步（对于CUDA）
            if device.type == 'cuda':
                torch.cuda.synchronize()
                
            gpu_time = time.time() - start_time
            
            print(f"✅ {device.type.upper()} 平均时间: {gpu_time/num_iterations*1000:.2f} ms")
            print(f"🚀 加速比: {cpu_time/gpu_time:.1f}x")
            
            # 内存使用情况
            if device.type == 'cuda':
                memory_used = torch.cuda.memory_allocated() / 1024**2
                print(f"📊 GPU内存使用: {memory_used:.1f} MB")
            
        except Exception as e:
            print(f"❌ GPU测试失败: {e}")
    
    return device

def train_lstm_with_acceleration(device):
    """使用GPU加速训练LSTM"""
    print(f"\n使用 {device} 训练LSTM模型")
    print("=" * 60)
    
    # 模型参数
    input_size = 1
    hidden_size = 64
    num_layers = 2
    output_size = 1
    seq_length = 50
    num_epochs = 50
    learning_rate = 0.001
    batch_size = 32
    
    # 生成数据
    print("生成训练数据...")
    num_samples = 2000
    x = np.linspace(0, 100, num_samples + seq_length)
    y = np.sin(x) + 0.1 * np.random.randn(len(x))
    
    # 创建序列数据
    X, Y = [], []
    for i in range(num_samples):
        X.append(y[i:i+seq_length])
        Y.append(y[i+seq_length])
    
    X = np.array(X).reshape(-1, seq_length, input_size)
    Y = np.array(Y).reshape(-1, 1)
    
    # 转换为PyTorch张量并移动到设备
    X_tensor = torch.FloatTensor(X).to(device)
    Y_tensor = torch.FloatTensor(Y).to(device)
    
    # 数据分割
    train_size = int(0.8 * len(X_tensor))
    X_train, X_test = X_tensor[:train_size], X_tensor[train_size:]
    Y_train, Y_test = Y_tensor[:train_size], Y_tensor[train_size:]
    
    print(f"训练数据: {X_train.shape}, 测试数据: {X_test.shape}")
    print(f"使用设备: {device}")
    
    # 创建模型
    model = SimpleLSTM(input_size, hidden_size, num_layers, output_size).to(device)
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)
    
    print(f"模型参数数量: {sum(p.numel() for p in model.parameters())}")
    
    # 训练记录
    train_losses = []
    test_losses = []
    epoch_times = []
    
    print("开始训练...")
    total_start_time = time.time()
    
    for epoch in range(num_epochs):
        epoch_start_time = time.time()
        
        model.train()
        total_loss = 0
        num_batches = len(X_train) // batch_size
        
        for i in range(0, len(X_train), batch_size):
            batch_X = X_train[i:i+batch_size]
            batch_Y = Y_train[i:i+batch_size]
            
            outputs = model(batch_X)
            loss = criterion(outputs, batch_Y)
            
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
        
        epoch_time = time.time() - epoch_start_time
        epoch_times.append(epoch_time)
        
        if (epoch + 1) % 10 == 0:
            print(f'Epoch [{epoch+1}/{num_epochs}], '
                  f'Train Loss: {avg_train_loss:.6f}, '
                  f'Test Loss: {test_loss:.6f}, '
                  f'Time: {epoch_time:.2f}s')
    
    total_time = time.time() - total_start_time
    avg_epoch_time = np.mean(epoch_times)
    
    print(f"\n训练完成!")
    print(f"总训练时间: {total_time:.2f}s")
    print(f"平均每轮时间: {avg_epoch_time:.2f}s")
    print(f"最终训练损失: {train_losses[-1]:.6f}")
    print(f"最终测试损失: {test_losses[-1]:.6f}")
    
    # 绘制结果
    plt.figure(figsize=(15, 5))
    
    # 损失曲线
    plt.subplot(1, 3, 1)
    plt.plot(train_losses, label='Train Loss')
    plt.plot(test_losses, label='Test Loss')
    plt.title(f'Training Loss ({device})')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.legend()
    plt.grid(True)
    
    # 训练时间
    plt.subplot(1, 3, 2)
    plt.plot(epoch_times)
    plt.title(f'Training Time per Epoch ({device})')
    plt.xlabel('Epoch')
    plt.ylabel('Time (s)')
    plt.grid(True)
    
    # 预测结果
    plt.subplot(1, 3, 3)
    model.eval()
    with torch.no_grad():
        test_pred = model(X_test[:100])
        y_true = Y_test[:100].cpu().numpy().flatten()
        y_pred = test_pred.cpu().numpy().flatten()
    
    plt.plot(y_true, label='True', alpha=0.7)
    plt.plot(y_pred, label='Predicted', alpha=0.7)
    plt.title(f'Prediction Results ({device})')
    plt.xlabel('Sample')
    plt.ylabel('Value')
    plt.legend()
    plt.grid(True)
    
    plt.tight_layout()
    
    # 保存图片
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    device_name = str(device).replace(':', '_')
    plot_path = f"/Users/linzhiyuan/Documents/ZT/product/AI/AI_CRAFT/ai_flow_design/backend/lstm_mps_results_{device_name}_{timestamp}.png"
    plt.savefig(plot_path, dpi=300, bbox_inches='tight')
    print(f"结果图片已保存: {plot_path}")
    
    plt.show()
    
    return model, train_losses[-1], test_losses[-1]

def main():
    """主函数"""
    print("🍎 Mac PyTorch GPU加速测试")
    print(f"PyTorch 版本: {torch.__version__}")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # 性能对比
        device = performance_comparison()
        
        # 训练模型
        model, train_loss, test_loss = train_lstm_with_acceleration(device)
        
        print("\n" + "=" * 60)
        print("测试总结")
        print("=" * 60)
        print(f"使用设备: {device}")
        print(f"最终训练损失: {train_loss:.6f}")
        print(f"最终测试损失: {test_loss:.6f}")
        
        if device.type == 'mps':
            print("🎉 成功使用Apple Silicon GPU加速!")
        elif device.type == 'cuda':
            print("🎉 成功使用CUDA GPU加速!")
        else:
            print("💻 使用CPU完成训练")
            
        print("\n💡 Mac GPU加速建议:")
        if device.type == 'cpu':
            if platform.machine() == 'arm64':
                print("   - 确保macOS版本 >= 12.3")
                print("   - 升级PyTorch到最新版本: pip install --upgrade torch")
                print("   - 重启Python环境")
            else:
                print("   - 考虑使用外接eGPU (NVIDIA GPU)")
                print("   - 使用云端GPU服务 (Google Colab, AWS, etc.)")
        else:
            print("   - GPU加速已启用，享受更快的训练速度!")
            print("   - 可以尝试更大的模型和数据集")
        
    except Exception as e:
        print(f"测试过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()