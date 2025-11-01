import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_squared_error
import matplotlib.pyplot as plt
from mealpy import GWO
from mealpy.utils.space import FloatVar
import warnings
warnings.filterwarnings('ignore')

def generate_factory_data(n_samples=1000):
    """
    生成工厂生产优化数据
    
    场景说明：
    - 一个化工厂有4个关键生产参数需要优化
    - 目标是同时最小化生产成本和环境污染
    
    输入变量：
    - temperature (温度): 150-250°C，影响反应效率和能耗
    - pressure (压力): 1-5 bar，影响产品质量和设备损耗
    - flow_rate (流量): 10-50 L/min，影响产量和原料消耗
    - catalyst_ratio (催化剂比例): 0.1-1.0，影响反应速度和成本
    
    目标函数：
    - cost (生产成本): 主要受温度和催化剂影响
    - pollution (环境污染): 主要受压力和流量影响
    """
    
    np.random.seed(42)
    
    # 生成输入变量
    temperature = np.random.uniform(150, 250, n_samples)      # 温度 150-250°C
    pressure = np.random.uniform(1, 5, n_samples)            # 压力 1-5 bar
    flow_rate = np.random.uniform(10, 50, n_samples)         # 流量 10-50 L/min
    catalyst_ratio = np.random.uniform(0.1, 1.0, n_samples) # 催化剂比例 0.1-1.0
    
    # 定义目标函数（真实函数）
    def true_cost_function(temp, press, flow, cat):
        """
        生产成本函数
        - 温度过高增加能耗成本
        - 催化剂比例高增加原料成本
        - 最优温度约200°C，最优催化剂比例约0.3
        """
        energy_cost = 0.01 * (temp - 200)**2  # 能耗成本，最优温度200°C
        catalyst_cost = 50 * cat**2            # 催化剂成本，比例越高越贵
        base_cost = 100                        # 基础成本
        # 添加一些交互效应
        interaction = 0.005 * temp * cat       # 温度和催化剂的交互效应
        return base_cost + energy_cost + catalyst_cost + interaction
    
    def true_pollution_function(temp, press, flow, cat):
        """
        环境污染函数
        - 压力过高产生更多废气
        - 流量过大产生更多废水
        - 最优压力约2.5 bar，最优流量约25 L/min
        """
        air_pollution = 2 * (press - 2.5)**2   # 废气污染，最优压力2.5 bar
        water_pollution = 0.1 * (flow - 25)**2 # 废水污染，最优流量25 L/min
        base_pollution = 20                     # 基础污染
        # 添加一些交互效应
        interaction = 0.02 * press * flow       # 压力和流量的交互效应
        return base_pollution + air_pollution + water_pollution + interaction
    
    # 计算真实目标值
    cost_true = true_cost_function(temperature, pressure, flow_rate, catalyst_ratio)
    pollution_true = true_pollution_function(temperature, pressure, flow_rate, catalyst_ratio)
    
    # 添加噪声模拟实际测量误差
    cost_noise = np.random.normal(0, 5, n_samples)      # 成本测量误差 ±5
    pollution_noise = np.random.normal(0, 2, n_samples) # 污染测量误差 ±2
    
    cost_measured = cost_true + cost_noise
    pollution_measured = pollution_true + pollution_noise
    
    # 创建数据框
    data = pd.DataFrame({
        'temperature': temperature,
        'pressure': pressure,
        'flow_rate': flow_rate,
        'catalyst_ratio': catalyst_ratio,
        'cost': cost_measured,
        'pollution': pollution_measured,
        'cost_true': cost_true,
        'pollution_true': pollution_true
    })
    
    return data

