# 机器学习低代码流程设计器 - 技术架构文档

## 1. 架构设计

```mermaid
graph TD
    A[前端 Vue.js] --> B[WebSocket连接]
    A --> C[HTTP API]
    B --> D[Flask-SocketIO服务器]
    C --> E[Flask REST API]
    D --> F[Redis缓存层]
    E --> F
    E --> G[PostgreSQL数据库]
    E --> L[MinIO对象存储]
    F --> H[任务队列 Redis DB0]
    F --> I[任务状态 Redis DB1]
    F --> J[流程变量池 Redis DB2]
    F --> K[分布式锁 Redis DB3]
    J --> L

    subgraph "前端层"
        A
    end

    subgraph "通信层"
        B
        C
    end

    subgraph "后端服务层"
        D
        E
    end

    subgraph "数据存储层"
        F
        G
        L
    end

    subgraph "Redis数据库分区"
        H
        I
        J
        K
    end
```

## 2. 技术描述

-   前端: Vue.js 3 + Element Plus + relation-graph-vue3

-   后端: Python Flask + Flask-SocketIO + Celery

-   数据库: PostgreSQL 14+

-   缓存: Redis 6+ (多数据库分区)

-   对象存储: MinIO (存储复杂数据类型)

-   WebSocket: Flask-SocketIO

-   任务队列: Celery + Redis

## 3. 路由定义

| 路由                                            | 方法   | 用途                         |
| ----------------------------------------------- | ------ | ---------------------------- |
| /api/flow-instances                             | GET    | 获取流程实例列表             |
| /api/flow-instances                             | POST   | 创建新的流程实例             |
| /api/flow-instances/{id}                        | GET    | 获取指定流程实例详情         |
| /api/flow-instances/{id}                        | PUT    | 更新流程实例(保存节点位置等) |
| /api/flow-instances/{id}                        | DELETE | 删除流程实例                 |
| /api/flow-instances/{id}/execute                | POST   | 执行整个流程                 |
| /api/flow-instances/{id}/nodes/{nodeId}/execute | POST   | 执行单个节点                 |
| /api/flow-instances/{id}/status                 | GET    | 获取流程执行状态             |
| /api/flow-instances/{id}/logs                   | GET    | 获取流程执行日志             |
| /api/flow-instances/{id}/variables              | GET    | 获取流程变量                 |
| /api/flow-instances/{id}/stop                   | POST   | 停止流程执行                 |
| /api/node-types                                 | GET    | 获取可用节点类型             |
| /api/node-types/{type}/schema                   | GET    | 获取节点参数模式             |

## 4. API 定义

### 4.1 核心 API

**流程实例管理**

```
POST /api/flow-instances
```

请求:

| 参数名      | 参数类型 | 是否必需 | 描述         |
| ----------- | -------- | -------- | ------------ |
| name        | string   | true     | 流程实例名称 |
| description | string   | false    | 流程描述     |
| template_id | string   | false    | 基于模板创建 |

响应:

| 参数名      | 参数类型 | 描述         |
| ----------- | -------- | ------------ |
| instance_id | string   | 流程实例 ID  |
| name        | string   | 流程实例名称 |
| status      | string   | 流程状态     |
| created_at  | string   | 创建时间     |

示例:

```json
{
    "name": "数据分析流程",
    "description": "客户数据分析和预测模型"
}
```

**流程执行**

```
POST /api/flow-instances/{id}/execute
```

请求:

| 参数名         | 参数类型 | 是否必需 | 描述                   |
| -------------- | -------- | -------- | ---------------------- |
| clear_previous | boolean  | false    | 是否清空之前的执行结果 |

响应:

| 参数名       | 参数类型 | 描述     |
| ------------ | -------- | -------- |
| execution_id | string   | 执行 ID  |
| status       | string   | 执行状态 |

**节点执行**

```
POST /api/flow-instances/{id}/nodes/{nodeId}/execute
```

请求:

| 参数名          | 参数类型 | 是否必需 | 描述             |
| --------------- | -------- | -------- | ---------------- |
| parameters      | object   | false    | 节点参数覆盖     |
| validate_inputs | boolean  | false    | 是否验证输入约束 |

