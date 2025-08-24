# AI Flow Design 数据库模型说明

本文档介绍了 AI Flow Design 后端的 PostgreSQL 数据库模型结构和使用方法。

## 数据库架构

### 基础模型 (BaseModel)

所有数据表都继承自 `BaseModel`，包含以下公共字段：

-   `id`: 主键，32 位小写 UUID
-   `create_time`: 创建时间
-   `create_by`: 创建人 ID
-   `update_by`: 更新人 ID
-   `update_time`: 更新时间
-   `status`: 状态（1-正常，0-删除，2-禁用）
-   `desc`: 描述信息
-   `order`: 排序字段

### 数据表结构

#### 1. 节点配置类型表 (node_config_types)

存储节点类型的基本信息：

```sql
CREATE TABLE node_config_types (
    id VARCHAR(32) PRIMARY KEY,
    type_name VARCHAR(100) NOT NULL,     -- 类型名称
    type_code VARCHAR(50) UNIQUE NOT NULL, -- 类型编码
    category VARCHAR(50),                -- 类型分类
    icon VARCHAR(100),                   -- 图标
    color VARCHAR(20),                   -- 颜色
    is_enabled VARCHAR(1) DEFAULT '1',   -- 是否启用
    -- 基础字段...
);
```

#### 2. 节点配置表 (node_configs)

存储具体的节点配置信息：

```sql
CREATE TABLE node_configs (
    id VARCHAR(32) PRIMARY KEY,
    config_name VARCHAR(100) NOT NULL,   -- 配置名称
    config_code VARCHAR(50) UNIQUE NOT NULL, -- 配置编码
    type_code VARCHAR(50) REFERENCES node_config_types(type_code), -- 关联类型
    config_data JSON NOT NULL,           -- 节点配置JSON数据
    version VARCHAR(20) DEFAULT '1.0.0', -- 配置版本
    is_default VARCHAR(1) DEFAULT '0',   -- 是否默认配置
    is_enabled VARCHAR(1) DEFAULT '1',   -- 是否启用
    tags TEXT,                           -- 配置标签
    -- 基础字段...
);
```

#### 3. 流程表 (flows)

存储工作流程配置：

```sql
CREATE TABLE flows (
    id VARCHAR(32) PRIMARY KEY,
    flow_name VARCHAR(100) NOT NULL,     -- 流程名称
    flow_code VARCHAR(50) UNIQUE NOT NULL, -- 流程编码
    category VARCHAR(50),                -- 流程分类
    flow_data JSON NOT NULL,             -- 流程配置JSON数据
    version VARCHAR(20) DEFAULT '1.0.0', -- 流程版本
    is_template VARCHAR(1) DEFAULT '0',  -- 是否模板
    is_public VARCHAR(1) DEFAULT '0',    -- 是否公开
    is_enabled VARCHAR(1) DEFAULT '1',   -- 是否启用
    tags TEXT,                           -- 流程标签
    node_count INTEGER DEFAULT 0,       -- 节点数量
    edge_count INTEGER DEFAULT 0,       -- 边数量
    execution_count INTEGER DEFAULT 0,  -- 执行次数
    last_execution_time VARCHAR(50),    -- 最后执行时间
    -- 基础字段...
);
```

#### 4. 数据存储表 (data_storages)

存储各种类型的数据：

```sql
CREATE TABLE data_storages (
    id VARCHAR(32) PRIMARY KEY,
    data_name VARCHAR(100) NOT NULL,     -- 数据名称
    data_code VARCHAR(50) UNIQUE NOT NULL, -- 数据编码
    data_type VARCHAR(50) NOT NULL,      -- 数据类型
    data_subtype VARCHAR(50),            -- 数据子类型
    data_content JSON,                   -- 数据内容JSON
    file_path VARCHAR(500),              -- 文件路径
    file_size BIGINT,                    -- 文件大小
    mime_type VARCHAR(100),              -- MIME类型
    data_source VARCHAR(100),            -- 数据来源
    flow_id VARCHAR(32),                 -- 关联流程ID
    node_id VARCHAR(50),                 -- 关联节点ID
    parent_id VARCHAR(32),               -- 父数据ID
    version VARCHAR(20) DEFAULT '1.0.0', -- 数据版本
    is_temporary VARCHAR(1) DEFAULT '0', -- 是否临时数据
    expire_time VARCHAR(50),             -- 过期时间
    tags TEXT,                           -- 数据标签
    row_count INTEGER,                   -- 数据行数
    column_count INTEGER,                -- 数据列数
    data_summary JSON,                   -- 数据摘要
    -- 基础字段...
);
```

