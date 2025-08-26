import joblib
import tempfile
import redis
from sqlalchemy.orm import Session
from minio_utils import MinIOHandler
from models import Model  # SQLAlchemy ORM模型
from flask import current_app

class ModelStorageService:
    def __init__(self):
        self.minio = MinIOHandler()
        self.redis = redis.Redis(
            host=current_app.config['REDIS_HOST'],
            port=current_app.config['REDIS_PORT'],
            db=0
        )

    def save_model(self, db: Session, model, model_name, framework, task_type, metrics, params):
        """
        保存模型到MinIO，元数据到PostgreSQL，小模型缓存到Redis
        """
        # 1. 生成唯一标识和存储路径
        model_id = f"model_{uuid.uuid4().hex[:8]}"
        minio_path = f"{framework}/{model_id}/{model_name}.{self._get_extension(framework)}"
        
        # 2. 临时保存模型到本地文件（中转用）
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            self._serialize_model(model, framework, tmp.name)
            # 3. 上传到MinIO
            if not self.minio.upload_model(tmp.name, minio_path):
                os.unlink(tmp.name)
                raise Exception("模型上传到MinIO失败")
            os.unlink(tmp.name)  # 清理临时文件
        
        # 4. 获取MinIO版本ID（用于多版本管理）
        # 注：需先开启Bucket版本控制
        object_version = self.minio.client.stat_object(
            self.minio.model_bucket, minio_path
        ).version_id
        
        # 5. 保存元数据到PostgreSQL
        db_model = Model(
            name=model_name,
            framework=framework,
            task_type=task_type,
            minio_object_path=minio_path,
            minio_version_id=object_version,
            metrics=metrics,
            params=params
        )
        db.add(db_model)
        db.commit()
        
        # 6. 小模型缓存到Redis（如<100MB）
        if self._get_model_size(model, framework) < 100 * 1024 * 1024:
            self.redis.setex(
                f"model:{db_model.model_id}",
                86400,  # 24小时过期
                self._serialize_model_for_cache(model, framework)
            )
        
        return db_model.model_id

    def load_model(self, db: Session, model_id):
        """
        加载模型（优先Redis缓存，其次MinIO下载）
        """
        # 1. 尝试从Redis缓存加载
        cached_model = self.redis.get(f"model:{model_id}")
        if cached_model:
            return self._deserialize_model(cached_model, db.query(Model).get(model_id).framework)
        
        # 2. 从数据库获取元数据
        model_meta = db.query(Model).get(model_id)
        if not model_meta:
            raise ValueError(f"模型ID {model_id} 不存在")
        
        # 3. 从MinIO下载模型到临时文件
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            if not self.minio.download_model(model_meta.minio_object_path, tmp.name):
                os.unlink(tmp.name)
                raise Exception("从MinIO下载模型失败")
            # 4. 加载模型
            model = self._deserialize_model(tmp.name, model_meta.framework)
            os.unlink(tmp.name)  # 清理临时文件
        
        # 5. 缓存到Redis（下次加速）
        if self._get_model_size(model, model_meta.framework) < 100 * 1024 * 1024:
            self.redis.setex(
                f"model:{model_id}",
                86400,
                self._serialize_model_for_cache(model, model_meta.framework)
            )
        
        return model

    # 辅助方法：根据框架获取文件后缀
    def _get_extension(self, framework):
        return {
            "sklearn": "joblib",
            "tensorflow": "h5",
            "pytorch": "pt",
            "onnx": "onnx"
        }.get(framework, "bin")

    # 辅助方法：序列化模型到文件
    def _serialize_model(self, model, framework, file_path):
        if framework == "sklearn":
            joblib.dump(model, file_path)
        elif framework == "tensorflow":
            model.save(file_path)
        elif framework == "pytorch":
            torch.save(model.state_dict(), file_path)  # 推荐保存状态字典
        # ... 其他框架

    # 辅助方法：序列化模型到缓存（Redis）
    def _serialize_model_for_cache(self, model, framework):
        if framework == "sklearn":
            return joblib.dumps(model)
        elif framework == "tensorflow":
            return pickle.dumps(model)  # 注意：TF模型pickle可能有兼容性问题
        # ... 其他框架

    # 辅助方法：反序列化模型
    def _deserialize_model(self, data, framework):
        if framework == "sklearn":
            return joblib.load(data)  # data可以是文件路径或字节流
        elif framework == "tensorflow":
            return tf.keras.models.load_model(data)
        # ... 其他框架

    # 辅助方法：估算模型大小（用于缓存判断）
    def _get_model_size(self, model, framework):
        # 简化实现，实际可根据框架特性精确计算
        if framework == "sklearn":
            return len(joblib.dumps(model))
        # ... 其他框架