响应:

| 参数名  | 参数类型 | 描述     |
| ------- | -------- | -------- |
| node_id | string   | 节点 ID  |
| status  | string   | 执行状态 |
| output  | object   | 节点输出 |
| logs    | array    | 执行日志 |

## 5. 服务器架构图

```mermaid
graph TD
    A[Flask应用入口] --> B[路由控制器层]
    B --> C[业务服务层]
    C --> D[数据访问层]
    D --> E[数据库]

    C --> F[Redis管理器]
    F --> G[任务队列管理]
    F --> H[状态管理]
    F --> I[变量池管理]
    F --> J[锁管理]

    C --> Q[MinIO存储服务]
    I --> Q

    C --> K[WebSocket事件处理]
    K --> L[实时通信]

    C --> M[节点执行引擎]
    M --> N[参数解析器]
    M --> O[依赖管理器]
    M --> P[执行调度器]
    M --> R[变量管理器]
    R --> I
    R --> Q

    subgraph "控制器层"
        B
    end

    subgraph "服务层"
        C
        G
        H
        I
        J
        K
        M
        N
        O
        P
        R
    end

    subgraph "数据层"
        D
        E
        F
        Q
    end
```

## 6. 数据模型

### 6.1 数据模型定义

```mermaid
erDiagram
    FLOW_INSTANCES ||--o{ FLOW_EXECUTIONS : has
    FLOW_EXECUTIONS ||--o{ NODE_EXECUTIONS : contains
    NODE_TYPES ||--o{ FLOW_INSTANCES : defines

    FLOW_INSTANCES {
        string id PK
        string name
        string description
        json flow_data
        string status
        datetime created_at
        datetime updated_at
        boolean is_locked
        integer node_count
        integer edge_count
    }

    FLOW_EXECUTIONS {
        string id PK
        string instance_id FK
        string status
        datetime start_time
        datetime end_time
        json variables
        text error_message
    }

    NODE_EXECUTIONS {
        string id PK
        string execution_id FK
        string node_id FK
        string status
        datetime start_time
        datetime end_time
        json input_data
        json output_data
        text logs
        text error_message
    }

    NODE_TYPES {
        string id PK
        string name
        string category
        json input_schema
        json output_schema
        json parameter_schema
        string icon
        text description
    }
```

### 6.2 数据定义语言

**流程实例表 (flow_instances)**

```sql
CREATE TABLE flow_instances (
    id VARCHAR(32) PRIMARY KEY DEFAULT replace(gen_random_uuid()::text, '-', ''),
    name VARCHAR(100) NOT NULL,
    description TEXT,
    flow_data JSONB NOT NULL DEFAULT '{"nodes": [], "edges": []}',
    status VARCHAR(20) DEFAULT 'draft' CHECK (status IN ('draft', 'running', 'completed', 'error', 'stopped')),
    is_locked BOOLEAN DEFAULT FALSE,
    node_count INTEGER DEFAULT 0,
    edge_count INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_flow_instances_status ON flow_instances(status);
CREATE INDEX idx_flow_instances_created_at ON flow_instances(created_at DESC);
CREATE INDEX idx_flow_instances_node_count ON flow_instances(node_count);
```

**flow_data 字段结构说明**

flow_data 字段采用 JSONB 格式存储，包含完整的流程图数据：

