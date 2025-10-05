#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多目标回归BP神经网络Demo - 使用PyTorch MPS
场景：房价和租金预测

作者：AI Flow Design
日期：2024年
"""

import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import warnings
warnings.filterwarnings('ignore')
import os
from datetime import datetime
import argparse

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

class MultiTargetBPNN(nn.Module):
    """多目标回归BP神经网络"""
    
    def __init__(self, input_size, hidden1_size=64, hidden2_size=32, output_size=2):
        super(MultiTargetBPNN, self).__init__()
        
        # 网络层定义
        self.hidden1 = nn.Linear(input_size, hidden1_size)
        self.hidden2 = nn.Linear(hidden1_size, hidden2_size)
        self.output = nn.Linear(hidden2_size, output_size)
        
        # 激活函数
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.2)
        
        # 权重初始化
        self._initialize_weights()
    
    def _initialize_weights(self):
        """权重初始化"""
        for m in self.modules():
            if isinstance(m, nn.Linear):
                nn.init.xavier_uniform_(m.weight)
                nn.init.constant_(m.bias, 0)
    
    def forward(self, x):
        """前向传播"""
        x = self.relu(self.hidden1(x))
        x = self.dropout(x)
        x = self.relu(self.hidden2(x))
        x = self.dropout(x)
        x = self.output(x)
        return x

def generate_real_estate_data(n_samples=2000):
    """生成真实场景的房地产数据"""
    np.random.seed(42)
    
    # 特征生成
    area = np.random.normal(100, 30, n_samples)  # 房屋面积 (平方米)
    area = np.clip(area, 30, 300)
    
    rooms = np.random.choice([1, 2, 3, 4, 5], n_samples, p=[0.1, 0.3, 0.4, 0.15, 0.05])  # 房间数
    floor = np.random.randint(1, 31, n_samples)  # 楼层
    location_score = np.random.uniform(1, 10, n_samples)  # 地段评分 (1-10)
    age = np.random.randint(0, 50, n_samples)  # 房龄 (年)
    
    # 添加一些噪声和相关性
    noise_price = np.random.normal(0, 0.1, n_samples)
    noise_rent = np.random.normal(0, 0.1, n_samples)
    
    # 房价计算 (万元) - 基于真实的房价逻辑
    price = (area * 0.8 +  # 面积影响
             rooms * 50 +  # 房间数影响
             location_score * 100 +  # 地段影响
             np.maximum(0, 20 - floor) * 5 +  # 楼层影响 (低楼层更贵)
             np.maximum(0, 30 - age) * 10 +  # 房龄影响
             noise_price * 50)
    
    # 月租金计算 (元) - 基于房价的一定比例
    rent = (price * 0.003 * 10000 +  # 基础租金 (房价的0.3%)
            area * 20 +  # 面积影响
            location_score * 200 +  # 地段影响
            rooms * 500 +  # 房间数影响
            noise_rent * 500)
    
    # 确保价格合理
    price = np.clip(price, 50, 2000)  # 50万-2000万
    rent = np.clip(rent, 1000, 20000)  # 1000-20000元/月
    
    # 创建DataFrame
    data = pd.DataFrame({
        '面积': area,
        '房间数': rooms,
        '楼层': floor,
        '地段评分': location_score,
        '房龄': age,
        '房价_万元': price,
        '月租金_元': rent
    })
    
    return data

def prepare_data(data):
    """数据预处理"""
    # 特征和目标分离
    features = ['面积', '房间数', '楼层', '地段评分', '房龄']
    targets = ['房价_万元', '月租金_元']
    
    X = data[features].values
    y = data[targets].values
    
    # 数据标准化
    scaler_X = StandardScaler()
    scaler_y = StandardScaler()
    
    X_scaled = scaler_X.fit_transform(X)
    y_scaled = scaler_y.fit_transform(y)
    
    # 训练测试分割
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y_scaled, test_size=0.2, random_state=42
    )
    
    return X_train, X_test, y_train, y_test, scaler_X, scaler_y

def train_model(model, X_train, y_train, X_test, y_test, device, epochs=200):
    """训练模型"""
    # 转换为PyTorch张量
    X_train_tensor = torch.FloatTensor(X_train).to(device)
    y_train_tensor = torch.FloatTensor(y_train).to(device)
    X_test_tensor = torch.FloatTensor(X_test).to(device)
    y_test_tensor = torch.FloatTensor(y_test).to(device)
    
    # 损失函数和优化器
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001, weight_decay=1e-5)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=20, factor=0.5)
    
    # 训练历史记录
    train_losses = []
    test_losses = []
    
    print("开始训练...")
    print(f"使用设备: {device}")
    print(f"训练样本数: {len(X_train)}, 测试样本数: {len(X_test)}")
    print("-" * 50)
    
    for epoch in range(epochs):
        # 训练模式
        model.train()
        optimizer.zero_grad()
        
        # 前向传播
        train_pred = model(X_train_tensor)
        train_loss = criterion(train_pred, y_train_tensor)
        
        # 反向传播
        train_loss.backward()
        optimizer.step()
        
        # 评估模式
        model.eval()
        with torch.no_grad():
            test_pred = model(X_test_tensor)
            test_loss = criterion(test_pred, y_test_tensor)
        
        # 学习率调度
        scheduler.step(test_loss)
        
        # 记录损失
        train_losses.append(train_loss.item())
        test_losses.append(test_loss.item())
        
        # 打印进度
        if (epoch + 1) % 20 == 0:
            print(f"Epoch [{epoch+1}/{epochs}] - "
                  f"训练损失: {train_loss.item():.6f}, "
                  f"测试损失: {test_loss.item():.6f}, "
                  f"学习率: {optimizer.param_groups[0]['lr']:.6f}")
    
    return train_losses, test_losses

def evaluate_model(model, X_test, y_test, scaler_y, device):
    """评估模型"""
    model.eval()
    X_test_tensor = torch.FloatTensor(X_test).to(device)
    
    with torch.no_grad():
        y_pred_scaled = model(X_test_tensor).cpu().numpy()
    
    # 反标准化
    y_test_original = scaler_y.inverse_transform(y_test)
    y_pred_original = scaler_y.inverse_transform(y_pred_scaled)
    
    # 计算评估指标
    mse_price = mean_squared_error(y_test_original[:, 0], y_pred_original[:, 0])
    mse_rent = mean_squared_error(y_test_original[:, 1], y_pred_original[:, 1])
    
    r2_price = r2_score(y_test_original[:, 0], y_pred_original[:, 0])
    r2_rent = r2_score(y_test_original[:, 1], y_pred_original[:, 1])
    
    print("\n" + "="*50)
    print("模型评估结果")
    print("="*50)
    print(f"房价预测 - MSE: {mse_price:.2f}, R²: {r2_price:.4f}")
    print(f"租金预测 - MSE: {mse_rent:.2f}, R²: {r2_rent:.4f}")
    
    return y_test_original, y_pred_original

def plot_results(train_losses, test_losses, y_test, y_pred):
    """绘制结果"""
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. 训练损失曲线
    axes[0, 0].plot(train_losses, label='训练损失', color='blue', alpha=0.7)
    axes[0, 0].plot(test_losses, label='测试损失', color='red', alpha=0.7)
    axes[0, 0].set_title('训练过程 - 损失曲线')
    axes[0, 0].set_xlabel('Epoch')
    axes[0, 0].set_ylabel('MSE Loss')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    # 2. 房价预测结果
    axes[0, 1].scatter(y_test[:, 0], y_pred[:, 0], alpha=0.6, color='blue')
    axes[0, 1].plot([y_test[:, 0].min(), y_test[:, 0].max()], 
                    [y_test[:, 0].min(), y_test[:, 0].max()], 'r--', lw=2)
    axes[0, 1].set_title('房价预测结果')
    axes[0, 1].set_xlabel('实际房价 (万元)')
    axes[0, 1].set_ylabel('预测房价 (万元)')
    axes[0, 1].grid(True, alpha=0.3)
    
    # 3. 租金预测结果
    axes[1, 0].scatter(y_test[:, 1], y_pred[:, 1], alpha=0.6, color='green')
    axes[1, 0].plot([y_test[:, 1].min(), y_test[:, 1].max()], 
                    [y_test[:, 1].min(), y_test[:, 1].max()], 'r--', lw=2)
    axes[1, 0].set_title('租金预测结果')
    axes[1, 0].set_xlabel('实际租金 (元/月)')
    axes[1, 0].set_ylabel('预测租金 (元/月)')
    axes[1, 0].grid(True, alpha=0.3)
    
    # 4. 预测误差分布
    price_error = y_pred[:, 0] - y_test[:, 0]
    rent_error = y_pred[:, 1] - y_test[:, 1]
    
    axes[1, 1].hist(price_error, bins=30, alpha=0.7, label='房价误差', color='blue')
    axes[1, 1].hist(rent_error/1000, bins=30, alpha=0.7, label='租金误差(千元)', color='green')
    axes[1, 1].set_title('预测误差分布')
    axes[1, 1].set_xlabel('误差值')
    axes[1, 1].set_ylabel('频次')
    axes[1, 1].legend()
    axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('/Users/linzhiyuan/Documents/ZT/product/AI/AI_CRAFT/ai_flow_design/deepLearnTest/multi_target_regression_results.png', 
                dpi=300, bbox_inches='tight')
    plt.show()

def demo_prediction(model, scaler_X, scaler_y, device):
    """演示预测功能"""
    print("\n" + "="*50)
    print("预测演示")
    print("="*50)
    
    # 示例房屋数据
    examples = [
        [120, 3, 15, 8.5, 5],   # 120平米, 3室, 15楼, 地段评分8.5, 房龄5年
        [80, 2, 8, 6.0, 15],    # 80平米, 2室, 8楼, 地段评分6.0, 房龄15年
        [200, 4, 2, 9.5, 2],    # 200平米, 4室, 2楼, 地段评分9.5, 房龄2年
    ]
    
    features = ['面积', '房间数', '楼层', '地段评分', '房龄']
    
    for i, example in enumerate(examples, 1):
        # 数据预处理
        X_example = scaler_X.transform([example])
        X_tensor = torch.FloatTensor(X_example).to(device)
        
        # 预测
        model.eval()
        with torch.no_grad():
            pred_scaled = model(X_tensor).cpu().numpy()
        
        # 反标准化
        pred_original = scaler_y.inverse_transform(pred_scaled)
        
        print(f"\n示例 {i}:")
        for j, feature in enumerate(features):
            print(f"  {feature}: {example[j]}")
        print(f"  预测房价: {pred_original[0, 0]:.1f} 万元")
        print(f"  预测租金: {pred_original[0, 1]:.0f} 元/月")

# === 模型保存与加载 ===

def save_trained_model(model, scaler_X, scaler_y, config, model_path=None):
    """保存训练好的模型与标准化器"""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_dir = "/Users/linzhiyuan/Documents/ZT/product/AI/AI_CRAFT/ai_flow_design/deepLearnTest"
        default_name = f"multi_target_regression_model_{timestamp}.pt"
        if model_path:
            if os.path.isdir(model_path):
                final_path = os.path.join(model_path, default_name)
            else:
                name, ext = os.path.splitext(model_path)
                if ext == "":
                    ext = ".pt"
                final_path = f"{name}{ext}"
                if os.path.exists(final_path):
                    final_path = f"{name}_{timestamp}{ext}"
        else:
            final_path = os.path.join(base_dir, default_name)
        to_save = {
            "config": config,
            "model_state_dict": model.state_dict(),
            "scaler_X": scaler_X,
            "scaler_y": scaler_y,
            "saved_at": timestamp,
            "framework": "pytorch",
            "model_class": "MultiTargetBPNN"
        }
        torch.save(to_save, final_path)
        print(f"\n💾 模型已保存: {final_path}")
        return final_path
    except Exception as e:
        print(f"❌ 保存模型失败: {e}")
        return None


def load_trained_model(load_path, device):
    """加载已保存的模型与标准化器"""
    if not load_path or not os.path.exists(load_path):
        print(f"❌ 模型文件不存在: {load_path}")
        return None, None, None
    try:
        checkpoint = torch.load(load_path, map_location=device)
        config = checkpoint.get("config", {})
        model = MultiTargetBPNN(
            input_size=config.get("input_size"),
            hidden1_size=config.get("hidden1_size", 64),
            hidden2_size=config.get("hidden2_size", 32),
            output_size=config.get("output_size", 2)
        ).to(device)
        state_dict = checkpoint.get("model_state_dict")
        if state_dict is None:
            raise ValueError("模型权重缺失")
        model.load_state_dict(state_dict)
        model.eval()
        scaler_X = checkpoint.get("scaler_X")
        scaler_y = checkpoint.get("scaler_y")
        print(f"📥 模型已加载: {load_path} (保存时间: {checkpoint.get('saved_at')})")
        if scaler_X is None or scaler_y is None:
            print("⚠️ 标准化器未找到，预测前请确保输入/输出处理一致")
        return model, scaler_X, scaler_y
    except Exception as e:
        print(f"❌ 加载模型失败: {e}")
        return None, None, None

def main():
    """主函数"""
    print("="*60)
    print("多目标回归BP神经网络Demo - 房价和租金预测")
    print("使用PyTorch MPS加速")
    print("="*60)
    
    # 解析参数（支持自定义模型保存路径）
    parser = argparse.ArgumentParser(description="多目标回归BP神经网络Demo")
    parser.add_argument("--model-path", type=str, default=None, help="自定义模型保存路径或文件名")
    args = parser.parse_args()

    # 检查MPS可用性
    if torch.backends.mps.is_available():
        device = torch.device("mps")
        print("✅ MPS设备可用，使用GPU加速")
    else:
        device = torch.device("cpu")
        print("⚠️  MPS设备不可用，使用CPU")
    
    # 1. 生成数据
    print("\n📊 生成房地产数据...")
    data = generate_real_estate_data(2000)
    print(f"生成了 {len(data)} 条数据")
    print("\n数据样本:")
    print(data.head())
    print("\n数据统计:")
    print(data.describe())
    
    # 2. 数据预处理
    print("\n🔧 数据预处理...")
    X_train, X_test, y_train, y_test, scaler_X, scaler_y = prepare_data(data)
    
    # 3. 创建模型
    print("\n🧠 创建神经网络模型...")
    input_size = X_train.shape[1]
    model = MultiTargetBPNN(input_size=input_size, 
                           hidden1_size=64, 
                           hidden2_size=32, 
                           output_size=2).to(device)
    
    print(f"模型结构:")
    print(f"  输入层: {input_size} 个神经元")
    print(f"  隐藏层1: 64 个神经元")
    print(f"  隐藏层2: 32 个神经元")
    print(f"  输出层: 2 个神经元 (房价, 租金)")
    print(f"  总参数数量: {sum(p.numel() for p in model.parameters()):,}")

    # 记录模型配置用于保存/加载
    model_config = {
        "input_size": input_size,
        "hidden1_size": 64,
        "hidden2_size": 32,
        "output_size": 2
    }
    
    # 4. 训练模型
    print("\n🚀 开始训练...")
    train_losses, test_losses = train_model(model, X_train, y_train, X_test, y_test, device)
    
    # 5. 评估模型
    print("\n📈 评估模型...")
    y_test_original, y_pred_original = evaluate_model(model, X_test, y_test, scaler_y, device)
    
    # 6. 可视化结果
    print("\n📊 生成可视化结果...")
    plot_results(train_losses, test_losses, y_test_original, y_pred_original)
    
    # 7. 演示预测（使用当前内存中的模型）
    demo_prediction(model, scaler_X, scaler_y, device)

    # 8. 保存模型并加载后进行预测
    print("\n💾 保存模型与标准化器...")
    saved_path = save_trained_model(model, scaler_X, scaler_y, model_config, args.model_path)

    if saved_path:
        print("\n🔁 加载已保存模型并进行预测演示...")
        loaded_model, loaded_scaler_X, loaded_scaler_y = load_trained_model(saved_path, device)
        if loaded_model and loaded_scaler_X and loaded_scaler_y:
            demo_prediction(loaded_model, loaded_scaler_X, loaded_scaler_y, device)
        else:
            print("⚠️ 加载模型失败，跳过加载后预测演示")
    
    print("\n✅ Demo完成！")
    print("📁 结果图表已保存到: multi_target_regression_results.png")

if __name__ == "__main__":
    main()