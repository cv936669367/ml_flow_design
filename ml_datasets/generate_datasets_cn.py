#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成包含中文列名的机器学习数据集
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import openpyxl
from openpyxl.utils.dataframe import dataframe_to_rows

# 设置随机种子
np.random.seed(42)
random.seed(42)

def save_with_bilingual_headers(df, filename, chinese_headers, english_headers):
    """保存带有双语表头的Excel文件"""
    # 创建工作簿
    wb = openpyxl.Workbook()
    ws = wb.active
    
    # 写入中文表头（第1行）
    for col, header in enumerate(chinese_headers, 1):
        ws.cell(row=1, column=col, value=header)
    
    # 写入英文表头（第2行）
    for col, header in enumerate(english_headers, 1):
        ws.cell(row=2, column=col, value=header)
    
    # 写入数据（从第3行开始）
    for row_idx, row in enumerate(dataframe_to_rows(df, index=False, header=False), 3):
        for col_idx, value in enumerate(row, 1):
            ws.cell(row=row_idx, column=col_idx, value=value)
    
    # 保存文件
    wb.save(filename)
    print(f"已保存双语表头文件: {filename}")

def generate_regression_data_chinese(n_samples=1000):
    """生成多目标回归数据 - 房价预测（中文列名）"""
    
    # 生成时间序列
    start_date = datetime(2020, 1, 1)
    dates = [start_date + timedelta(days=i) for i in range(n_samples)]
    
    # 生成基础特征
    area_sqm = np.random.normal(120, 40, n_samples)  # 面积
    area_sqm = np.clip(area_sqm, 50, 300)
    
    bedrooms = np.random.choice([1, 2, 3, 4, 5], n_samples, p=[0.1, 0.3, 0.4, 0.15, 0.05])
    bathrooms = np.random.choice([1, 2, 3, 4], n_samples, p=[0.2, 0.5, 0.25, 0.05])
    floor = np.random.randint(1, 31, n_samples)
    age_years = np.random.randint(0, 31, n_samples)
    
    # 地理位置相关
    distance_to_center = np.random.exponential(5, n_samples)
    distance_to_center = np.clip(distance_to_center, 0.5, 20)
    
    nearby_schools = np.random.poisson(2, n_samples)
    nearby_hospitals = np.random.poisson(1.5, n_samples)
    subway_distance = np.random.exponential(500, n_samples)
    subway_distance = np.clip(subway_distance, 50, 3000)
    
    # 设施特征
    parking_spaces = np.random.choice([0, 1, 2, 3], n_samples, p=[0.3, 0.4, 0.25, 0.05])
    has_elevator = np.random.choice([0, 1], n_samples, p=[0.3, 0.7])
    has_balcony = np.random.choice([0, 1], n_samples, p=[0.2, 0.8])
    decoration_level = np.random.choice([1, 2, 3], n_samples, p=[0.3, 0.5, 0.2])
    
    # 计算房价（万元）
    house_price = (
        area_sqm * 0.8 +
        bedrooms * 50 +
        bathrooms * 30 +
        (31 - age_years) * 2 +
        (21 - distance_to_center) * 10 +
        nearby_schools * 20 +
        nearby_hospitals * 15 +
        (3001 - subway_distance) * 0.05 +
        parking_spaces * 25 +
        has_elevator * 30 +
        has_balcony * 20 +
        decoration_level * 40 +
        np.random.normal(0, 50, n_samples)  # 噪声
    )
    house_price = np.clip(house_price, 100, 2000)
    
    # 计算月租金
    monthly_rent = (
        house_price * 80 +
        area_sqm * 50 +
        (31 - age_years) * 100 +
        has_elevator * 500 +
        decoration_level * 1000 +
        np.random.normal(0, 1000, n_samples)  # 噪声
    )
    monthly_rent = np.clip(monthly_rent, 1000, 50000)
    
    # 创建DataFrame（中文列名）
    df = pd.DataFrame({
        '时间': dates,
        '面积_平方米': area_sqm,
        '卧室数': bedrooms,
        '卫生间数': bathrooms,
        '楼层': floor,
        '房龄_年': age_years,
        '距市中心距离_公里': distance_to_center,
        '附近学校数': nearby_schools,
        '附近医院数': nearby_hospitals,
        '地铁距离_米': subway_distance,
        '停车位数': parking_spaces,
        '有电梯': has_elevator,
        '有阳台': has_balcony,
        '装修等级': decoration_level,
        '房价_万元': house_price,
        '月租金_元': monthly_rent
    })
    
    return df

