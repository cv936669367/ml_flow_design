import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# 设置随机种子以确保结果可重现
np.random.seed(42)

def generate_chemical_process_data(n_samples=500):
    """
    生成化工过程优化数据集
    场景：化学反应器的操作优化
    目标：通过控制操作参数来优化产品收率和质量
    """
    
    # 基础操作参数（输入变量X）
    # 这些变量之间存在一定的相关性，适合PLS建模
    
    # 温度相关参数
    reactor_temp = np.random.normal(350, 15, n_samples)  # 反应器温度 (°C)
    preheater_temp = reactor_temp * 0.8 + np.random.normal(0, 5, n_samples)  # 预热器温度
    cooling_temp = np.random.normal(25, 3, n_samples)  # 冷却水温度
    
    # 压力相关参数
    reactor_pressure = np.random.normal(2.5, 0.3, n_samples)  # 反应器压力 (MPa)
    feed_pressure = reactor_pressure * 1.2 + np.random.normal(0, 0.1, n_samples)  # 进料压力
    
    # 流量相关参数
    feed_flow_rate = np.random.normal(100, 10, n_samples)  # 进料流量 (kg/h)
    catalyst_flow = feed_flow_rate * 0.05 + np.random.normal(0, 1, n_samples)  # 催化剂流量
    cooling_flow = np.random.normal(50, 5, n_samples)  # 冷却水流量
    
    # 组分浓度
    reactant_a_conc = np.random.normal(0.8, 0.1, n_samples)  # 反应物A浓度 (mol/L)
    reactant_b_conc = np.random.normal(0.6, 0.08, n_samples)  # 反应物B浓度 (mol/L)
    catalyst_conc = np.random.normal(0.02, 0.005, n_samples)  # 催化剂浓度 (mol/L)
    
    # 时间相关参数
    residence_time = np.random.normal(2.5, 0.3, n_samples)  # 停留时间 (h)
    reaction_time = np.random.normal(1.8, 0.2, n_samples)  # 反应时间 (h)
    
    # 构建复杂的非线性关系来生成目标变量（输出变量Y）
    
    # 产品收率 (%) - 主要目标变量
    yield_base = (
        0.3 * (reactor_temp - 300) / 50 +  # 温度效应
        0.2 * (reactor_pressure - 2.0) / 0.5 +  # 压力效应
        0.15 * (feed_flow_rate - 80) / 20 +  # 流量效应
        0.2 * reactant_a_conc +  # 浓度效应
        0.15 * reactant_b_conc +
        -0.1 * (residence_time - 2.5)**2 +  # 非线性时间效应
        0.1 * catalyst_conc * 50  # 催化剂效应
    )
    
    # 添加交互效应和噪声
    interaction_effect = (
        0.05 * (reactor_temp - 350) * (reactor_pressure - 2.5) / 100 +
        0.03 * reactant_a_conc * reactant_b_conc * 10
    )
    
    product_yield = 75 + yield_base * 20 + interaction_effect + np.random.normal(0, 2, n_samples)
    product_yield = np.clip(product_yield, 60, 95)  # 限制在合理范围内
    
    # 产品纯度 (%) - 第二个目标变量
    purity_base = (
        0.25 * (reactor_temp - 350) / 50 +
        0.2 * (reactor_pressure - 2.5) / 0.5 +
        -0.15 * (feed_flow_rate - 100) / 20 +  # 流量过高会降低纯度
        0.3 * catalyst_conc * 50 +
        -0.1 * (residence_time - 2.5)**2
    )
    
    product_purity = 92 + purity_base * 5 + np.random.normal(0, 1, n_samples)
    product_purity = np.clip(product_purity, 85, 98)
    
    # 能耗 (kWh/kg产品) - 需要最小化的目标
    energy_consumption = (
        0.5 + 
        0.002 * (reactor_temp - 300) +  # 温度越高能耗越大
        0.1 * (reactor_pressure - 2.0) +  # 压力越高能耗越大
        0.001 * feed_flow_rate +
        -0.05 * product_yield / 100 +  # 收率高时单位能耗低
        np.random.normal(0, 0.05, n_samples)
    )
    energy_consumption = np.clip(energy_consumption, 0.3, 1.2)
    
    # 副产物含量 (ppm) - 需要最小化
    byproduct_content = (
        1000 - 
        50 * (reactor_temp - 350) / 50 +  # 温度适中时副产物少
        -100 * catalyst_conc * 50 +  # 催化剂多时副产物少
        200 * (feed_flow_rate - 100) / 20 +  # 流量过高时副产物多
        np.random.normal(0, 50, n_samples)
    )
    byproduct_content = np.clip(byproduct_content, 100, 2000)
    
    # 创建DataFrame
    data = {
        # 输入变量 (X)
        '反应器温度_C': reactor_temp,
        '预热器温度_C': preheater_temp,
        '冷却水温度_C': cooling_temp,
        '反应器压力_MPa': reactor_pressure,
        '进料压力_MPa': feed_pressure,
        '进料流量_kg_h': feed_flow_rate,
        '催化剂流量_kg_h': catalyst_flow,
        '冷却水流量_L_min': cooling_flow,
        '反应物A浓度_mol_L': reactant_a_conc,
        '反应物B浓度_mol_L': reactant_b_conc,
        '催化剂浓度_mol_L': catalyst_conc,
        '停留时间_h': residence_time,
        '反应时间_h': reaction_time,
        
        # 输出变量 (Y) - 优化目标
        '产品收率_percent': product_yield,
        '产品纯度_percent': product_purity,
        '能耗_kWh_kg': energy_consumption,
        '副产物含量_ppm': byproduct_content
    }
    
    df = pd.DataFrame(data)
    
    # 添加一些约束条件标记（用于SLSQP优化）
    df['温度约束满足'] = (df['反应器温度_C'] >= 320) & (df['反应器温度_C'] <= 380)
    df['压力约束满足'] = (df['反应器压力_MPa'] >= 2.0) & (df['反应器压力_MPa'] <= 3.0)
    df['流量约束满足'] = (df['进料流量_kg_h'] >= 80) & (df['进料流量_kg_h'] <= 120)
    df['所有约束满足'] = df['温度约束满足'] & df['压力约束满足'] & df['流量约束满足']
    
    return df

