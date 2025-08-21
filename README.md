<!--
 * @Author: H_x
 * @Date: 2025-08-18 16:27:29
 * @LastEditTime: 2025-08-18 17:00:44
 * @LastEditors: H_x
 * @Description:
 * @FilePath: /ai_flow_design/README.md
-->

# AI 机器学习低代码设计器

一个基于 Vue3 + relation-graph 前端和 Flask 后端的 AI 机器学习流程可视化设计器。

## 功能特性

### 节点类型

-   **数据导入**: CSV、Excel、API、数据库导入
-   **数据处理**: 数据补全、数据清洗、训练测试分割
-   **机器学习模型**: PCA、PLS、决策树、随机森林、SARIMA
-   **优化算法**: 差分进化、SLSQP
-   **数据展示**: 表格、图表可视化

### 技术栈

-   前端: Vue3 + Pinia + relation-graph + Element Plus
-   后端: Flask + pandas + scikit-learn + scipy

## 项目结构

```
ai_flow_design/
├── frontend/          # Vue3前端应用
├── backend/           # Flask后端API
└── README.md
```

## 快速开始

### 安装依赖

```bash
# 后端依赖
cd backend
pip install -r requirements.txt

# 前端依赖
cd frontend
npm install
```

### 启动服务

```bash
# 启动后端服务 (端口5000)
cd backend
python run.py

# 启动前端服务 (端口3000)
cd frontend
npm run dev
```

## 使用说明

1. 从左侧节点面板拖拽节点到画布
2. 连接节点形成数据处理流程
3. 配置每个节点的参数
4. 执行整个流程并查看结果

## 示例流程

1. **CSV 导入** → 输出 pandas DataFrame
2. **数据补全** → 处理缺失值
3. **随机森林** → 训练模型并配置参数
4. **保存模型** → 持久化训练好的模型
5. **差分进化优化** → 使用保存的模型进行优化
6. **图表展示** → 可视化优化结果
