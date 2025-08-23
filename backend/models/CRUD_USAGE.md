# BaseModel CRUD 使用说明

本文档说明如何使用 BaseModel 类中封装的增删改查（CRUD）操作方法。

## 实例方法

### 1. save() - 保存实例
```python
# 创建新实例并保存
node_config = NodeConfig(name="测试配置", code="test_config")
node_config.save()

# 修改现有实例并保存
node_config.name = "修改后的配置"
node_config.save()
```

### 2. delete() - 软删除
```python
# 软删除（设置status为0）
node_config.delete()
```

### 3. hard_delete() - 物理删除
```python
# 物理删除
node_config.hard_delete()
```

### 4. refresh() - 刷新实例
```python
# 从数据库重新加载数据
node_config.refresh()
```

### 5. clone() - 克隆实例
```python
# 克隆现有实例
new_config = node_config.clone(name="新配置名称")
new_config.save()
```

## 类方法

### 1. create() - 创建记录
```python
# 创建新记录
node_config = NodeConfig.create(
    name="新配置",
    code="new_config",
    desc="这是一个新配置"
)
```

### 2. 查询方法

#### get_by_id() - 根据ID获取
```python
node_config = NodeConfig.get_by_id("your_id_here")
```

#### get_by_ids() - 批量获取
```python
configs = NodeConfig.get_by_ids(["id1", "id2", "id3"])
```

#### get_all() - 获取所有记录
```python
# 获取所有正常状态的记录
all_configs = NodeConfig.get_all()

# 获取所有记录（包括已删除）
all_configs = NodeConfig.get_all(status=None)
```

#### get_list() - 分页查询
```python
# 基本分页
result = NodeConfig.get_list(page=1, per_page=10)
print(f"总数: {result['total']}")
print(f"当前页: {result['page']}")
for item in result['items']:
    print(item.name)

# 带过滤条件的分页
result = NodeConfig.get_list(
    page=1, 
    per_page=10, 
    status=1,
    name="特定名称"
)
```

### 3. 统计和检查

#### count() - 统计数量
```python
# 统计所有记录
total = NodeConfig.count()

# 带条件统计
active_count = NodeConfig.count(status=1)
```

#### exists() - 检查存在
```python
if NodeConfig.exists("your_id_here"):
    print("记录存在")
```

### 4. 批量操作

#### bulk_create() - 批量创建
```python
data_list = [
    {"name": "配置1", "code": "config1"},
    {"name": "配置2", "code": "config2"},
    {"name": "配置3", "code": "config3"}
]
configs = NodeConfig.bulk_create(data_list)
```

#### bulk_update() - 批量更新
```python
update_data = [
    {"id": "id1", "name": "更新后的名称1"},
    {"id": "id2", "name": "更新后的名称2"}
]
updated_count = NodeConfig.bulk_update(update_data)
```

### 5. 删除操作

#### delete_by_id() - 软删除单个
```python
success = NodeConfig.delete_by_id("your_id_here")
```

#### delete_by_ids() - 批量软删除
```python
deleted_count = NodeConfig.delete_by_ids(["id1", "id2", "id3"])
```

#### hard_delete_by_id() - 物理删除
```python
success = NodeConfig.hard_delete_by_id("your_id_here")
```

## 查询辅助方法

### filter_by() - 条件过滤
```python
# 链式查询
configs = NodeConfig.filter_by(status=1, name="特定名称").all()

# 继续添加条件
query = NodeConfig.filter_by(status=1)
configs = query.filter(NodeConfig.create_time > datetime(2023, 1, 1)).all()
```

### order_by() - 排序
```python
# 字符串排序
configs = NodeConfig.order_by('name').all()
configs = NodeConfig.order_by('-create_time').all()  # 降序

# SQLAlchemy表达式排序
configs = NodeConfig.order_by(NodeConfig.create_time.desc()).all()

# 多字段排序
configs = NodeConfig.order_by('order', '-create_time').all()
```

## 便捷查询方法

### find() - 查找单个记录
```python
config = NodeConfig.find(code="specific_code")
```

### find_all() - 查找所有匹配记录
```python
configs = NodeConfig.find_all(status=1)
```

### get_or_create() - 获取或创建
```python
# 如果存在则返回，不存在则创建
config, created = NodeConfig.get_or_create(
    code="unique_code",
    defaults={"name": "默认名称", "desc": "默认描述"}
)

if created:
    print("创建了新记录")
else:
    print("返回了现有记录")
```

## 组合使用示例

```python
# 复杂查询示例
result = NodeConfig.filter_by(status=1) \
    .filter(NodeConfig.name.like('%配置%')) \
    .order_by('-create_time') \
    .limit(10) \
    .all()

# 分页查询带排序
result = NodeConfig.get_list(
    page=1,
    per_page=20,
    status=1,
    name="特定配置"
)

# 批量操作示例
# 1. 批量创建
configs = NodeConfig.bulk_create([
    {"name": "配置A", "code": "config_a"},
    {"name": "配置B", "code": "config_b"}
])

# 2. 批量更新
NodeConfig.bulk_update([
    {"id": configs[0].id, "desc": "更新描述A"},
    {"id": configs[1].id, "desc": "更新描述B"}
])

# 3. 批量删除
NodeConfig.delete_by_ids([config.id for config in configs])
```

## 错误处理

所有数据库操作都包含事务管理和错误处理：

```python
try:
    config = NodeConfig.create(name="测试", code="test")
    print(f"创建成功: {config.id}")
except Exception as e:
    print(f"创建失败: {e}")
    # 事务会自动回滚
```

## 注意事项

1. **软删除**: 默认的删除操作是软删除（设置status=0），记录仍保留在数据库中
2. **状态过滤**: 大部分查询方法默认只返回status=1的记录
3. **事务管理**: 所有写操作都包含事务管理，出错时自动回滚
4. **分页结果**: get_list()返回包含分页信息的字典，不是直接的记录列表
5. **链式查询**: filter_by()和order_by()返回查询对象，可以继续链式调用