## Flask-Migrate 数据库迁移

本项目使用 Flask-Migrate 进行数据库版本控制和迁移管理。Flask-Migrate 是基于 Alembic 的 Flask 扩展，提供了强大的数据库迁
移功能。

### 迁移命令

#### 1. 初始化迁移环境

```bash
# 使用 Flask CLI
FLASK_APP=app.py flask db init

# 或使用管理脚本
python manage.py db init
```

这将在项目根目录创建 `migrations/` 文件夹，包含迁移环境的配置文件。

#### 2. 创建迁移文件

```bash
# 自动检测模型变化并创建迁移
FLASK_APP=app.py flask db migrate -m "Initial migration"

# 或使用管理脚本
python manage.py db migrate -m "Initial migration"
```

#### 3. 应用迁移

```bash
# 将迁移应用到数据库
FLASK_APP=app.py flask db upgrade

# 或使用管理脚本
python manage.py db upgrade
```

#### 4. 回滚迁移

```bash
# 回滚到上一个版本
FLASK_APP=app.py flask db downgrade

# 或使用管理脚本
python manage.py db downgrade
```

#### 5. 查看迁移历史

```bash
# 查看当前迁移状态
FLASK_APP=app.py flask db current

# 查看迁移历史
FLASK_APP=app.py flask db history
```

### 管理脚本功能

项目提供了 `manage.py` 脚本，包含更多管理功能：

```bash
# 查看所有可用命令
python manage.py --help

# 数据库相关命令
python manage.py db --help

# 初始化基础数据
python manage.py init-data

# 显示模型信息
python manage.py show-models

# 检查数据库状态
python manage.py check-db

# 创建所有表（开发环境）
python manage.py db create-tables

# 删除所有表（危险操作）
python manage.py db drop-tables
```

### 迁移最佳实践

1. **在修改模型前先备份数据库**
2. **仔细检查生成的迁移文件**
3. **在测试环境先验证迁移**
4. **为每个迁移添加有意义的描述**
5. **不要手动编辑已应用的迁移文件**

### 常见迁移场景

#### 添加新字段

```python
# 在模型中添加新字段
class NodeConfig(BaseModel):
    # ... 现有字段
    new_field = db.Column(db.String(100), nullable=True)
```

```bash
# 创建迁移
python manage.py db migrate -m "Add new_field to NodeConfig"

# 应用迁移
python manage.py db upgrade
```

#### 修改字段类型

```python
# 修改字段类型
class Flow(BaseModel):
    # 从 String(50) 改为 String(100)
    flow_code = db.Column(db.String(100), unique=True, nullable=False)
```

```bash
# 创建迁移
python manage.py db migrate -m "Increase flow_code length"

# 应用迁移
python manage.py db upgrade
```

#### 添加索引

```python
# 在模型中添加索引
class DataStorage(BaseModel):
    data_type = db.Column(db.String(50), nullable=False, index=True)
```

```bash
# 创建迁移
python manage.py db migrate -m "Add index to data_type"

# 应用迁移
python manage.py db upgrade
```

### 环境变量配置

确保在 `.env` 文件中正确配置数据库连接：

```env
# 数据库配置
DATABASE_URL=postgresql://username:password@localhost:5432/ai_flow_design

# Flask 配置
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key
```

## 快速开始

### 1. 环境配置

复制环境变量配置文件：

```bash
cp backend/.env.example backend/.env
```

