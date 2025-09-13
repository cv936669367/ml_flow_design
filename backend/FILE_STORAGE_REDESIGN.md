# 文件存储系统重新设计

## 概述

基于前端 `uploadApi.js` 的设计，重新设计了后端的文件存储系统，支持自定义bucket和文件路径，提供更灵活的文件管理功能。

## 主要改进

### 1. MinIO服务层 (`services/minio_service.py`)

#### 新增方法：

- **`upload_file_to_bucket(file_data, bucket_name, object_name, content_type=None)`**
  - 支持上传文件到指定bucket和路径
  - 自动创建不存在的bucket
  - 支持自定义文件路径，不再强制使用时间戳前缀

- **`get_presigned_url_for_bucket(bucket_name, object_name, expires=timedelta(hours=1))`**
  - 获取指定bucket中文件的预签名下载URL
  - 支持自定义过期时间

- **`get_file_info_from_bucket(bucket_name, object_name)`**
  - 获取指定bucket中文件的详细信息
  - 返回文件大小、修改时间、内容类型等

- **`file_exists_in_bucket(bucket_name, object_name)`**
  - 检查指定bucket中文件是否存在
  - 用于文件操作前的验证

### 2. 路由层 (`routes/file_storage.py`)

#### 新增API接口：

- **`POST /api/file-storage/upload`**
  - 接收参数：`file`（文件）、`bucket`（bucket名称）、`path`（文件路径）
  - 支持自定义bucket和文件路径
  - 返回完整的文件路径信息

- **`GET /api/file-storage/download/<bucket>/<path:object_name>`**
  - 获取文件的预签名下载URL
  - 支持任意bucket和文件路径

- **`GET /api/file-storage/info/<bucket>/<path:object_name>`**
  - 获取文件的详细信息
  - 包含文件大小、修改时间、内容类型等

- **`DELETE /api/file-storage/delete`**
  - 删除指定bucket中的文件
  - 接收JSON参数：`bucket`和`path`

## API使用示例

### 1. 文件上传

```javascript
// 前端调用
const result = await uploadFileToMinio(file, 'my-bucket', 'uploads/documents');
```

```bash
# curl 示例
curl -X POST http://localhost:5000/api/file-storage/upload \
  -F "file=@test.txt" \
  -F "bucket=my-bucket" \
  -F "path=uploads/documents"
```

### 2. 获取下载URL

```bash
curl http://localhost:5000/api/file-storage/download/my-bucket/uploads/documents/test.txt
```

### 3. 获取文件信息

```bash
curl http://localhost:5000/api/file-storage/info/my-bucket/uploads/documents/test.txt
```

### 4. 删除文件

```bash
curl -X DELETE http://localhost:5000/api/file-storage/delete \
  -H "Content-Type: application/json" \
  -d '{"bucket":"my-bucket","path":"uploads/documents/test.txt"}'
```

## 响应格式

### 上传成功响应

```json
{
  "success": true,
  "data": {
    "message": "文件上传成功",
    "filePath": "my-bucket/uploads/documents/test.txt",
    "bucket": "my-bucket",
    "objectName": "uploads/documents/test.txt",
    "originalName": "test.txt",
    "size": 1024,
    "contentType": "text/plain"
  }
}
```

### 下载URL响应

```json
{
  "success": true,
  "data": {
    "downloadUrl": "https://minio.example.com/my-bucket/uploads/documents/test.txt?X-Amz-Algorithm=...",
    "bucket": "my-bucket",
    "objectName": "uploads/documents/test.txt",
    "expiresIn": "1 hour"
  }
}
```

## 兼容性

- ✅ 与现有前端 `uploadApi.js` 完全兼容
- ✅ 保留原有的临时/正式bucket功能
- ✅ 支持原有的文件验证和安全检查
- ✅ 维持原有的错误处理机制

## 安全特性

- 文件类型验证（支持 xls, xlsx, csv, json）
- 文件大小限制（最大200MB）
- 文件名安全化处理
- 预签名URL有效期控制
- 完整的错误处理和日志记录

## 测试

提供了测试脚本 `test_file_upload.py` 用于验证API功能：

```bash
python3 test_file_upload.py
```

## 部署注意事项

1. 确保MinIO服务正常运行
2. 检查MinIO配置文件中的连接参数
3. 确保应用有创建bucket的权限
4. 验证网络连接和防火墙设置