def generate_binary_data_chinese(n_samples=1200):
    """生成二分类数据 - 客户流失预测（中文列名）"""
    
    # 生成时间序列
    start_date = datetime(2022, 1, 1)
    dates = [start_date + timedelta(days=i) for i in range(n_samples)]
    
    # 客户基本信息
    customer_age = np.random.normal(45, 15, n_samples)
    customer_age = np.clip(customer_age, 18, 80).astype(int)
    
    account_length = np.random.exponential(24, n_samples)
    account_length = np.clip(account_length, 1, 120).astype(int)
    
    # 费用信息
    monthly_charges = np.random.normal(70, 25, n_samples)
    monthly_charges = np.clip(monthly_charges, 20, 150)
    
    total_charges = monthly_charges * account_length + np.random.normal(0, 500, n_samples)
    total_charges = np.clip(total_charges, 100, 15000)
    
    # 服务类型
    contract_type = np.random.choice([1, 2, 3], n_samples, p=[0.5, 0.3, 0.2])  # 1-月付, 2-年付, 3-两年
    payment_method = np.random.choice([1, 2, 3, 4], n_samples, p=[0.25, 0.25, 0.25, 0.25])
    internet_service = np.random.choice([0, 1, 2], n_samples, p=[0.1, 0.4, 0.5])  # 0-无, 1-DSL, 2-光纤
    
    # 增值服务
    online_security = np.random.choice([0, 1], n_samples, p=[0.6, 0.4])
    online_backup = np.random.choice([0, 1], n_samples, p=[0.7, 0.3])
    device_protection = np.random.choice([0, 1], n_samples, p=[0.65, 0.35])
    tech_support = np.random.choice([0, 1], n_samples, p=[0.7, 0.3])
    streaming_tv = np.random.choice([0, 1], n_samples, p=[0.6, 0.4])
    streaming_movies = np.random.choice([0, 1], n_samples, p=[0.6, 0.4])
    
    # 账单和个人信息
    paperless_billing = np.random.choice([0, 1], n_samples, p=[0.4, 0.6])
    senior_citizen = np.random.choice([0, 1], n_samples, p=[0.8, 0.2])
    partner = np.random.choice([0, 1], n_samples, p=[0.5, 0.5])
    dependents = np.random.choice([0, 1], n_samples, p=[0.7, 0.3])
    phone_service = np.random.choice([0, 1], n_samples, p=[0.1, 0.9])
    multiple_lines = np.random.choice([0, 1], n_samples, p=[0.6, 0.4])
    
    # 计算流失概率
    churn_prob = (
        0.1 +  # 基础概率
        (customer_age < 30) * 0.2 +  # 年轻客户更容易流失
        (account_length < 12) * 0.3 +  # 新客户更容易流失
        (monthly_charges > 80) * 0.2 +  # 高费用客户更容易流失
        (contract_type == 1) * 0.25 +  # 月付客户更容易流失
        (internet_service == 2) * 0.1 +  # 光纤客户稍微容易流失
        (1 - online_security) * 0.1 +  # 没有安全服务的客户
        (1 - tech_support) * 0.1 +  # 没有技术支持的客户
        senior_citizen * 0.05 +  # 老年客户稍微容易流失
        (1 - partner) * 0.1 +  # 单身客户更容易流失
        np.random.normal(0, 0.1, n_samples)  # 随机噪声
    )
    churn_prob = np.clip(churn_prob, 0, 1)
    churn = np.random.binomial(1, churn_prob, n_samples)
    
    # 创建DataFrame（中文列名）
    df = pd.DataFrame({
        '时间': dates,
        '客户年龄': customer_age,
        '账户时长_月': account_length,
        '月费用': monthly_charges,
        '总费用': total_charges,
        '合同类型': contract_type,
        '支付方式': payment_method,
        '网络服务': internet_service,
        '在线安全': online_security,
        '在线备份': online_backup,
        '设备保护': device_protection,
        '技术支持': tech_support,
        '流媒体电视': streaming_tv,
        '流媒体电影': streaming_movies,
        '电子账单': paperless_billing,
        '老年客户': senior_citizen,
        '有伴侣': partner,
        '有家属': dependents,
        '电话服务': phone_service,
        '多线路': multiple_lines,
        '是否流失': churn
    })
    
    return df