def find_theoretical_optimum():
    """找到理论最优解"""
    print("=== 理论最优解分析 ===")
    
    # 单目标最优解
    print("单目标最优:")
    print("成本最优解: 温度=200°C, 压力=任意, 流量=任意, 催化剂=0.1")
    print("污染最优解: 温度=任意, 压力=2.5bar, 流量=25L/min, 催化剂=任意")
    
    # 多目标折中解（权重相等）
    def combined_objective(params):
        temp, press, flow, cat = params
        cost = 100 + 0.01 * (temp - 200)**2 + 50 * cat**2 + 0.005 * temp * cat
        pollution = 20 + 2 * (press - 2.5)**2 + 0.1 * (flow - 25)**2 + 0.02 * press * flow
        return 0.5 * cost + 0.5 * pollution  # 权重相等
    
    # 网格搜索找最优解
    best_obj = float('inf')
    best_params = None
    
    for temp in np.linspace(150, 250, 50):
        for press in np.linspace(1, 5, 20):
            for flow in np.linspace(10, 50, 20):
                for cat in np.linspace(0.1, 1.0, 20):
                    obj = combined_objective([temp, press, flow, cat])
                    if obj < best_obj:
                        best_obj = obj
                        best_params = [temp, press, flow, cat]
    
    temp_opt, press_opt, flow_opt, cat_opt = best_params
    cost_opt = 100 + 0.01 * (temp_opt - 200)**2 + 50 * cat_opt**2 + 0.005 * temp_opt * cat_opt
    pollution_opt = 20 + 2 * (press_opt - 2.5)**2 + 0.1 * (flow_opt - 25)**2 + 0.02 * press_opt * flow_opt
    
    print(f"\n多目标折中解 (权重w1=w2=0.5):")
    print(f"最优解: 温度={temp_opt:.1f}°C, 压力={press_opt:.1f}bar, 流量={flow_opt:.1f}L/min, 催化剂={cat_opt:.3f}")
    print(f"目标值: 成本={cost_opt:.2f}, 污染={pollution_opt:.2f}")
    print(f"加权目标值: {best_obj:.2f}")
    
    return best_params, cost_opt, pollution_opt, best_obj

def train_random_forest(data):
    """训练随机森林模型"""
    print("\n开始训练随机森林模型...")
    
    # 准备数据
    X = data[['temperature', 'pressure', 'flow_rate', 'catalyst_ratio']]
    y_cost = data['cost']
    y_pollution = data['pollution']
    
    # 训练成本预测模型
    rf_cost = RandomForestRegressor(n_estimators=100, random_state=42)
    rf_cost.fit(X, y_cost)
    
    # 训练污染预测模型
    rf_pollution = RandomForestRegressor(n_estimators=100, random_state=42)
    rf_pollution.fit(X, y_pollution)
    
    # 评估模型性能
    cost_pred = rf_cost.predict(X)
    pollution_pred = rf_pollution.predict(X)
    
    cost_r2 = r2_score(y_cost, cost_pred)
    cost_mse = mean_squared_error(y_cost, cost_pred)
    pollution_r2 = r2_score(y_pollution, pollution_pred)
    pollution_mse = mean_squared_error(y_pollution, pollution_pred)
    
    print("=== 随机森林模型性能 ===")
    print(f"成本模型 - R²: {cost_r2:.4f}, MSE: {cost_mse:.4f}")
    print(f"污染模型 - R²: {pollution_r2:.4f}, MSE: {pollution_mse:.4f}")
    
    return rf_cost, rf_pollution