def add_metadata_sheet(writer):
    """添加数据集说明和使用指南"""
    metadata = {
        '数据集信息': [
            '数据集名称：化工过程优化数据集',
            '适用算法：PLS + SLSQP',
            '数据规模：500个样本，13个输入变量，4个输出变量',
            '应用场景：化学反应器操作参数优化',
            '创建时间：' + datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            '',
            '输入变量说明：',
            '- 反应器温度_C：反应器操作温度，影响反应速率和选择性',
            '- 预热器温度_C：原料预热温度，与反应器温度相关',
            '- 冷却水温度_C：冷却系统温度',
            '- 反应器压力_MPa：反应器操作压力',
            '- 进料压力_MPa：原料进料压力',
            '- 进料流量_kg_h：原料进料流量',
            '- 催化剂流量_kg_h：催化剂添加流量',
            '- 冷却水流量_L_min：冷却水流量',
            '- 反应物A浓度_mol_L：主要反应物A的浓度',
            '- 反应物B浓度_mol_L：主要反应物B的浓度',
            '- 催化剂浓度_mol_L：催化剂浓度',
            '- 停留时间_h：物料在反应器中的停留时间',
            '- 反应时间_h：实际反应时间',
            '',
            '输出变量说明：',
            '- 产品收率_percent：目标产品的收率（需要最大化）',
            '- 产品纯度_percent：目标产品的纯度（需要最大化）',
            '- 能耗_kWh_kg：单位产品能耗（需要最小化）',
            '- 副产物含量_ppm：副产物含量（需要最小化）',
            '',
            '约束条件：',
            '- 反应器温度：320-380°C',
            '- 反应器压力：2.0-3.0 MPa',
            '- 进料流量：80-120 kg/h',
            '',
            'PLS建模建议：',
            '- 使用前13列作为X变量（输入）',
            '- 使用第14-17列作为Y变量（输出）',
            '- 建议进行数据标准化',
            '- 可以尝试不同的主成分数量',
            '',
            'SLSQP优化建议：',
            '- 目标函数：最大化收率和纯度，最小化能耗和副产物',
            '- 约束条件：温度、压力、流量的操作范围',
            '- 可以设置多目标优化权重'
        ]
    }
    
    metadata_df = pd.DataFrame(metadata)
    metadata_df.to_excel(writer, sheet_name='数据说明', index=False)

# 生成数据集
print("正在生成化工过程优化数据集...")
df = generate_chemical_process_data(500)

# 保存到Excel文件
output_file = '/Users/linzhiyuan/Documents/ZT/product/AI/AI_CRAFT/ai_flow_design/ml_datasets/chemical_process_optimization_cn.xlsx'

with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
    # 主数据表
    df.to_excel(writer, sheet_name='化工过程数据', index=False)
    
    # 添加元数据说明
    add_metadata_sheet(writer)
    
    # 添加统计摘要
    summary_stats = df.describe()
    summary_stats.to_excel(writer, sheet_name='统计摘要')

print(f"数据集已生成并保存到: {output_file}")
print(f"数据集包含 {len(df)} 个样本，{len(df.columns)} 个变量")
print("\n数据集预览：")
print(df.head())
print("\n基本统计信息：")
print(df.describe())