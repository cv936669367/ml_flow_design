"""
Author: H_x
Date: 2025-10-24 00:15:21
LastEditTime: 2025-10-24 00:15:25
LastEditors: H_x
Description: 
FilePath: /ai_flow_design/optimizeTest/de_test.py
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import differential_evolution
from scipy.optimize import NonlinearConstraint  # 修正：使用SciPy标准约束类型


# ---------------------- 1. 定义目标函数（待最小化） ----------------------
def sphere_function(x):
    """Sphere函数：f(x) = x1² + x2² + x3²"""
    return x[0] ** 2 + x[1] ** 2 + x[2] ** 2


# ---------------------- 2. 定义约束条件 ----------------------
# 不等式约束：constraint_fun(x) >= 0 表示满足约束
def constraint1(x):
    # 约束1：x1 + x2 >= 5 → 转换为 x1 + x2 - 5 >= 0
    return x[0] + x[1] - 5


def constraint2(x):
    # 约束2：x3 - x1 <= 3 → 转换为 x1 - x3 + 3 >= 0
    return x[0] - x[2] + 3


# 约束列表（修正为SciPy支持的约束类型）
# 使用 NonlinearConstraint(fun, lb, ub) 表示 fun(x) ∈ [lb, ub]
constraints = [
    NonlinearConstraint(constraint1, 0.0, np.inf),  # x1 + x2 - 5 >= 0
    NonlinearConstraint(constraint2, 0.0, np.inf),  # x1 - x3 + 3 >= 0
]


# ---------------------- 3. 配置优化参数及回调函数 ----------------------
# 用于记录每代最优目标函数值
best_fun_history = []


# 回调函数（修正签名）：SciPy传入的是当前最优解向量 xk 和收敛度
# 记录当前最优解的目标函数值
def callback(xk, convergence):
    best_fun_history.append(sphere_function(xk))


# 变量范围
bounds = [(0, 10), (0, 10), (0, 10)]  # x1范围：0~10  # x2范围：0~10  # x3范围：0~10

# 差分进化参数
params = {
    "func": sphere_function,
    "bounds": bounds,
    "constraints": constraints,
    "maxiter": 100,
    "popsize": 20,
    "mutation": 0.7,
    "recombination": 0.9,
    "seed": 42,
    "disp": True,
    "callback": callback,
}


# ---------------------- 4. 运行优化 ----------------------
result = differential_evolution(**params)


# ---------------------- 5. 解析结果（验证约束是否满足） ----------------------
print("\n优化结果：")
print(f"最优解（x1, x2, x3）：{result.x.round(4)}")
print(f"最优目标函数值：{result.fun:.6f}")
print(
    f"是否满足约束1（x1 + x2 >=5）：{constraint1(result.x) >= -1e-6}（计算值：{constraint1(result.x):.4f}）"
)
print(
    f"是否满足约束2（x3 - x1 <=3）：{constraint2(result.x) >= -1e-6}（计算值：{constraint2(result.x):.4f}）"
)
print(f"是否收敛：{result.success}")


# ---------------------- 6. 可视化收敛曲线 ----------------------
plt.figure(figsize=(10, 4))
plt.plot(best_fun_history, label="每代最优目标函数值")
plt.xlabel("迭代次数")
plt.ylabel("Sphere函数值（带约束，越小越好）")
plt.title("带约束的差分进化收敛曲线")
plt.legend()
plt.grid(True)
plt.show()
