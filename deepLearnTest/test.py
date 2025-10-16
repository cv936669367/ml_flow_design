import numpy as np
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA
from sklearn.cross_decomposition import PLSRegression
from sklearn.preprocessing import LabelEncoder, StandardScaler
from mpl_chord_diagram import chord_diagram  # 用于绘制弦图的库
import pandas as pd

# 设置中文字体，确保中文正常显示
plt.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]
plt.rcParams["axes.unicode_minus"] = False  # 解决负号显示问题


# --------------------------
# 1. 数据生成模块
# --------------------------
def generate_data():
    """生成用于PCA和PLS分析的模拟数据"""
    np.random.seed(42)  # 设置随机种子，保证结果可复现

    # 生成PCA数据（10个变量，200个样本）
    n_samples = 200
    n_vars = 10
    X_pca = np.random.randn(n_samples, n_vars)
    # 加入一定相关性，使PCA更有意义
    X_pca[:, 0:3] += np.random.randn(n_samples, 1) * 2  # 前3个变量相关
    X_pca[:, 4:7] += np.random.randn(n_samples, 1) * 1.5  # 中间3个变量相关

    # 生成PLS-DA数据（10个自变量，3个类别）
    X_pls = np.random.randn(n_samples, n_vars)
    y_pls = np.random.choice(
        ["健康", "患病早期", "患病晚期"], size=n_samples, p=[0.4, 0.3, 0.3]
    )
    # 让变量与类别产生关联
    X_pls[y_pls == "健康", 0:2] += 2
    X_pls[y_pls == "患病早期", 3:5] += 2
    X_pls[y_pls == "患病晚期", 6:8] += 2

    return X_pca, X_pls, y_pls


# --------------------------
# 2. PCA分析与弦图绘制
# --------------------------
def pca_chord_analysis(X):
    """执行PCA分析并绘制变量-主成分关系弦图"""
    # 数据标准化
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # 执行PCA（保留3个主成分）
    pca = PCA(n_components=3)
    pca.fit(X_scaled)
    loadings = pca.components_.T  # 载荷矩阵：[变量数, 主成分数]
    print(loadings, "123123123")
    # 提取前6个变量和前2个主成分（简化可视化）
    n_vars = 6
    n_comps = 2
    var_names = [f"变量{i+1}" for i in range(n_vars)]
    comp_names = [f"主成分{i+1}" for i in range(n_comps)]

    # 构建关系矩阵（变量→主成分的贡献强度，取载荷绝对值）
    relation_matrix = np.abs(loadings[:n_vars, :n_comps])

    # 构造弦图所需的完整矩阵（包含双向连接）
    all_labels = var_names + comp_names
    matrix_size = len(all_labels)
    chord_matrix = np.zeros((matrix_size, matrix_size))

    # 填充变量到主成分的连接
    chord_matrix[:n_vars, n_vars : n_vars + n_comps] = relation_matrix
    # 填充主成分到变量的连接（反向，强度相同）
    chord_matrix[n_vars : n_vars + n_comps, :n_vars] = relation_matrix.T

    # 绘制弦图
    fig, ax = plt.subplots(figsize=(10, 10))
    chord_diagram(
        chord_matrix,
        all_labels,
        gap=0.03,  # 环之间的间隙
        use_gradient=True,  # 启用颜色渐变（强度越高颜色越深）
        cmap="viridis",  # 颜色映射
        directed=False,  # 无向图（变量与主成分是双向关联）
        rotate_names=True,  # 旋转标签避免重叠
        fontsize=12,  # 标签字体大小
        fontcolor="white",  # 标签颜色
        ax=ax,
    )
    plt.title("PCA变量-主成分关系弦图", fontsize=15)
    return fig


# --------------------------
# 3. PLS-DA分析与弦图绘制
# --------------------------
def pls_chord_analysis(X, y):
    """执行PLS-DA分析并绘制变量-PLS成分-类别关系弦图"""
    # 数据预处理
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)  # 类别编码为数值

    # 执行PLS（保留2个成分）
    pls = PLSRegression(n_components=2)
    pls.fit(X_scaled, y_encoded)
    x_loadings = pls.x_loadings_  # X载荷：[变量数, 成分数]

    # 提取关键元素（简化可视化）
    n_vars = 6
    n_comps = 2
    var_names = [f"变量{i+1}" for i in range(n_vars)]
    comp_names = [f"PLS成分{i+1}" for i in range(n_comps)]
    class_names = list(le.classes_)  # 类别名称

    # 构建关系矩阵
    # 1) 变量→PLS成分（用X载荷绝对值表示关联强度）
    var_to_comp = np.abs(x_loadings[:n_vars, :n_comps])

    # 2) PLS成分→类别（用PLS得分与类别的相关性表示，这里简化计算）
    pls_scores = pls.transform(X_scaled)  # 样本在PLS成分上的得分
    comp_to_class = np.zeros((n_comps, len(class_names)))
    for i in range(n_comps):
        for j, cls in enumerate(class_names):
            # 计算该成分得分与该类别的相关性（简化为均值差异）
            comp_to_class[i, j] = np.abs(pls_scores[y == cls, i].mean())

    # 标准化关联强度（使数值在0-1范围，便于可视化）
    comp_to_class = comp_to_class / comp_to_class.max()

    # 构造弦图完整矩阵
    all_labels = var_names + comp_names + class_names
    matrix_size = len(all_labels)
    chord_matrix = np.zeros((matrix_size, matrix_size))

    # 填充变量→PLS成分
    chord_matrix[:n_vars, n_vars : n_vars + n_comps] = var_to_comp
    # 填充PLS成分→类别
    chord_matrix[n_vars : n_vars + n_comps, n_vars + n_comps :] = comp_to_class

    # 绘制弦图
    fig, ax = plt.subplots(figsize=(12, 12))
    chord_diagram(
        chord_matrix,
        all_labels,
        gap=0.03,
        use_gradient=True,
        cmap="plasma",  # 不同的颜色映射，区分于PCA
        directed=True,  # 有向图（变量→成分→类别是单向传递）
        rotate_names=True,
        fontsize=12,
        fontcolor="white",
        ax=ax,
    )
    plt.title("PLS-DA变量-PLS成分-类别关系弦图", fontsize=15)
    return fig


# --------------------------
# 主函数：运行整个流程
# --------------------------
def main():
    # 生成数据
    X_pca, X_pls, y_pls = generate_data()
    print("数据生成完成：")
    print(f"PCA数据 shape: {X_pca.shape}")
    print(f"PLS数据 shape: {X_pls.shape}, 类别: {np.unique(y_pls)}")

    # 绘制PCA弦图
    fig1 = pca_chord_analysis(X_pca)

    # 绘制PLS弦图
    fig2 = pls_chord_analysis(X_pls, y_pls)

    # 显示图像
    plt.show()

    # 可选：保存图像
    # fig1.savefig('pca_chord.png', dpi=300, bbox_inches='tight')
    # fig2.savefig('pls_chord.png', dpi=300, bbox_inches='tight')
    # print("图像已保存为PNG文件")


if __name__ == "__main__":
    main()
