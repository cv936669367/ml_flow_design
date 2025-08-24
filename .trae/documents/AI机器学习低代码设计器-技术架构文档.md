# AI机器学习低代码设计器 - 技术架构文档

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
    F --> H[任务队列 Redis DB0]
    F --> I[任务状态 Redis DB1]
    F --> J[流程变量池 Redis DB2]
    F --> K[分布式锁 Redis DB3]
    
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
    end
    
    subgraph "Redis数据库分区"
        H
        I
        J
        K
    end
```

## 2. 技术描述

- 前端: Vue.js 3 + Element Plus + VueFlow
- 后端: Python Flask + Flask-SocketIO + Celery
- 数据库: PostgreSQL 14+
- 缓存: Redis 6+ (多数据库分区)
- WebSocket: Flask-SocketIO
- 任务队列: Celery + Redis

## 3. 路由定义

| 路由 | 方法 | 用途 |
|------|------|------|
| /api/flow-instances | GET | 获取流程实例列表 |
| /api/flow-instances | POST | 创建新的流程实例 |
| /api/flow-instances/{id} | GET | 获取指定流程实例详情 |
| /api/flow-instances/{id} | PUT | 更新流程实例(保存节点位置等) |
| /api/flow-instances/{id} | DELETE | 删除流程实例 |
| /api/flow-instances/{id}/execute | POST | 执行整个流程 |
| /api/flow-instances/{id}/nodes/{nodeId}/execute | POST | 执行单个节点 |
| /api/flow-instances/{id}/status | GET | 获取流程执行状态 |
| /api/flow-instances/{id}/logs | GET | 获取流程执行日志 |
| /api/flow-instances/{id}/variables | GET | 获取流程变量 |
| /api/flow-instances/{id}/stop | POST | 停止流程执行 |
| /api/node-types | GET | 获取可用节点类型 |
| /api/node-types/{type}/schema | GET | 获取节点参数模式 |

## 4. API定义

### 4.1 核心API

**流程实例管理**
```
POST /api/flow-instances
```

请求:
| 参数名 | 参数类型 | 是否必需 | 描述 |
|--------|----------|----------|------|
| name | string | true | 流程实例名称 |
| description | string | false | 流程描述 |
| template_id | string | false | 基于模板创建 |

响应:
| 参数名 | 参数类型 | 描述 |
|--------|----------|------|
| instance_id | string | 流程实例ID |
| name | string | 流程实例名称 |
| status | string | 流程状态 |
| created_at | string | 创建时间 |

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
| 参数名 | 参数类型 | 是否必需 | 描述 |
|--------|----------|----------|------|
| clear_previous | boolean | false | 是否清空之前的执行结果 |

响应:
| 参数名 | 参数类型 | 描述 |
|--------|----------|------|
| execution_id | string | 执行ID |
| status | string | 执行状态 |

**节点执行**
```
POST /api/flow-instances/{id}/nodes/{nodeId}/execute
```

请求:
| 参数名 | 参数类型 | 是否必需 | 描述 |
|--------|----------|----------|------|
| parameters | object | false | 节点参数覆盖 |
| validate_inputs | boolean | false | 是否验证输入约束 |

响应:
| 参数名 | 参数类型 | 描述 |
|--------|----------|------|
| node_id | string | 节点ID |
| status | string | 执行状态 |
| output | object | 节点输出 |
| logs | array | 执行日志 |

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
    
    C --> K[WebSocket事件处理]
    K --> L[实时通信]
    
    C --> M[节点执行引擎]
    M --> N[参数解析器]
    M --> O[依赖管理器]
    M --> P[执行调度器]
    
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
    end
    
    subgraph "数据层"
        D
        E
        F
    end
```

## 6. 数据模型

### 6.1 数据模型定义

