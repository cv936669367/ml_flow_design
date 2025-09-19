#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试脚本：读取Excel文件并输出数据类型
"""

import pandas as pd
import numpy as np
import os

def test_excel_dtypes():
    """
    读取Excel文件并输出数据类型信息
    """
    excel_file_path = "/Users/linzhiyuan/Downloads/训练数据.xlsx"
    
    print("=" * 60)
    print("Excel文件数据类型测试")
    print("=" * 60)
    
    # 检查文件是否存在
    if not os.path.exists(excel_file_path):
        print(f"错误: 文件不存在 - {excel_file_path}")
        return
    
    try:
        # 读取Excel文件 - 第1行作为列名，跳过第2行中文描述
        print(f"正在读取文件: {excel_file_path}")
        df_raw = pd.read_excel(excel_file_path, header=0)  # 第1行作为列名
        
        print(f"\n原始文件读取成功!")
        print(f"原始数据形状: {df_raw.shape}")
        
        # 跳过第1行（中文描述），只保留实际数据
        df = df_raw.iloc[1:].reset_index(drop=True)  # 跳过第1行数据（中文描述）
        
        print(f"跳过中文描述行后的数据形状: {df.shape}")
        print(f"实际数据行数: {df.shape[0]}, 列数: {df.shape[1]}")
        
        # 输出列名（英文）
        print(f"\n英文列名:")
        for i, col in enumerate(df.columns, 1):
            print(f"  {i:2d}. {col}")
        
        # 显示中文描述（第1行数据）
        print(f"\n中文列名描述:")
        chinese_names = df_raw.iloc[0]
        for i, (col, chinese_name) in enumerate(zip(df.columns, chinese_names), 1):
            print(f"  {i:2d}. {col} -> {chinese_name}")
        
        # 尝试自动转换数据类型
        print(f"\n正在尝试自动转换数据类型...")
        df_converted = df.copy()
        
        # 对每列尝试转换为数值类型
        for col in df.columns:
            if col.lower() not in ['time', 'timestamp', 'date']:  # 跳过时间列
                try:
                    # 尝试转换为数值类型
                    df_converted[col] = pd.to_numeric(df[col], errors='coerce')
                except:
                    pass
        
        # 输出原始数据类型
        print(f"\n原始数据类型 (跳过中文描述行后):")
        print("-" * 60)
        for col, dtype in df.dtypes.items():
            print(f"{col:<40} {dtype}")
        
        # 输出转换后的数据类型
        print(f"\n转换后的数据类型:")
        print("-" * 60)
        for col, dtype in df_converted.dtypes.items():
            print(f"{col:<40} {dtype}")
        
        # 统计转换后的数据类型
        print(f"\n转换后数据类型统计:")
        print("-" * 30)
        dtype_counts = df_converted.dtypes.value_counts()
        for dtype, count in dtype_counts.items():
            print(f"{str(dtype):<15} {count:>3d} 列")
        
        # 检查转换后的数值类型列
        numeric_columns = df_converted.select_dtypes(include=[np.number]).columns.tolist()
        if numeric_columns:
            print(f"\n成功转换为数值类型的列 ({len(numeric_columns)}个):")
            for col in numeric_columns:
                print(f"  - {col} ({df_converted[col].dtype})")
        
        # 检查仍为object类型的列
        object_columns = df_converted.select_dtypes(include=['object']).columns.tolist()
        if object_columns:
            print(f"\n仍为Object类型的列 ({len(object_columns)}个):")
            for col in object_columns:
                print(f"  - {col}")
                # 显示该列的前几个唯一值
                unique_values = df_converted[col].dropna().unique()[:3]
                print(f"    示例值: {list(unique_values)}")
        
        # 检查缺失值（转换后）
        print(f"\n转换后缺失值统计:")
        print("-" * 30)
        missing_counts = df_converted.isnull().sum()
        missing_columns = missing_counts[missing_counts > 0]
        if len(missing_columns) > 0:
            for col, count in missing_columns.items():
                percentage = (count / len(df_converted)) * 100
                print(f"{col:<40} {count:>6d} ({percentage:5.1f}%)")
        else:
            print("没有缺失值")
        
        # 显示转换后前几行数据
        print(f"\n转换后前3行数据预览:")
        print("-" * 100)
        print(df_converted.head(3))
        
        # 转换成功率统计
        print(f"\n数据类型转换成功率:")
        print("-" * 40)
        total_cols = len(df.columns)
        numeric_cols = len(numeric_columns)
        object_cols = len(object_columns)
        print(f"总列数: {total_cols}")
        print(f"成功转换为数值: {numeric_cols} ({numeric_cols/total_cols*100:.1f}%)")
        print(f"仍为Object类型: {object_cols} ({object_cols/total_cols*100:.1f}%)")
        
    except Exception as e:
        print(f"读取文件时发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_excel_dtypes()