```json
{
    "nodes": [
        {
            "id": "node_1757169979066_gfrime4qr",
            "text": "Excel导入",
            "x": -324.4985115297379,
            "y": -218.5425184926679,
            "data": {
                "type": "excel_import",
                "category": "data_import",
                "config": {
                    "sheet_name": "Sheet1",
                    "data_start_col": 0,
                    "data_start_row": 3,
                    "column_row": 1,
                    "column_name_row": 2
                },
                "inputs": [],
                "outputs": [
                    {
                        "name": "data",
                        "label": "DataFrame",
                        "type": "dataframe"
                    },
                    {
                        "name": "columnNames",
                        "label": "Array",
                        "type": "array"
                    }
                ],
                "status": "pending",
                "result": null,
                "error": null
            },
            "styleClass": "node-data_import",
            "color": "#52c41a"
        },
        {
            "id": "node_1757169981777_tknc0kiuo",
            "text": "数据清洗",
            "x": -50.2,
            "y": -180.3,
            "data": {
                "type": "data_cleaning",
                "category": "data_processing",
                "config": {
                    "remove_duplicates": true,
                    "handle_missing": "drop"
                },
                "inputs": [
                    {
                        "name": "data",
                        "label": "DataFrame",
                        "type": "dataframe",
                        "required": true
                    }
                ],
                "outputs": [
                    {
                        "name": "cleaned_data",
                        "label": "DataFrame",
                        "type": "dataframe"
                    }
                ],
                "status": "pending",
                "result": null,
                "error": null
            },
            "styleClass": "node-data_processing",
            "color": "#1890ff"
        }
    ],
    "edges": [
        {
            "id": "edge_1757169985337_iu5d3i29z",
            "from": "node_1757169979066_gfrime4qr",
            "to": "node_1757169981777_tknc0kiuo",
            "fromPort": "data",
            "toPort": "data",
            "connectionType": "data",
            "text": ""
        }
    ]
}
```

**优势：**

-   简化数据库结构，减少表关联查询

-   提高数据读写性能

-   便于前端直接使用，减少数据转换

-   支持复杂的嵌套数据结构

-   利用 PostgreSQL 的 JSONB 索引能力

**流程执行表 (flow_executions)**

```sql
CREATE TABLE flow_executions (
    id VARCHAR(32) PRIMARY KEY DEFAULT replace(gen_random_uuid()::text, '-', ''),
    instance_id VARCHAR(32) NOT NULL REFERENCES flow_instances(id) ON DELETE CASCADE,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'running', 'completed', 'error', 'cancelled')),
    start_time TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    end_time TIMESTAMP WITH TIME ZONE,
    variables JSONB DEFAULT '{}',
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_flow_executions_instance_id ON flow_executions(instance_id);
CREATE INDEX idx_flow_executions_status ON flow_executions(status);
CREATE INDEX idx_flow_executions_start_time ON flow_executions(start_time DESC);
```

**节点执行表 (node_executions)**

```sql
CREATE TABLE node_executions (
    id VARCHAR(32) PRIMARY KEY DEFAULT replace(gen_random_uuid()::text, '-', ''),
    execution_id VARCHAR(32) NOT NULL REFERENCES flow_executions(id) ON DELETE CASCADE,
    node_canvas_id VARCHAR(50) NOT NULL,  -- 节点在画布中的ID
    node_type VARCHAR(50) NOT NULL,       -- 节点类型
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'running', 'success', 'error', 'cancelled')),
    start_time TIMESTAMP WITH TIME ZONE,
    end_time TIMESTAMP WITH TIME ZONE,
    input_data JSONB DEFAULT '{}',
    output_data JSONB DEFAULT '{}',
    logs TEXT,
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_node_executions_execution_id ON node_executions(execution_id);
CREATE INDEX idx_node_executions_node_canvas_id ON node_executions(node_canvas_id);
CREATE INDEX idx_node_executions_status ON node_executions(status);
CREATE INDEX idx_node_executions_node_type ON node_executions(node_type);
```

**节点类型表 (node_types)**