```mermaid
erDiagram
    FLOW_INSTANCES ||--o{ FLOW_NODES : contains
    FLOW_INSTANCES ||--o{ FLOW_EDGES : contains
    FLOW_INSTANCES ||--o{ FLOW_EXECUTIONS : has
    FLOW_EXECUTIONS ||--o{ NODE_EXECUTIONS : contains
    FLOW_NODES ||--o{ NODE_EXECUTIONS : executes
    NODE_TYPES ||--o{ FLOW_NODES : defines
    
    FLOW_INSTANCES {
        string id PK
        string name
        string description
        json canvas_data
        string status
        datetime created_at
        datetime updated_at
        boolean is_locked
    }
    
    FLOW_NODES {
        string id PK
        string instance_id FK
        string node_type
        string label
        json position
        json parameters
        json input_schema
        json output_schema
        datetime created_at
    }
    
    FLOW_EDGES {
        string id PK
        string instance_id FK
        string source_node_id
        string target_node_id
        string source_port
        string target_port
        string data_type
        boolean is_required
        datetime created_at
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
    canvas_data JSONB NOT NULL DEFAULT '{}',
    status VARCHAR(20) DEFAULT 'draft' CHECK (status IN ('draft', 'running', 'completed', 'error', 'stopped')),
    is_locked BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_flow_instances_status ON flow_instances(status);
CREATE INDEX idx_flow_instances_created_at ON flow_instances(created_at DESC);
```

**流程节点表 (flow_nodes)**
```sql
CREATE TABLE flow_nodes (
    id VARCHAR(32) PRIMARY KEY DEFAULT replace(gen_random_uuid()::text, '-', ''),
    instance_id VARCHAR(32) NOT NULL REFERENCES flow_instances(id) ON DELETE CASCADE,
    node_type VARCHAR(50) NOT NULL,
    label VARCHAR(100) NOT NULL,
    position JSONB NOT NULL DEFAULT '{"x": 0, "y": 0}',
    parameters JSONB NOT NULL DEFAULT '{}',
    input_schema JSONB NOT NULL DEFAULT '{}',
    output_schema JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_flow_nodes_instance_id ON flow_nodes(instance_id);
CREATE INDEX idx_flow_nodes_type ON flow_nodes(node_type);
```

**流程连线表 (flow_edges)**
```sql
CREATE TABLE flow_edges (
    id VARCHAR(32) PRIMARY KEY DEFAULT replace(gen_random_uuid()::text, '-', ''),
    instance_id VARCHAR(32) NOT NULL REFERENCES flow_instances(id) ON DELETE CASCADE,
    source_node_id VARCHAR(32) NOT NULL REFERENCES flow_nodes(id) ON DELETE CASCADE,
    target_node_id VARCHAR(32) NOT NULL REFERENCES flow_nodes(id) ON DELETE CASCADE,
    source_port VARCHAR(50) NOT NULL,
    target_port VARCHAR(50) NOT NULL,
    data_type VARCHAR(50) NOT NULL,
    is_required BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_flow_edges_instance_id ON flow_edges(instance_id);
CREATE INDEX idx_flow_edges_source ON flow_edges(source_node_id);
CREATE INDEX idx_flow_edges_target ON flow_edges(target_node_id);
```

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
    node_id VARCHAR(32) NOT NULL REFERENCES flow_nodes(id) ON DELETE CASCADE,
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
CREATE INDEX idx_node_executions_node_id ON node_executions(node_id);
CREATE INDEX idx_node_executions_status ON node_executions(status);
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

## 7. Redis数据结构设计

### 7.1 数据库分区
- **DB 0**: 任务队列 (Celery)
- **DB 1**: 任务状态缓存
- **DB 2**: 流程变量池
- **DB 3**: 分布式锁

### 7.2 Redis键设计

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
flow:variables:{execution_id} -> hash
  - node:{node_id}:output -> json
  - global:{var_name} -> value

flow:cache:{execution_id}:{node_id} -> json
  - 节点执行结果缓存
```

**分布式锁 (DB 3)**
```
lock:flow:{instance_id} -> string (execution_id)
lock:node:{node_id} -> string (execution_id)
```

## 8. WebSocket事件设计

### 8.1 客户端订阅事件
```javascript
// 订阅流程执行状态
socket.emit('subscribe_flow', {instance_id: 'xxx'})

// 订阅节点执行状态
socket.emit('subscribe_node', {node_id: 'xxx'})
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

## 10. 参数连接和依赖管理

### 10.1 参数连接验证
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

### 10.2 依赖解析器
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

这个技术架构文档为AI机器学习低代码设计器提供了完整的后端设计方案，涵盖了流程实例管理、节点执行、参数连接、实时通信等所有核心功能。