编辑 `.env` 文件，配置数据库连接信息：

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ai_flow_design
DB_USER=postgres
DB_PASSWORD=your_password
```

### 2. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 3. 初始化数据库

```bash
# 初始化数据库和创建默认数据
python init_db.py init

# 检查数据库连接
python init_db.py check

# 查看数据库信息
python init_db.py info

# 重置数据库（谨慎使用）
python init_db.py reset
```

## 使用示例

### 基本使用

```python
from app import init_db, get_db_session
from models.node_config_type import NodeConfigType
from models.node_config import NodeConfig
from models.flow import Flow
from models.data_storage import DataStorage

# 初始化数据库
db = init_db()

# 使用数据库会话
with get_db_session() as session:
    # 查询节点配置类型
    node_types = NodeConfigType.get_enabled_types(session)

    # 根据类型编码获取配置
    csv_configs = NodeConfig.get_by_type_code(session, 'csv_import')

    # 创建新流程
    flow = Flow(
        flow_name='测试流程',
        flow_code='test_flow_001',
        category='data_process',
        flow_data={
            'nodes': [],
            'edges': []
        }
    )
    session.add(flow)
    session.commit()
```

### 创建节点配置

```python
with get_db_session() as session:
    # 创建新的节点配置
    config = NodeConfig(
        config_name='自定义CSV导入',
        config_code='custom_csv_import',
        type_code='csv_import',
        config_data={
            'inputs': [],
            'outputs': [{'name': 'data', 'type': 'dataframe'}],
            'params': {
                'file_path': {'type': 'file', 'required': True},
                'delimiter': {'type': 'string', 'default': ','}
            }
        }
    )
    session.add(config)
    session.commit()
```

### 存储数据

```python
with get_db_session() as session:
    # 存储数据集
    data_storage = DataStorage(
        data_name='用户数据集',
        data_code='user_dataset_001',
        data_type='dataset',
        data_subtype='csv',
        data_content={
            'columns': ['name', 'age', 'city'],
            'sample_data': [['张三', 25, '北京']]
        },
        file_path='/path/to/dataset.csv',
        row_count=1000,
        column_count=3
    )
    session.add(data_storage)
    session.commit()
```

## 数据库维护

### 清理临时数据

```python
with get_db_session() as session:
    # 清理过期的临时数据
    cleaned_count = DataStorage.cleanup_temporary_data(session)
    print(f"清理了 {cleaned_count} 条过期数据")
```

### 备份和恢复

```bash
# 备份数据库
pg_dump -h localhost -U postgres ai_flow_design > backup.sql

# 恢复数据库
psql -h localhost -U postgres ai_flow_design < backup.sql
```

## 注意事项

1. **UUID 格式**: 所有 ID 字段使用 32 位小写 UUID（去除连字符）
2. **JSON 字段**: 使用 PostgreSQL 的 JSON 类型存储复杂数据
3. **软删除**: 使用 `status` 字段实现软删除，0 表示已删除
4. **索引优化**: 已为常用查询字段创建索引
5. **数据完整性**: 使用外键约束保证数据一致性
6. **版本控制**: 支持数据版本管理
7. **权限控制**: 通过 `create_by` 字段实现数据权限控制

## 扩展开发

如需添加新的数据表，请：

1. 继承 `BaseModel` 类
2. 定义表结构和字段
3. 添加必要的索引
4. 实现常用的查询方法
5. 在 `models/__init__.py` 中导入新模型
6. 更新数据库初始化脚本

## 故障排除

### 常见问题

1. **连接失败**: 检查数据库服务是否启动，配置是否正确
2. **权限错误**: 确保数据库用户有足够的权限
3. **编码问题**: 确保数据库使用 UTF-8 编码
4. **性能问题**: 检查索引是否正确创建

### 日志查看

```bash
# 查看应用日志
tail -f backend/app.log

# 查看数据库日志
sudo tail -f /var/log/postgresql/postgresql-*.log
```

## 联系支持

如有问题，请查看项目文档或提交 Issue。