```sql
CREATE TABLE node_types (
    id VARCHAR(32) PRIMARY KEY DEFAULT replace(gen_random_uuid()::text, '-', ''),
    name VARCHAR(100) NOT NULL UNIQUE,
    category VARCHAR(50) NOT NULL,
    input_schema JSONB NOT NULL DEFAULT '{}',
    output_schema JSONB NOT NULL DEFAULT '{}',
    parameter_schema JSONB NOT NULL DEFAULT '{}',
    icon VARCHAR(100),
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_node_types_category ON node_types(category);
CREATE INDEX idx_node_types_name ON node_types(name);

-- 初始化节点类型数据
INSERT INTO node_types (name, category, input_schema, output_schema, parameter_schema, icon, description) VALUES
('csv_import', 'data_input', '{}', '{"data": {"type": "dataframe"}}', '{"file_path": {"type": "string", "required": true}, "encoding": {"type": "string", "default": "utf-8"}}', 'csv', 'CSV文件导入节点'),
('data_cleaning', 'data_processing', '{"data": {"type": "dataframe", "required": true}}', '{"data": {"type": "dataframe"}}', '{"remove_duplicates": {"type": "boolean", "default": true}, "handle_missing": {"type": "string", "default": "drop"}}', 'clean', '数据清洗节点'),
('train_test_split', 'data_processing', '{"data": {"type": "dataframe", "required": true}}', '{"train_data": {"type": "dataframe"}, "test_data": {"type": "dataframe"}}', '{"test_size": {"type": "number", "default": 0.2}, "random_state": {"type": "integer", "default": 42}}', 'split', '训练测试集分割节点'),
('decision_tree', 'machine_learning', '{"train_data": {"type": "dataframe", "required": true}}', '{"model": {"type": "model"}, "predictions": {"type": "array"}}', '{"max_depth": {"type": "integer"}, "min_samples_split": {"type": "integer", "default": 2}}', 'tree', '决策树模型节点'),
('table_merge', 'data_processing', '{"data1": {"type": "dataframe", "required": true}, "data2": {"type": "dataframe", "required": true}}', '{"merged_data": {"type": "dataframe"}}', '{"on": {"type": "string", "required": true}, "how": {"type": "string", "default": "inner"}}', 'merge', '表格合并节点');
```

## 7. Redis 数据结构设计

### 7.1 数据库分区

-   **DB 0**: 任务队列 (Celery)

-   **DB 1**: 任务状态缓存

-   **DB 2**: 流程变量池

-   **DB 3**: 分布式锁

### 7.2 Redis 键设计

**任务状态 (DB 1)**

```
flow:execution:{execution_id}:status -> hash
  - status: running/completed/error
  - progress: 0-100
  - current_node: node_id
  - start_time: timestamp
  - updated_at: timestamp

node:execution:{node_id}:status -> hash
  - status: pending/running/success/error
  - start_time: timestamp
  - end_time: timestamp
  - logs: json_array
```

**流程变量池 (DB 2)**

```
# 节点参数精确管理
flow:variables:{execution_id}:node:{node_id}:params -> hash
  - {param_name}:type -> string (basic/dataframe/model/numpy)
  - {param_name}:value -> string (直接值或MinIO引用)
  - {param_name}:minio_ref -> string (MinIO对象引用，仅复杂类型)
  - {param_name}:metadata -> json (数据元信息：shape、dtype等)

# 节点输出管理
flow:variables:{execution_id}:node:{node_id}:outputs -> hash
  - {output_name}:type -> string
  - {output_name}:value -> string
  - {output_name}:minio_ref -> string
  - {output_name}:metadata -> json

# 全局变量
flow:variables:{execution_id}:global -> hash
  - {var_name}:type -> string
  - {var_name}:value -> string
  - {var_name}:minio_ref -> string

# 节点执行缓存
flow:cache:{execution_id}:{node_id} -> json
  - 节点执行结果缓存

# 参数类型映射
flow:param_types -> hash
  - basic -> "string,number,boolean,array,object"
  - dataframe -> "pandas.DataFrame"
  - model -> "sklearn,tensorflow,pytorch,xgboost"
  - numpy -> "numpy.ndarray,numpy.matrix"
```

**分布式锁 (DB 3)**

```
lock:flow:{instance_id} -> string (execution_id)
lock:node:{node_id} -> string (execution_id)
```

## 8. WebSocket 事件设计

### 8.1 客户端订阅事件

```javascript
// 订阅流程执行状态
socket.emit("subscribe_flow", { instance_id: "xxx" })

// 订阅节点执行状态
socket.emit("subscribe_node", { node_id: "xxx" })
```

### 8.2 服务端推送事件

```javascript
// 流程状态更新
socket.emit('flow_status_update', {
  instance_id: 'xxx',
  execution_id: 'xxx',
  status: 'running',
  progress: 45,
  current_node: 'node_123'
})

// 节点状态更新
socket.emit('node_status_update', {
  node_id: 'xxx',
  status: 'success',
  output: {...},
  logs: ['开始执行...', '处理完成']
})

// 实时日志
socket.emit('execution_log', {
  execution_id: 'xxx',
  node_id: 'xxx',
  level: 'info',
  message: '正在处理数据...',
  timestamp: '2024-01-01T10:00:00Z'
})
```