def optimize_with_gwo(rf_cost, rf_pollution):
    """使用灰狼算法优化"""
    print("\n开始灰狼算法优化...")
    
    def objective_function(solution):
        """目标函数：最小化加权成本和污染"""
        temp, press, flow, cat = solution
        
        # 使用随机森林预测
        X_pred = np.array([[temp, press, flow, cat]])
        cost_pred = rf_cost.predict(X_pred)[0]
        pollution_pred = rf_pollution.predict(X_pred)[0]
        
        # 加权目标函数（权重相等）
        return 0.5 * cost_pred + 0.5 * pollution_pred
    
    # 定义问题
    problem = {
        "obj_func": objective_function,
        "bounds": [
            FloatVar(lb=150, ub=250),    # 温度范围
            FloatVar(lb=1, ub=5),        # 压力范围
            FloatVar(lb=10, ub=50),      # 流量范围
            FloatVar(lb=0.1, ub=1.0)     # 催化剂比例范围
        ],
        "minmax": "min",
        "log_to": None,
    }
    
    # 创建优化器
    optimizer = GWO.OriginalGWO(epoch=100, pop_size=30)
    
    # 求解
    best_agent = optimizer.solve(problem)
    best_solution = best_agent.solution
    
    # 计算最优解的目标值
    temp_opt, press_opt, flow_opt, cat_opt = best_solution
    X_opt = np.array([[temp_opt, press_opt, flow_opt, cat_opt]])
    cost_pred = rf_cost.predict(X_opt)[0]
    pollution_pred = rf_pollution.predict(X_opt)[0]
    obj_value = 0.5 * cost_pred + 0.5 * pollution_pred
    
    print("=== 灰狼算法优化结果 ===")
    print(f"最优解: 温度={temp_opt:.1f}°C, 压力={press_opt:.1f}bar, 流量={flow_opt:.1f}L/min, 催化剂={cat_opt:.3f}")
    print(f"预测目标值: 成本={cost_pred:.2f}, 污染={pollution_pred:.2f}")
    print(f"加权目标值: {obj_value:.2f}")
    
    return best_solution, cost_pred, pollution_pred, obj_value

def main():
    """主函数"""
    print("🏭 工厂生产优化问题")
    print("=" * 50)
    print("场景：化工厂需要优化4个生产参数")
    print("目标：同时最小化生产成本和环境污染")
    print("参数：温度、压力、流量、催化剂比例")
    
    # 生成数据
    data = generate_factory_data(1000)
    
    # 保存数据
    data.to_csv('factory_optimization_data.csv', index=False)
    print(f"\n数据已保存到 factory_optimization_data.csv")
    
    # 显示数据统计
    print("\n=== 数据统计信息 ===")
    print(data.describe())
    
    # 找到理论最优解
    theoretical_opt, theo_cost, theo_pollution, theo_obj = find_theoretical_optimum()
    
    # 训练随机森林模型
    rf_cost, rf_pollution = train_random_forest(data)
    
    # 使用灰狼算法优化
    gwo_solution, gwo_cost, gwo_pollution, gwo_obj = optimize_with_gwo(rf_cost, rf_pollution)
    
    # 计算灰狼解的真实目标值
    temp_gwo, press_gwo, flow_gwo, cat_gwo = gwo_solution
    true_cost_gwo = 100 + 0.01 * (temp_gwo - 200)**2 + 50 * cat_gwo**2 + 0.005 * temp_gwo * cat_gwo
    true_pollution_gwo = 20 + 2 * (press_gwo - 2.5)**2 + 0.1 * (flow_gwo - 25)**2 + 0.02 * press_gwo * flow_gwo
    true_obj_gwo = 0.5 * true_cost_gwo + 0.5 * true_pollution_gwo
    
    # 结果对比
    print("\n=== 结果对比 ===")
    print("理论最优解:")
    print(f"  参数 = [温度{theoretical_opt[0]:.1f}°C, 压力{theoretical_opt[1]:.1f}bar, 流量{theoretical_opt[2]:.1f}L/min, 催化剂{theoretical_opt[3]:.3f}]")
    print(f"  成本 = {theo_cost:.2f}, 污染 = {theo_pollution:.2f}")
    print(f"  加权目标值 = {theo_obj:.2f}")
    
    print("\n灰狼算法结果:")
    print(f"  参数 = [温度{temp_gwo:.1f}°C, 压力{press_gwo:.1f}bar, 流量{flow_gwo:.1f}L/min, 催化剂{cat_gwo:.3f}]")
    print(f"  成本 = {gwo_cost:.2f}, 污染 = {gwo_pollution:.2f}")
    print(f"  加权目标值 = {gwo_obj:.2f}")
    
    print(f"\n灰狼解的真实目标值:")
    print(f"  真实成本 = {true_cost_gwo:.2f}, 真实污染 = {true_pollution_gwo:.2f}")
    print(f"  真实加权目标值 = {true_obj_gwo:.2f}")
    
    return data, rf_cost, rf_pollution, gwo_solution

if __name__ == "__main__":
    data, rf_cost, rf_pollution, gwo_solution = main()