import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cross_decomposition import PLSRegression
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split  # 新增：数据划分

# 1. 生成数据
np.random.seed(123)
n_samples = 150
n_features = 6
X = np.random.randn(n_samples, n_features)
X[:, 2] = 0.7 * X[:, 0] + 0.2 * X[:, 1] + 0.1 * np.random.randn(n_samples)  # 特征相关性
X[:, 4] = 0.6 * X[:, 1] + 0.3 * X[:, 3] + 0.1 * np.random.randn(n_samples)
Y = (
    3 * X[:, 0] + 2 * X[:, 1] - 1.5 * X[:, 3] + 0.5 * np.random.randn(n_samples)
)  # Y与部分特征相关
Y = Y.reshape(-1, 1)

# 2. 划分训练集和测试集（7:3）
X_train, X_test, Y_train, Y_test = train_test_split(
    X, Y, test_size=0.3, random_state=42  # 固定random_state确保可复现
)

# 3. 标准化（用训练集参数标准化，避免数据泄露）
scaler_X = StandardScaler()
scaler_Y = StandardScaler()
# 训练集标准化
X_train_scaled = scaler_X.fit_transform(X_train)
Y_train_scaled = scaler_Y.fit_transform(Y_train)
# 测试集标准化（用训练集的scaler）
X_test_scaled = scaler_X.transform(X_test)
Y_test_scaled = scaler_Y.transform(Y_test)

# 4. 仅用训练集拟合1次最大成分模型（4个成分）
n_components_max = 4
pls = PLSRegression(n_components=n_components_max)
pls.fit(X_train_scaled, Y_train_scaled)  # 仅在训练集上拟合！

# 5. 计算训练集和测试集上各成分的R²贡献（无循环内拟合）
# 存储结果：训练集
train_cumulative_r2x = []
train_marginal_r2x = []
train_cumulative_r2y = []
train_marginal_r2y = []
# 存储结果：测试集
test_cumulative_r2x = []
test_marginal_r2x = []
test_cumulative_r2y = []
test_marginal_r2y = []

for n in range(1, n_components_max + 1):
    # ----------------------
    # 提取前n个成分的核心参数（从训练好的模型中取）
    # ----------------------
    # 训练集得分：(n_train, n)
    X_train_scores_n = pls.transform(X_train_scaled)[:, :n]
    # 测试集得分：(n_test, n)（用训练好的模型转换）
    X_test_scores_n = pls.transform(X_test_scaled)[:, :n]
    # X载荷（前n个成分）：(n_features, n)
    X_loadings_n = pls.x_loadings_[:, :n]
    # Y权重（前n个成分）：(n_features, n) → 转换为(n, 1)用于预测
    y_weights_n = pls.y_weights_[:, :n].mean(axis=0).reshape(-1, 1)  # 确保维度匹配

    # ----------------------
    # 训练集指标计算
    # ----------------------
    # R²X（训练集）：重构X_train
    X_train_recon = X_train_scores_n @ X_loadings_n.T
    train_r2x = r2_score(X_train_scaled, X_train_recon)
    train_cumulative_r2x.append(train_r2x)
    train_marginal_r2x.append(
        train_r2x if n == 1 else train_cumulative_r2x[-1] - train_cumulative_r2x[-2]
    )

    # R²Y（训练集）：预测Y_train
    Y_train_pred = X_train_scores_n @ y_weights_n
    train_r2y = r2_score(Y_train_scaled, Y_train_pred)
    train_cumulative_r2y.append(train_r2y)
    train_marginal_r2y.append(
        train_r2y if n == 1 else train_cumulative_r2y[-1] - train_cumulative_r2y[-2]
    )

    # ----------------------
    # 测试集指标计算（评估泛化能力）
    # ----------------------
    # R²X（测试集）：重构X_test
    X_test_recon = X_test_scores_n @ X_loadings_n.T
    test_r2x = r2_score(X_test_scaled, X_test_recon)
    test_cumulative_r2x.append(test_r2x)
    test_marginal_r2x.append(
        test_r2x if n == 1 else test_cumulative_r2x[-1] - test_cumulative_r2x[-2]
    )

    # R²Y（测试集）：预测Y_test
    Y_test_pred = X_test_scores_n @ y_weights_n
    test_r2y = r2_score(Y_test_scaled, Y_test_pred)
    test_cumulative_r2y.append(test_r2y)
    test_marginal_r2y.append(
        test_r2y if n == 1 else test_cumulative_r2y[-1] - test_cumulative_r2y[-2]
    )

# 6. 整理结果表格（训练集+测试集）
results = pd.DataFrame(
    {
        "成分数量": range(1, n_components_max + 1),
        # 训练集
        "训练集-累积R²X": [round(x, 4) for x in train_cumulative_r2x],
        "训练集-边际R²X": [round(x, 4) for x in train_marginal_r2x],
        "训练集-累积R²Y": [round(x, 4) for x in train_cumulative_r2y],
        "训练集-边际R²Y": [round(x, 4) for x in train_marginal_r2y],
        # 测试集
        "测试集-累积R²X": [round(x, 4) for x in test_cumulative_r2x],
        "测试集-边际R²X": [round(x, 4) for x in test_marginal_r2x],
        "测试集-累积R²Y": [round(x, 4) for x in test_cumulative_r2y],
        "测试集-边际R²Y": [round(x, 4) for x in test_marginal_r2y],
    }
)
print("训练集和测试集的PLS成分R²贡献：")
print(results)
