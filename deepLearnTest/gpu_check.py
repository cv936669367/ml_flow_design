#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的GPU检测脚本
快速检查PyTorch和GPU的可用性
"""

import torch
import sys

def check_pytorch_installation():
    """检查PyTorch安装"""
    print("=" * 60)
    print("PyTorch 安装检查")
    print("=" * 60)
    
    try:
        print(f"✅ PyTorch 版本: {torch.__version__}")
        print(f"✅ Python 版本: {sys.version}")
        
        # 检查编译信息
        print(f"✅ PyTorch 编译版本: {torch.version.cuda if torch.cuda.is_available() else 'CPU only'}")
        
        return True
    except Exception as e:
        print(f"❌ PyTorch 安装检查失败: {e}")
        return False

def check_cuda_availability():
    """检查CUDA可用性"""
    print("\n" + "=" * 60)
    print("CUDA 可用性检查")
    print("=" * 60)
    
    cuda_available = torch.cuda.is_available()
    
    if cuda_available:
        print("✅ CUDA 可用")
        
        # GPU数量
        gpu_count = torch.cuda.device_count()
        print(f"✅ GPU 数量: {gpu_count}")
        
        # 当前GPU
        current_device = torch.cuda.current_device()
        print(f"✅ 当前GPU设备: {current_device}")
        
        # GPU信息
        for i in range(gpu_count):
            gpu_name = torch.cuda.get_device_name(i)
            gpu_memory = torch.cuda.get_device_properties(i).total_memory / 1024**3
            print(f"✅ GPU {i}: {gpu_name} ({gpu_memory:.1f} GB)")
        
        # CUDA版本
        print(f"✅ CUDA 版本: {torch.version.cuda}")
        print(f"✅ cuDNN 版本: {torch.backends.cudnn.version()}")
        
        return True
    else:
        print("❌ CUDA 不可用")
        print("💡 可能的原因:")
        print("   - 没有安装NVIDIA GPU驱动")
        print("   - 没有安装CUDA工具包")
        print("   - PyTorch安装的是CPU版本")
        print("   - GPU不支持CUDA")
        
        return False

def test_tensor_operations():
    """测试张量操作"""
    print("\n" + "=" * 60)
    print("张量操作测试")
    print("=" * 60)
    
    try:
        # CPU测试
        print("🔄 CPU 张量操作测试...")
        cpu_tensor = torch.randn(1000, 1000)
        cpu_result = torch.mm(cpu_tensor, cpu_tensor.t())
        print("✅ CPU 张量操作成功")
        
        # GPU测试（如果可用）
        if torch.cuda.is_available():
            print("🔄 GPU 张量操作测试...")
            gpu_tensor = torch.randn(1000, 1000).cuda()
            gpu_result = torch.mm(gpu_tensor, gpu_tensor.t())
            print("✅ GPU 张量操作成功")
            
            # 性能对比
            import time
            
            # CPU性能测试
            start_time = time.time()
            for _ in range(10):
                cpu_result = torch.mm(cpu_tensor, cpu_tensor.t())
            cpu_time = time.time() - start_time
            
            # GPU性能测试
            torch.cuda.synchronize()
            start_time = time.time()
            for _ in range(10):
                gpu_result = torch.mm(gpu_tensor, gpu_tensor.t())
            torch.cuda.synchronize()
            gpu_time = time.time() - start_time
            
            print(f"📊 性能对比:")
            print(f"   CPU 时间: {cpu_time:.3f}s")
            print(f"   GPU 时间: {gpu_time:.3f}s")
            print(f"   加速比: {cpu_time/gpu_time:.1f}x")
        
        return True
        
    except Exception as e:
        print(f"❌ 张量操作测试失败: {e}")
        return False

def test_simple_model():
    """测试简单模型"""
    print("\n" + "=" * 60)
    print("简单模型测试")
    print("=" * 60)
    
    try:
        device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        print(f"🔄 使用设备: {device}")
        
        # 创建简单的线性模型
        model = torch.nn.Sequential(
            torch.nn.Linear(10, 50),
            torch.nn.ReLU(),
            torch.nn.Linear(50, 1)
        ).to(device)
        
        # 创建测试数据
        x = torch.randn(100, 10).to(device)
        y = torch.randn(100, 1).to(device)
        
        # 前向传播
        output = model(x)
        loss = torch.nn.functional.mse_loss(output, y)
        
        # 反向传播
        loss.backward()
        
        print("✅ 模型创建和训练测试成功")
        print(f"✅ 损失值: {loss.item():.6f}")
        
        return True
        
    except Exception as e:
        print(f"❌ 模型测试失败: {e}")
        return False

def main():
    """主函数"""
    print("🚀 PyTorch GPU 检测工具")
    print("=" * 60)
    
    # 运行所有检查
    checks = [
        ("PyTorch安装", check_pytorch_installation),
        ("CUDA可用性", check_cuda_availability),
        ("张量操作", test_tensor_operations),
        ("简单模型", test_simple_model)
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ {name} 检查出错: {e}")
            results.append((name, False))
    
    # 总结
    print("\n" + "=" * 60)
    print("检查总结")
    print("=" * 60)
    
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{name}: {status}")
    
    # 建议
    print("\n💡 建议:")
    if torch.cuda.is_available():
        print("   - GPU可用，可以进行深度学习训练")
        print("   - 建议使用GPU版本的PyTorch以获得更好性能")
    else:
        print("   - 当前只能使用CPU，训练速度可能较慢")
        print("   - 如需GPU支持，请:")
        print("     1. 安装NVIDIA GPU驱动")
        print("     2. 安装CUDA工具包")
        print("     3. 安装GPU版本的PyTorch")
        print("     4. 访问 https://pytorch.org/get-started/locally/ 获取安装指南")

if __name__ == "__main__":
    main()