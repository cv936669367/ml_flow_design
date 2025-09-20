#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据导入节点执行器

处理各种数据导入节点，包括Excel导入、CSV导入、API导入等。
"""

import io
import pandas as pd
import requests
import logging
from typing import Dict, Any, Tuple
from datetime import datetime
import time
from .base_executor import BaseNodeExecutor
from services.minio_storage_service import MinIOStorageService

logger = logging.getLogger(__name__)


class DataImportExecutor(BaseNodeExecutor):
    """
    数据导入节点执行器

    支持的节点类型：
    - excel_import: Excel文件导入
    - csv_import: CSV文件导入
    - api_import: API数据导入
    - database_import: 数据库导入
    """

    def __init__(
        self,
        node_id: str,
        node_type: str,
        node_label: str,
        config: Dict[str, Any],
        execution_id: str = None,
    ):
        super().__init__(node_id, node_type, node_label, config, execution_id)
        self.minio_service = MinIOStorageService()

    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行数据导入节点

        Args:
            input_data: 输入数据

        Returns:
            (是否成功, 消息, 输出数据)
        """
        try:
            self.log(f"开始执行数据导入节点: {self.node_label} ({self.node_type})")
            # time.sleep(2)
            # 验证输入
            is_valid, errors = self.validate_inputs(input_data)
            if not is_valid:
                return False, f"输入验证失败: {'; '.join(errors)}", {}

            # 根据节点类型执行相应的导入逻辑
            if self.node_type == "excel_import":
                return self._execute_excel_import()
            elif self.node_type == "csv_import":
                return self._execute_csv_import()
            elif self.node_type == "api_import":
                return self._execute_api_import()
            elif self.node_type == "database_import":
                return self._execute_database_import()
            else:
                return False, f"不支持的数据导入类型: {self.node_type}", {}

        except Exception as e:
            error_msg = f"数据导入执行失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_excel_import(self) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行Excel导入
        """
        try:
            # 添加详细的配置调试日志
            self.log(f"=== Excel导入节点开始执行 ===")
            self.log(
                f"节点ID: {self.node_id}, 节点类型: {self.node_type}, 节点标签: {self.node_label}"
            )
            self.log(f"config类型: {type(self.config)}, 内容: {self.config}")

            # 获取配置参数 - 优先从config获取，然后从node_options获取
            bucket = self.get_config_value("bucket", "ai-instance-files")
            object_name = self.get_config_value("object_name")
            file_name = self.get_config_value("file_name")
            sheet_name = self.get_config_value("sheet_name", "Sheet1")

            # 获取可选参数（Excel中行列从1开始，pandas中从0开始，需要减1）
            column_name_row = int(self.get_config_value("column_name_row", 2))
            column_row = int(self.get_config_value("column_row", 1))
            data_start_row = int(self.get_config_value("data_start_row", 3))
            data_start_col = int(self.get_config_value("data_start_col", 2))

            # 检查参数有效性，如果是0则表示错误配置
            if column_name_row == 0:
                self.log("警告: column_name_row不能为0，使用默认值2", "warning")
                column_name_row = 2
            if column_row == 0:
                self.log("警告: column_row不能为0，使用默认值1", "warning")
                column_row = 1
            if data_start_row == 0:
                self.log("警告: data_start_row不能为0，使用默认值3", "warning")
                data_start_row = 3
            if data_start_col == 0:
                self.log("警告: data_start_col不能为0，使用默认值2", "warning")
                data_start_col = 2

            # 转换为pandas索引（减1）
            column_name_row_idx = column_name_row - 1
            column_row_idx = column_row - 1
            data_start_row_idx = data_start_row - 1
            data_start_col_idx = data_start_col - 1

            # 详细记录获取到的参数
            self.log(f"配置参数获取结果:")
            self.log(f"  bucket: {bucket}")
            self.log(f"  object_name: {object_name}")
            self.log(f"  file_name: {file_name}")
            self.log(f"  sheet_name: {sheet_name}")
            self.log(f"  column_name_row: {column_name_row}")
            self.log(f"  column_row: {column_row}")
            self.log(f"  data_start_row: {data_start_row}")
            self.log(f"  data_start_col: {data_start_col}")

            if not object_name:
                self.log("错误: 缺少object_name参数，无法从MinIO读取文件", "error")
                self.log(f"当前config内容: {self.config}")
                return False, "缺少object_name参数", {}

            self.log(f"开始从MinIO读取Excel文件: {bucket}/{object_name}")

            # 从MinIO获取文件
            try:
                self.log(f"正在从MinIO下载文件...")
                file_data = self.minio_service.download_file(bucket, object_name)
                self.log(f"文件下载成功，大小: {len(file_data)} 字节")
                file_stream = io.BytesIO(file_data)
                self.log(f"文件流创建成功")
            except Exception as e:
                self.log(f"从MinIO下载文件失败: {str(e)}", "error")
                raise

            # 读取Excel文件
            try:
                self.log(f"开始读取Excel文件，sheet_name: {sheet_name}")
                # 使用dtype=str避免自动类型转换导致的错误
                df = pd.read_excel(
                    file_stream,
                    sheet_name=sheet_name,
                    header=None,  # 不使用任何行作为header，手动处理
                    dtype=str,  # 将所有列读取为字符串类型，避免类型转换错误
                    na_filter=False,  # 不将空值转换为NaN，保持原始字符串
                )
                self.log(f"Excel文件读取成功，原始数据形状: {df.shape}")
            except Exception as e:
                self.log(f"读取Excel文件失败: {str(e)}", "error")
                raise

            if column_row > 0 and column_row_idx < len(df):
                columns = df.iloc[column_row_idx].tolist()
                self.log(f"读取英文列名行 (第{column_row}行): {columns}")

            if column_name_row > 0 and column_name_row_idx < len(df):
                column_names = df.iloc[column_name_row_idx].tolist()
                self.log(f"读取中文列名行 (第{column_name_row}行): {column_names}")

            df.columns = columns

            # 从数据开始行开始截取数据
            if data_start_row > 0:
                df = df.iloc[data_start_row_idx:]
                self.log(f"从第{data_start_row}行开始截取数据")

            # 处理列范围
            if data_start_col > 1:
                df = df.iloc[:, data_start_col_idx:]

            # 重置索引
            df = df.reset_index(drop=True)

            # 清理数据
            self.log(f"开始清理数据...")
            df = df.dropna(how="all")  # 删除全空行
            df = df.dropna(axis=1, how="all")  # 删除全空列
            self.log(f"数据清理完成，最终数据形状: {df.shape}")
            df_converted = df.copy()
            # 尝试转换为数值类型
            for col in df.columns:
                try:
                    df_converted[col] = pd.to_numeric(df[col], errors="coerce")
                except:
                    pass
            self.log(
                f"Excel文件读取成功: {df_converted.shape[0]}行 × {df_converted.shape[1]}列"
            )
            self.log(f"DataFrame列名: {list(df_converted.columns)}")
            self.log(f"DataFrame数据类型: {df_converted.dtypes}")

            # 准备输出数据
            self.log(f"准备输出数据...")

            output_data = {
                "data": df_converted,
                "columns": columns,  # 英文列名
                "columnNames": column_names,  # 中文列名
                "shape": list(df_converted.shape),
                "dtypes": {
                    col: str(dtype) for col, dtype in df_converted.dtypes.items()
                },
                "source_info": {
                    "bucket": bucket,
                    "object_name": object_name,
                    "file_name": file_name,
                    "sheet_name": sheet_name,
                    "column_row": column_row,
                    "column_name_row": column_name_row,
                    "import_time": datetime.now().isoformat(),
                },
            }
            self.log(f"输出数据准备完成，包含键: {list(output_data.keys())}")

            # 保存输出数据（大型DataFrame会自动存储到MinIO）
            self.log(f"开始保存输出数据到MinIO...")
            saved_output = self.save_outputs(output_data)
            # 输出数据保存完成，已通过日志记录
            self.log(f"输出数据保存完成，保存后的数据键: {list(saved_output.keys())}")

            # 检查DataFrame是否被正确保存到MinIO
            if "data" in saved_output and isinstance(saved_output["data"], dict):
                if (
                    "bucket" in saved_output["data"]
                    and "object_name" in saved_output["data"]
                ):
                    self.log(
                        f"DataFrame已保存到MinIO: {saved_output['data']['bucket']}/{saved_output['data']['object_name']}"
                    )
                else:
                    self.log(f"警告: DataFrame保存格式异常: {saved_output['data']}")
            else:
                self.log(
                    f"警告: DataFrame未被保存到MinIO，类型: {type(saved_output.get('data'))}"
                )

            self.log(f"=== Excel导入节点执行完成 ===")
            return (
                True,
                f"Excel导入成功，共{df.shape[0]}行{df.shape[1]}列数据",
                saved_output,
            )

        except Exception as e:
            error_msg = f"Excel导入失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_csv_import(self) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行CSV导入
        """
        try:
            # 获取配置参数
            bucket = self.get_config_value("bucket", "ai-instance-files")
            object_name = self.get_config_value("object_name")
            file_name = self.get_config_value("file_name")

            # 获取CSV特定参数
            encoding = self.get_config_value("encoding", "utf-8")
            separator = self.get_config_value("separator", ",")
            header_row = self.get_config_value("header_row", 0)

            if not object_name:
                return False, "缺少object_name参数", {}

            self.log(f"开始从MinIO读取CSV文件: {bucket}/{object_name}")

            # 从MinIO获取文件
            file_data = self.minio_service.download_file(bucket, object_name)
            file_stream = io.BytesIO(file_data)

            # 读取CSV文件
            df = pd.read_csv(
                file_stream,
                encoding=encoding,
                sep=separator,
                header=header_row if header_row >= 0 else None,
            )

            # 清理数据
            df = df.dropna(how="all")  # 删除全空行
            df = df.dropna(axis=1, how="all")  # 删除全空列

            self.log(f"CSV文件读取成功: {df.shape[0]}行 × {df.shape[1]}列")

            # 准备输出数据
            output_data = {
                "data": df,
                "columns": list(range(len(df.columns))),  # 列索引
                "columnNames": list(df.columns),  # 实际列名
                "shape": list(df.shape),
                "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
                "source_info": {
                    "bucket": bucket,
                    "object_name": object_name,
                    "file_name": file_name,
                    "encoding": encoding,
                    "separator": separator,
                    "import_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return (
                True,
                f"CSV导入成功，共{df.shape[0]}行{df.shape[1]}列数据",
                saved_output,
            )

        except Exception as e:
            error_msg = f"CSV导入失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_api_import(self) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行API导入
        """
        try:
            # 获取配置参数
            api_url = self.get_config_value("api_url")
            method = self.get_config_value("method", "GET")
            headers = self.get_config_value("headers", {})
            params = self.get_config_value("params", {})
            data_path = self.get_config_value("data_path", "")

            if not api_url:
                return False, "缺少api_url参数", {}

            self.log(f"开始从API获取数据: {api_url}")

            # 发送API请求
            if method.upper() == "GET":
                response = requests.get(
                    api_url, headers=headers, params=params, timeout=30
                )
            elif method.upper() == "POST":
                response = requests.post(
                    api_url, headers=headers, json=params, timeout=30
                )
            else:
                return False, f"不支持的HTTP方法: {method}", {}

            response.raise_for_status()

            # 解析响应数据
            if response.headers.get("content-type", "").startswith("application/json"):
                json_data = response.json()

                # 如果指定了数据路径，提取特定数据
                if data_path:
                    for key in data_path.split("."):
                        if key in json_data:
                            json_data = json_data[key]
                        else:
                            return False, f"数据路径不存在: {data_path}", {}

                # 尝试转换为DataFrame
                if isinstance(json_data, list):
                    df = pd.DataFrame(json_data)
                elif isinstance(json_data, dict):
                    df = pd.DataFrame([json_data])
                else:
                    return False, "API返回的数据格式不支持转换为DataFrame", {}

            else:
                # 非JSON数据，尝试作为CSV解析
                from io import StringIO

                df = pd.read_csv(StringIO(response.text))

            self.log(f"API数据获取成功: {df.shape[0]}行 × {df.shape[1]}列")

            # 准备输出数据
            output_data = {
                "data": df,
                "columns": list(df.columns),
                "columnNames": list(df.columns),
                "shape": list(df.shape),
                "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
                "source_info": {
                    "api_url": api_url,
                    "method": method,
                    "data_path": data_path,
                    "import_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return (
                True,
                f"API导入成功，共{df.shape[0]}行{df.shape[1]}列数据",
                saved_output,
            )

        except Exception as e:
            error_msg = f"API导入失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}

    def _execute_database_import(self) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行数据库导入
        """
        try:
            # 获取配置参数
            connection_string = self.get_config_value("connection_string")
            query = self.get_config_value("query")
            table_name = self.get_config_value("table_name")

            if not connection_string:
                return False, "缺少connection_string参数", {}

            if not query and not table_name:
                return False, "必须提供query或table_name参数", {}

            self.log(f"开始从数据库导入数据")

            # 构建查询语句
            if not query:
                query = f"SELECT * FROM {table_name}"

            # 连接数据库并执行查询
            import sqlalchemy

            engine = sqlalchemy.create_engine(connection_string)
            df = pd.read_sql(query, engine)

            self.log(f"数据库导入成功: {df.shape[0]}行 × {df.shape[1]}列")

            # 准备输出数据
            output_data = {
                "data": df,
                "columns": list(df.columns),
                "columnNames": list(df.columns),
                "shape": list(df.shape),
                "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
                "source_info": {
                    "connection_string": connection_string.replace(
                        connection_string.split("@")[0], "***"
                    ),  # 隐藏密码
                    "query": query,
                    "table_name": table_name,
                    "import_time": datetime.now().isoformat(),
                },
            }

            # 保存输出数据
            saved_output = self.save_outputs(output_data)

            return (
                True,
                f"数据库导入成功，共{df.shape[0]}行{df.shape[1]}列数据",
                saved_output,
            )

        except Exception as e:
            error_msg = f"数据库导入失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}