## 9. 核心服务类设计

### 9.1 FlowInstanceService

```python
class FlowInstanceService:
    def create_instance(self, name, description=None, template_id=None)
    def get_instance(self, instance_id)
    def update_canvas(self, instance_id, canvas_data)
    def delete_instance(self, instance_id)
    def lock_instance(self, instance_id, execution_id)
    def unlock_instance(self, instance_id)
```

### 9.2 FlowExecutionService

```python
class FlowExecutionService:
    def start_execution(self, instance_id, clear_previous=True)
    def stop_execution(self, execution_id)
    def get_execution_status(self, execution_id)
    def execute_single_node(self, instance_id, node_id, validate_inputs=True)
```

### 9.3 NodeExecutionEngine

```python
class NodeExecutionEngine:
    def execute_node(self, node_id, execution_id, input_data=None)
    def validate_node_inputs(self, node_id, input_data)
    def resolve_node_dependencies(self, node_id, execution_id)
    def get_node_output(self, node_id, execution_id)
```

### 9.4 RedisManager

```python
class RedisManager:
    def __init__(self):
        self.task_queue = redis.Redis(db=0)      # 任务队列
        self.task_status = redis.Redis(db=1)     # 任务状态
        self.variables = redis.Redis(db=2)       # 变量池
        self.locks = redis.Redis(db=3)           # 分布式锁

    def set_execution_status(self, execution_id, status_data)
    def get_execution_status(self, execution_id)
    def set_node_variables(self, execution_id, node_id, output_data)
    def get_node_variables(self, execution_id, node_id)
    def acquire_lock(self, resource_id, execution_id, timeout=300)
    def release_lock(self, resource_id, execution_id)
```

### 9.5 VariableManager

```python
class VariableManager:
    def __init__(self, redis_manager, minio_storage):
        self.redis = redis_manager.variables
        self.storage = minio_storage

    def set_node_param(self, execution_id, node_id, param_name, value, param_type=None):
        # 设置节点参数，自动识别类型并选择存储策略
        pass

    def get_node_param(self, execution_id, node_id, param_name):
        # 获取节点参数，自动从Redis或MinIO加载
        pass

    def set_node_output(self, execution_id, node_id, output_name, value, output_type=None):
        # 设置节点输出
        pass

    def get_node_output(self, execution_id, node_id, output_name):
        # 获取节点输出
        pass

    def set_global_variable(self, execution_id, var_name, value, var_type=None):
        # 设置全局变量
        pass

    def get_global_variable(self, execution_id, var_name):
        # 获取全局变量
        pass

    def detect_data_type(self, value):
        # 自动检测数据类型
        # 返回: basic/dataframe/model/numpy
        pass

    def should_store_in_minio(self, value, data_type):
        # 判断是否需要存储到MinIO
        # 复杂类型(dataframe/model/numpy)存储到MinIO
        pass

    def clear_execution_variables(self, execution_id):
        # 清理执行相关的所有变量
        pass
```

### 9.6 MinIOStorageService

```python
class MinIOStorageService:
    def __init__(self, endpoint, access_key, secret_key, bucket_name="ai-flow-data"):
        self.client = Minio(endpoint, access_key, secret_key)
        self.bucket = bucket_name
        self._ensure_bucket_exists()

    def store_dataframe(self, df, object_name):
        # 存储pandas DataFrame
        # 使用pickle序列化，返回MinIO对象引用
        pass

    def load_dataframe(self, object_name):
        # 加载pandas DataFrame
        pass

    def store_model(self, model, object_name, model_type="sklearn"):
        # 存储机器学习模型
        # 支持sklearn、tensorflow、pytorch等
        pass

    def load_model(self, object_name, model_type="sklearn"):
        # 加载机器学习模型
        pass

    def store_numpy_array(self, array, object_name):
        # 存储numpy数组
        # 使用numpy.save格式
        pass

    def load_numpy_array(self, object_name):
        # 加载numpy数组
        pass

    def store_generic_object(self, obj, object_name):
        # 存储通用Python对象
        # 使用pickle序列化
        pass

    def load_generic_object(self, object_name):
        # 加载通用Python对象
        pass

    def delete_object(self, object_name):
        # 删除对象
        pass

    def generate_object_name(self, execution_id, node_id, param_name, data_type):
        # 生成对象名称
        # 格式: {execution_id}/{node_id}/{param_name}.{extension}
        pass

    def get_object_metadata(self, object_name):
        # 获取对象元数据
        pass
```

