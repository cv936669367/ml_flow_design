# AI Flow Design

[中文 README](README.zh-CN.md)

AI Flow Design is a visual, low-code workflow builder for machine learning pipelines. It lets you compose data import, preprocessing, training, evaluation, visualization, and optimization steps as a directed graph, then execute the flow and inspect artifacts/results.

## Screenshots

- Flow designer canvas\
  ![Flow Designer Canvas](docs/images/flow-designer-canvas.png)
- Node configuration panel\
  ![Node Configuration Panel](docs/images/node-config-panel.png)
- Execution logs & outputs\
  ![Execution Outputs](docs/images/execution-outputs.png)
- MinIO artifacts (models/scalers)\
  ![MinIO Artifacts](docs/images/minio-artifacts.png)

## Features

- Visual flow designer (drag & drop, connect nodes, configure parameters)
- Rich node library
  - Data import: CSV / Excel / API / Database
  - Data processing: cleaning, completion, split, normalization, feature engineering
  - Machine learning: PCA, PLS, Decision Tree, Random Forest, SARIMA, XGBoost, LightGBM
  - Deep learning: BP, LSTM
  - Evaluation & visualization: metrics, confusion matrix, tables, charts
  - Optimization: differential evolution, SLSQP, PSO, etc.
- Execution engine with unified node executors (factory routing)
- Large-object persistence backed by MinIO (DataFrame / model / scaler / numpy, etc.)
- Workflow execution tracking and node logs (PostgreSQL + Redis)

## Tech Stack

- Frontend: Vue 3, Vite, Pinia, Element Plus, relation-graph
- Backend: Flask, Flask-SocketIO, SQLAlchemy, Flask-Migrate, pandas, scikit-learn, scipy
- Infrastructure: PostgreSQL, Redis, MinIO

## Repository Structure

```
ai_flow_design/
├── frontend/          # Vue 3 app (designer UI)
├── backend/           # Flask API + execution engine
├── docs/              # Documentation assets (screenshots, etc.)
└── README.md
```

## Quick Start

### Prerequisites

- Node.js >= 18 (recommended: latest LTS)
- Python >= 3.9
- PostgreSQL
- Redis
- MinIO (S3 compatible)

### Backend

1. Create environment file

Copy [backend/.env.example](file:///Users/linzhiyuan/Documents/AI/ai_flow_design/backend/.env.example) to `backend/.env` and update values.

The backend loads `backend/.env` automatically (via `python-dotenv`) when present.

Key variables:

- PostgreSQL: `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`
- Redis: `REDIS_HOST`, `REDIS_PORT`, `REDIS_PASSWORD`
- MinIO: `MINIO_ENDPOINT`, `MINIO_ACCESS_KEY`, `MINIO_SECRET_KEY`, `MINIO_SECURE`

1. Install dependencies & run

```bash
cd backend
pip install -r requirements.txt
python app.py --port 5001
```

1. (Optional) Database migrations

```bash
cd backend
python manage.py db upgrade
```

### Frontend

1. Create environment file

Copy [frontend/.env.example](file:///Users/linzhiyuan/Documents/AI/ai_flow_design/frontend/.env.example) to `frontend/.env` and update values.

1. Install dependencies & run

```bash
cd frontend
npm install
npm run dev
```

The dev server runs on `http://localhost:3000` and proxies:

- `/api` -> `VITE_API_BASE_URL`
- `/minio` -> `VITE_API_MINIO_URL`

## Usage

1. Drag nodes from the left panel onto the canvas
2. Connect nodes to define the data flow
3. Configure node parameters in the right panel
4. Run the flow and inspect node outputs / artifacts / charts

## Development Notes

### How Node Execution Works

- Frontend nodes are defined in `frontend/src/utils/nodeTypes.js`
- Backend routes node execution requests to executors via a factory mapping in `backend/services/node_execution_engine.py`
- Large objects (DataFrame / model / scaler / numpy arrays) are persisted to MinIO using `backend/services/executors/data_manager.py`

### Adding a New Node Type

1. Add node definition in `frontend/src/utils/nodeTypes.js` (label, inputs/outputs, config schema)
2. Implement executor logic under `backend/services/executors/`
3. Register node type mapping in `backend/services/node_execution_engine.py`

## Model & Scaler Artifacts

Training outputs (models/scalers) and large intermediate data are stored in MinIO; metadata is stored in PostgreSQL.

## Troubleshooting

- If MinIO returns `InvalidBucketName`, ensure the bucket name contains only lowercase letters, numbers and `-`.
- If the UI cannot call backend APIs, check `frontend/.env` and the Vite proxy settings in `frontend/vite.config.js`.
- If migrations fail, confirm PostgreSQL connection settings in `backend/.env` and rerun `python manage.py db upgrade`.

## License

Apache-2.0. See [LICENSE](file:///Users/linzhiyuan/Documents/AI/ai_flow_design/LICENSE).
