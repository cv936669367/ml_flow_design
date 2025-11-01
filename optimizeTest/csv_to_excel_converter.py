import pandas as pd

def csv_to_excel():
    """将工厂优化数据从CSV转换为Excel格式"""
    
    # 读取CSV文件
    csv_file = 'factory_optimization_data.csv'
    excel_file = 'factory_optimization_data.xlsx'
    
    try:
        # 读取CSV数据
        print(f"正在读取 {csv_file}...")
        df = pd.read_csv(csv_file)
        
        # 显示数据基本信息
        print(f"数据形状: {df.shape}")
        print(f"列名: {list(df.columns)}")
        
        # 保存为Excel文件
        print(f"正在保存为 {excel_file}...")
        df.to_excel(excel_file, index=False, sheet_name='工厂优化数据')
        
        print(f"✅ 转换完成！")
        print(f"📁 输入文件: {csv_file}")
        print(f"📁 输出文件: {excel_file}")
        print(f"📊 数据行数: {len(df)}")
        print(f"📊 数据列数: {len(df.columns)}")
        
        # 显示前几行数据预览
        print("\n📋 数据预览:")
        print(df.head())
        
        return excel_file
        
    except FileNotFoundError:
        print(f"❌ 错误: 找不到文件 {csv_file}")
        return None
    except Exception as e:
        print(f"❌ 转换过程中出现错误: {str(e)}")
        return None

if __name__ == "__main__":
    csv_to_excel()