def generate_multiclass_data_chinese(n_samples=1500):
    """生成多分类数据 - 产品类别预测（中文列名）"""
    
    # 生成时间序列
    start_date = datetime(2021, 1, 1)
    dates = [start_date + timedelta(days=i) for i in range(n_samples)]
    
    # 先生成产品类别
    categories = np.random.choice([0, 1, 2, 3, 4], n_samples, p=[0.15, 0.35, 0.12, 0.08, 0.3])
    # 0: 电子产品, 1: 服装, 2: 家居用品, 3: 图书, 4: 运动用品
    
    # 根据类别生成特征
    price = np.zeros(n_samples)
    weight = np.zeros(n_samples)
    length = np.zeros(n_samples)
    width = np.zeros(n_samples)
    height = np.zeros(n_samples)
    
    for i, cat in enumerate(categories):
        if cat == 0:  # 电子产品
            price[i] = np.random.lognormal(4, 1)  # 较高价格
            weight[i] = np.random.uniform(0.1, 5)
            length[i] = np.random.uniform(5, 50)
            width[i] = np.random.uniform(5, 40)
            height[i] = np.random.uniform(1, 20)
        elif cat == 1:  # 服装
            price[i] = np.random.lognormal(3, 0.8)
            weight[i] = np.random.uniform(0.1, 2)
            length[i] = np.random.uniform(20, 100)
            width[i] = np.random.uniform(15, 80)
            height[i] = np.random.uniform(0.5, 5)
        elif cat == 2:  # 家居用品
            price[i] = np.random.lognormal(3.5, 1.2)
            weight[i] = np.random.uniform(0.5, 20)
            length[i] = np.random.uniform(10, 200)
            width[i] = np.random.uniform(10, 150)
            height[i] = np.random.uniform(5, 100)
        elif cat == 3:  # 图书
            price[i] = np.random.lognormal(2.5, 0.5)
            weight[i] = np.random.uniform(0.1, 2)
            length[i] = np.random.uniform(15, 30)
            width[i] = np.random.uniform(10, 25)
            height[i] = np.random.uniform(0.5, 5)
        else:  # 运动用品
            price[i] = np.random.lognormal(3.8, 1)
            weight[i] = np.random.uniform(0.2, 15)
            length[i] = np.random.uniform(10, 150)
            width[i] = np.random.uniform(5, 100)
            height[i] = np.random.uniform(2, 50)
    
    # 其他特征
    brand_popularity = np.random.randint(1, 11, n_samples)
    customer_rating = np.random.uniform(1, 5, n_samples)
    review_count = np.random.exponential(100, n_samples).astype(int)
    discount_percentage = np.random.uniform(0, 0.5, n_samples)
    
    is_bestseller = np.random.choice([0, 1], n_samples, p=[0.8, 0.2])
    has_warranty = np.random.choice([0, 1], n_samples, p=[0.4, 0.6])
    
    shipping_cost = np.random.uniform(0, 50, n_samples)
    seller_rating = np.random.uniform(1, 5, n_samples)
    days_since_launch = np.random.randint(1, 1000, n_samples)
    seasonal_demand = np.random.uniform(0.5, 2, n_samples)
    competitor_count = np.random.randint(1, 21, n_samples)
    marketing_spend = np.random.exponential(500, n_samples)
    marketing_spend = np.clip(marketing_spend, 100, 5000)
    return_rate = np.random.uniform(0, 0.5, n_samples)
    
    # 创建DataFrame（中文列名）
    df = pd.DataFrame({
        '时间': dates,
        '价格': price,
        '重量_公斤': weight,
        '长度_厘米': length,
        '宽度_厘米': width,
        '高度_厘米': height,
        '品牌知名度': brand_popularity,
        '客户评分': customer_rating,
        '评论数量': review_count,
        '折扣百分比': discount_percentage,
        '是否畅销': is_bestseller,
        '有保修': has_warranty,
        '运费': shipping_cost,
        '卖家评分': seller_rating,
        '上市天数': days_since_launch,
        '季节需求': seasonal_demand,
        '竞争对手数': competitor_count,
        '营销支出': marketing_spend,
        '退货率': return_rate,
        '产品类别': categories
    })
    
    return df

