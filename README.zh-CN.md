# AI Flow Design（AI 机器学习低代码设计器）

[English README](README.md)

AI Flow Design 是一个面向机器学习流程的可视化低代码设计器：通过拖拽节点与连线的方式搭建数据处理与建模流程，并在后端执行
整个工作流，查看中间结果、图表与产物（模型/标准化器）。

## 截图展示

- 流程画布\
  ![流程画布](docs/images/flow-designer-canvas.png)
- 节点参数面板\
  ![节点参数面板](docs/images/node-config-panel.png)
- 执行日志与输出\
  ![执行日志与输出](docs/images/execution-outputs.png)
- MinIO 模型/标准化器产物\
  ![MinIO 产物](docs/images/minio-artifacts.png)

## 功能特性

- 可视化流程编排：拖拽节点、连线、参数面板配置
- 丰富的节点库
  - 数据导入：CSV / Excel / API / 数据库
  - 数据处理：补全、清洗、切分、标准化、特征工程等
  - 机器学习：PCA、PLS、决策树、随机森林、SARIMA、XGBoost、LightGBM
  - 深度学习：BP、LSTM
  - 评估与可视化：指标、混淆矩阵、表格、图表等
  - 优化算法：差分进化、SLSQP、PSO 等
- 后端执行引擎：按节点类型路由到对应执行器（执行器工厂模式）
- 大对象自动落盘 MinIO：DataFrame / numpy / model / scaler 等输出自动存储并返回引用
- 执行记录与日志：PostgreSQL 存元数据，Redis 存执行日志/状态（视配置而定）

## 技术栈

- 前端：Vue 3、Vite、Pinia、Element Plus、relation-graph
- 后端：Flask、Flask-SocketIO、SQLAlchemy、Flask-Migrate、pandas、scikit-learn、scipy
- 基础设施：PostgreSQL、Redis、MinIO

## 项目结构

```
ai_flow_design/
├── frontend/          # Vue3 前端（流程设计器）
├── backend/           # Flask 后端（API + 执行引擎）
├── docs/              # 文档资源（截图等）
└── README.md
```

## 快速开始

### 先决条件

- Node.js >= 18（推荐使用最新 LTS）
- Python >= 3.9
- PostgreSQL
- Redis
- MinIO（S3 兼容对象存储）

### 后端启动

1. 配置环境变量

复制 [backend/.env.example](file:///Users/linzhiyuan/Documents/AI/ai_flow_design/backend/.env.example) 为 `backend/.env`
并按需修改数据库 / Redis / MinIO 等配置。后端会自动加载 `backend/.env`（使用 python-dotenv）。

- PostgreSQL：`DB_HOST`、`DB_PORT`、`DB_NAME`、`DB_USER`、`DB_PASSWORD`
- Redis：`REDIS_HOST`、`REDIS_PORT`、`REDIS_PASSWORD`
- MinIO：`MINIO_ENDPOINT`、`MINIO_ACCESS_KEY`、`MINIO_SECRET_KEY`、`MINIO_SECURE`

1. 安装依赖并启动

```bash
cd backend
pip install -r requirements.txt
python app.py --port 5001
```

3.（可选）数据库迁移

```bash
cd backend
python manage.py db upgrade
```

### 前端启动

1. 配置环境变量

复制 [frontend/.env.example](file:///Users/linzhiyuan/Documents/AI/ai_flow_design/frontend/.env.example) 为
`frontend/.env`，并配置：

- `VITE_API_BASE_URL`：后端地址（如 `http://127.0.0.1:5001`）
- `VITE_API_MINIO_URL`：MinIO 地址（如 `http://127.0.0.1:9000`）

1. 安装依赖并启动

```bash
cd frontend
npm install
npm run dev
```

前端默认 `http://localhost:3000`，并通过 Vite 代理：

- `/api` -> `VITE_API_BASE_URL`
- `/minio` -> `VITE_API_MINIO_URL`

## 使用说明

1. 从左侧节点面板拖拽节点到画布
2. 通过连线定义数据流向
3. 在右侧参数面板配置节点参数
4. 执行流程并查看各节点输出、图表与产物

## 开发说明

### 节点执行机制

- 前端节点定义：`frontend/src/utils/nodeTypes.js`
- 后端执行入口：`backend/services/node_execution_engine.py` 根据节点类型路由到执行器
- 大对象自动落盘：`backend/services/executors/data_manager.py` 将 DataFrame / 模型 / 标准化器等保存到 MinIO

### 新增节点的基本步骤

1. 在 `frontend/src/utils/nodeTypes.js` 中新增节点定义（inputs/outputs/config）
2. 在 `backend/services/executors/` 中实现对应执行器逻辑
3. 在 `backend/services/node_execution_engine.py` 中注册节点类型与执行器映射

## 模型与标准化器产物（Artifacts）

训练产出（模型/标准化器）与大中间结果会保存到 MinIO；同时将元数据写入 PostgreSQL，便于版本化管理与复用。

## 常见问题排查

- MinIO 报 `InvalidBucketName`：bucket 名只能包含小写字母/数字/连字符 `-`。
- 前端调用不了后端：检查 `frontend/.env` 以及 `frontend/vite.config.js` 的代理配置。
- 数据库迁移失败：确认 `backend/.env` 的数据库连接参数后重新执行 `python manage.py db upgrade`。

## License

本项目采用 Apache-2.0 许可证，详见 [LICENSE](file:///Users/linzhiyuan/Documents/AI/ai_flow_design/LICENSE)。
