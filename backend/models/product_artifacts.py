#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
产品制品表（模型与标准化器）

用于存储训练产出的模型与标准化器元数据，以及对应的 MinIO 存储信息。
"""

from sqlalchemy import Column, String, Integer, Text, Index, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from .base import BaseModel


class ProductArtifact(BaseModel):
    """
    产品制品表

    统一记录模型与标准化器：
    - artifact_type: model 或 scaler
    - 业务编码/名称/版本
    - MinIO 存储桶与对象路径
    - 附加元数据（如框架、文件格式、大小等）
    """

    __tablename__ = "product_artifacts"

    # 制品类型：model / scaler
    artifact_type = Column(String(20), nullable=False, comment="制品类型：model / scaler")

    # 业务编码/名称/版本
    code = Column(String(100), nullable=False, comment="制品编码")
    name = Column(String(100), nullable=False, comment="制品名称")
    version = Column(String(50), nullable=False, comment="制品版本")

    # 框架与文件格式（如 sklearn/tensorflow/torch，pkl/h5/pth等）
    framework = Column(String(50), nullable=True, comment="框架类型")
    file_format = Column(String(30), nullable=True, comment="文件格式")

    # MinIO存储信息
    minio_bucket = Column(String(100), nullable=False, comment="MinIO存储桶名称")
    minio_object = Column(String(255), nullable=False, comment="MinIO对象路径")
    presigned_url = Column(Text, nullable=True, comment="预签名下载URL（可选）")

    # 大小/校验与附加元数据
    size_bytes = Column(Integer, nullable=True, default=0, comment="文件大小（字节）")
    checksum = Column(String(64), nullable=True, comment="校验值（可选）")
    extra_meta = Column(JSONB, nullable=True, default={}, comment="附加元数据")

    __table_args__ = (
        # 唯一约束：同类型 + 编码 + 版本 不重复
        UniqueConstraint("artifact_type", "code", "version", name="uq_artifact_type_code_version"),
        # 常用查询索引
        Index("idx_product_artifacts_code", "code"),
        Index("idx_product_artifacts_version", "version"),
        Index("idx_product_artifacts_type", "artifact_type"),
        Index("idx_product_artifacts_bucket_object", "minio_bucket", "minio_object"),
    )

    def to_dict(self):
        result = super().to_dict()
        # JSONB 字段确保为字典
        result["extra_meta"] = self.extra_meta or {}
        return result

    def update_storage_info(
        self,
        *,
        bucket: str,
        object_name: str,
        size_bytes: int = None,
        framework: str = None,
        file_format: str = None,
        presigned_url: str = None,
        extra_meta: dict = None,
    ):
        self.minio_bucket = bucket
        self.minio_object = object_name
        if size_bytes is not None:
            self.size_bytes = size_bytes
        if framework is not None:
            self.framework = framework
        if file_format is not None:
            self.file_format = file_format
        if presigned_url is not None:
            self.presigned_url = presigned_url
        if extra_meta:
            self.extra_meta = (self.extra_meta or {})
            self.extra_meta.update(extra_meta)