def main():
    print("开始生成双语表头的机器学习数据集...")
    
    # 生成回归数据
    print("生成多目标回归数据（房价预测）...")
    regression_df = generate_regression_data_chinese()
    
    # 定义回归数据的双语表头
    regression_chinese = ['时间', '面积_平方米', '卧室数', '卫生间数', '楼层', '房龄_年', 
                         '距市中心距离_公里', '附近学校数', '附近医院数', '地铁距离_米', 
                         '停车位数', '有电梯', '有阳台', '装修等级', '房价_万元', '月租金_元']
    regression_english = ['time', 'area_sqm', 'bedrooms', 'bathrooms', 'floor', 'age_years',
                         'distance_to_center_km', 'nearby_schools', 'nearby_hospitals', 'subway_distance_m',
                         'parking_spaces', 'has_elevator', 'has_balcony', 'decoration_level', 'house_price_10k', 'monthly_rent']
    
    save_with_bilingual_headers(regression_df, 'regression_house_price_cn.xlsx', 
                               regression_chinese, regression_english)
    print(f"回归数据已保存，形状: {regression_df.shape}")
    print(f"目标变量: 房价_万元, 月租金_元")
    
    # 生成二分类数据
    print("\n生成二分类数据（客户流失预测）...")
    binary_df = generate_binary_data_chinese()
    
    # 定义二分类数据的双语表头
    binary_chinese = ['时间', '客户年龄', '账户时长_月', '月费用', '总费用', '合同类型', '支付方式', 
                     '网络服务', '在线安全', '在线备份', '设备保护', '技术支持', '流媒体电视', 
                     '流媒体电影', '电子账单', '老年客户', '有伴侣', '有家属', '电话服务', '多线路', '是否流失']
    binary_english = ['time', 'customer_age', 'account_length_months', 'monthly_charges', 'total_charges', 
                     'contract_type', 'payment_method', 'internet_service', 'online_security', 'online_backup',
                     'device_protection', 'tech_support', 'streaming_tv', 'streaming_movies', 'paperless_billing',
                     'senior_citizen', 'partner', 'dependents', 'phone_service', 'multiple_lines', 'churn']
    
    save_with_bilingual_headers(binary_df, 'binary_customer_churn_cn.xlsx',
                               binary_chinese, binary_english)
    print(f"二分类数据已保存，形状: {binary_df.shape}")
    print(f"目标变量: 是否流失")
    print(f"流失率: {binary_df['是否流失'].mean():.2%}")
    
    # 生成多分类数据
    print("\n生成多分类数据（产品类别预测）...")
    multiclass_df = generate_multiclass_data_chinese()
    
    # 定义多分类数据的双语表头
    multiclass_chinese = ['时间', '价格', '重量_公斤', '长度_厘米', '宽度_厘米', '高度_厘米', 
                         '品牌知名度', '客户评分', '评论数量', '折扣百分比', '是否畅销', '有保修',
                         '运费', '卖家评分', '上市天数', '季节需求', '竞争对手数', '营销支出', '退货率', '产品类别']
    multiclass_english = ['time', 'price', 'weight_kg', 'length_cm', 'width_cm', 'height_cm',
                          'brand_popularity', 'customer_rating', 'review_count', 'discount_percentage', 'is_bestseller', 'has_warranty',
                          'shipping_cost', 'seller_rating', 'days_since_launch', 'seasonal_demand', 'competitor_count', 'marketing_spend', 'return_rate', 'product_category']
    
    save_with_bilingual_headers(multiclass_df, 'multiclass_product_category_cn.xlsx',
                               multiclass_chinese, multiclass_english)
    print(f"多分类数据已保存，形状: {multiclass_df.shape}")
    print(f"目标变量: 产品类别")
    print("类别分布:")
    category_names = {0: '电子产品', 1: '服装', 2: '家居用品', 3: '图书', 4: '运动用品'}
    for cat, count in multiclass_df['产品类别'].value_counts().sort_index().items():
        print(f"  {category_names[cat]}: {count} ({count/len(multiclass_df):.1%})")
    
    print("\n所有双语表头数据集生成完成！")

if __name__ == "__main__":
    main()