## 10. 变量存储策略和数据流管理

### 10.1 数据类型分类和存储策略

**基础类型 (Basic Types)**

-   类型：string, number, boolean, array, object

-   存储位置：Redis

-   存储格式：JSON 序列化

-   适用场景：配置参数、简单数值、小型数组

**DataFrame 类型**

-   类型：pandas.DataFrame

-   存储位置：MinIO

-   存储格式：pickle 序列化

-   Redis 存储：引用路径 + 元数据(shape, columns, dtypes)

-   适用场景：数据表、特征矩阵

**模型类型 (Model Types)**

-   类型：sklearn, tensorflow, pytorch, xgboost 模型

-   存储位置：MinIO

-   存储格式：模型特定格式(joblib, SavedModel, .pth, .model)

-   Redis 存储：引用路径 + 元数据(model_type, version, metrics)

-   适用场景：训练好的机器学习模型

**NumPy 类型**

-   类型：numpy.ndarray, numpy.matrix

-   存储位置：MinIO

-   存储格式：numpy.save (.npy)

-   Redis 存储：引用路径 + 元数据(shape, dtype, size)

-   适用场景：大型数值数组、矩阵运算

### 10.2 存储决策流程

```mermaid
flowchart TD
    A[接收数据] --> B{检测数据类型}
    B -->|基础类型| C[直接存储到Redis]
    B -->|DataFrame| D[存储到MinIO]
    B -->|Model| E[存储到MinIO]
    B -->|NumPy| F[存储到MinIO]

    D --> G[生成MinIO引用]
    E --> G
    F --> G

    G --> H[在Redis存储引用和元数据]
    C --> I[完成存储]
    H --> I
```

### 10.3 数据生命周期管理

**创建阶段**

1. 节点执行产生输出数据
2. VariableManager 检测数据类型
3. 根据类型选择存储策略
4. 生成唯一的对象名称
5. 存储数据并记录引用

**访问阶段**

1. 节点请求输入参数
2. 从 Redis 获取参数信息
3. 判断是否需要从 MinIO 加载
4. 返回完整的数据对象

**清理阶段**

1. 流程执行完成或失败
2. 清理 Redis 中的变量引用
3. 删除 MinIO 中的临时对象
4. 保留重要的模型和结果数据

### 10.4 性能优化策略

**缓存机制**

-   频繁访问的数据保持在内存中

-   使用 LRU 策略管理内存缓存

-   大型数据的懒加载

**并发控制**

-   读写锁保护数据一致性

-   异步存储减少阻塞

-   批量操作提高效率

**存储优化**

-   数据压缩减少存储空间

-   增量存储支持版本管理

-   自动清理过期数据

## 11. 参数连接和依赖管理

### 11.1 参数连接验证

```python
class ParameterConnectionValidator:
    def validate_connection(self, source_node, target_node, source_port, target_port):
        # 验证数据类型兼容性
        # 验证必需参数
        # 验证循环依赖
        pass

    def check_data_type_compatibility(self, source_type, target_type):
        # 数据类型兼容性检查
        pass
```

### 11.2 依赖解析器

```python
class DependencyResolver:
    def get_node_dependencies(self, node_id, instance_id):
        # 获取节点的所有依赖
        pass

    def resolve_execution_order(self, instance_id):
        # 拓扑排序计算执行顺序
        pass

    def check_node_ready(self, node_id, execution_id):
        # 检查节点是否可以执行（所有依赖已完成）
        pass
```

这个技术架构文档为机器学习低代码流程设计器提供了完整的后端设计方案，涵盖了流程实例管理、节点执行、参数连接、实时通信等所
有核心功能。
