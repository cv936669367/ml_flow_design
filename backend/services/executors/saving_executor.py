#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
保存节点执行器

处理前端“保存模型/保存标准化器”节点，将对象保存到 MinIO 独立桶（ai_product_files），
并记录产品制品元数据到数据库。
"""

import logging
from typing import Dict, Any, Tuple

from .base_executor import BaseNodeExecutor
from models import ProductArtifact, db


logger = logging.getLogger(__name__)


class SavingExecutor(BaseNodeExecutor):
    """
    保存节点执行器

    支持的节点类型：
    - save_model
    - save_scaler
    """

    PRODUCT_BUCKET = "ai-product-files"

    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        try:
            self.log(f"开始执行保存节点: {self.node_label} ({self.node_type})")

            prepared_input = self.prepare_inputs(input_data)

            if self.node_type == "save_model":
                return self._execute_save_model(prepared_input)
            elif self.node_type == "save_scaler":
                return self._execute_save_scaler(prepared_input)
            else:
                return False, f"不支持的保存类型: {self.node_type}", {}

        except Exception as e:
            error_msg = f"保存节点执行失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    # ========== 保存模型 ==========
    def _execute_save_model(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        model_obj = input_data.get("model")
        if model_obj is None:
            return False, "缺少模型对象输入: model", {}

        code = self.get_config_value("model_code")
        name = self.get_config_value("model_name")
        version = self.get_config_value("model_version")
        is_cover = bool(self.get_config_value("is_cover", False))

        if not code or not name or not version:
            return False, "配置缺失: 需提供 model_code / model_name / model_version", {}

        return self._save_artifact(
            obj=model_obj,
            artifact_type="model",
            code=code,
            name=name,
            version=version,
            is_cover=is_cover,
        )

    # ========== 保存标准化器 ==========
    def _execute_save_scaler(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        scaler_obj = input_data.get("scaler")
        if scaler_obj is None:
            return False, "缺少标准化器对象输入: scaler", {}

        code = self.get_config_value("scaler_code")
        name = self.get_config_value("scaler_name")
        version = self.get_config_value("scaler_version")
        is_cover = bool(self.get_config_value("is_cover", False))

        if not code or not name or not version:
            return (
                False,
                "配置缺失: 需提供 scaler_code / scaler_name / scaler_version",
                {},
            )

        return self._save_artifact(
            obj=scaler_obj,
            artifact_type="scaler",
            code=code,
            name=name,
            version=version,
            is_cover=is_cover,
        )

    # ========== 通用保存逻辑 ==========
    def _save_artifact(
        self,
        *,
        obj: Any,
        artifact_type: str,
        code: str,
        name: str,
        version: str,
        is_cover: bool,
    ) -> Tuple[bool, str, Dict[str, Any]]:
        try:
            # 先查重，避免无效上传
            existing = ProductArtifact.find(
                artifact_type=artifact_type, code=code, version=version
            )

            if existing and not is_cover:
                return (
                    False,
                    "已存在同类型同编码同版本的制品，且未启用覆盖",
                    {
                        "artifact": existing.to_dict(),
                    },
                )

            data_name = f"{code}_{artifact_type}"
            # 保存到 MinIO 独立桶
            minio_ref = self.data_manager.save_data(
                obj, data_name, bucket_name=self.PRODUCT_BUCKET
            )
            self.log(
                f"对象已保存到MinIO: {minio_ref['bucket']}/{minio_ref['object_name']}"
            )

            # 如启用覆盖且存在旧文件，尝试删除旧对象
            if (
                existing
                and is_cover
                and existing.minio_bucket
                and existing.minio_object
            ):
                try:
                    self.data_manager.minio_service.delete_file(
                        existing.minio_bucket, existing.minio_object
                    )
                except Exception:
                    # 删除失败不影响后续更新
                    pass

            # 写入或更新记录
            artifact = (
                existing
                if (existing and is_cover)
                else ProductArtifact(
                    artifact_type=artifact_type,
                    code=code,
                    name=name,
                    version=version,
                )
            )

            framework = minio_ref.get("model_format")
            file_format = minio_ref.get("model_format") or minio_ref.get("data_type")
            size_bytes = int(minio_ref.get("size_bytes") or 0)

            artifact.update_storage_info(
                bucket=minio_ref["bucket"],
                object_name=minio_ref["object_name"],
                size_bytes=size_bytes,
                framework=framework,
                file_format=file_format,
                extra_meta={"model_type": minio_ref.get("model_type")},
            )

            # 统一保存
            try:
                db.session.add(artifact)
                db.session.commit()
            except Exception:
                db.session.rollback()
                raise

            output = {
                "artifact": artifact.to_dict(),
                "minio_ref": minio_ref,
            }

            return True, "保存成功", output

        except Exception as e:
            self.log(f"制品保存失败: {e}", "error")
            return False, f"制品保存失败: {str(e)}", {}
