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
    - db_import: 数据库导入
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
            elif self.node_type == "db_import":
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
            time_col = int(self.get_config_value("time_col", 0))
            print(
                column_row,
                column_name_row,
                "column_row,column_name_row123123",
            )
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
            print(
                column_row_idx,
                column_name_row_idx,
                "column_row_idx,column_name_row_idx",
            )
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
            print(
                columns,
                column_names,
                column_row_idx,
                column_name_row_idx,
                "columns,column_names",
            )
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
            self.log(f"DataFrame数据类型123123: {df.dtypes}")
            df_converted = df.copy()

            # 如果配置了时间列，则优先将该列解析为datetime
            time_col_idx = time_col - 1 if time_col > 0 else None
            time_col_name = None
            if time_col_idx is not None and 0 <= time_col_idx < len(
                df_converted.columns
            ):
                time_col_name = df_converted.columns[time_col_idx]
                self.log(f"检测到时间列配置: 索引{time_col} -> 列名 {time_col_name}")
                raw_series = df[time_col_name]
                parsed_dt = pd.to_datetime(
                    raw_series, errors="coerce", infer_datetime_format=True
                )
                if parsed_dt.isna().sum() == len(parsed_dt):
                    # 尝试Excel序列日期（从1899-12-30开始）
                    ser_num = pd.to_numeric(raw_series, errors="coerce")
                    parsed_dt = pd.to_datetime(
                        ser_num, unit="d", origin="1899-12-30", errors="coerce"
                    )
                df_converted[time_col_name] = parsed_dt
                self.log(f"时间列解析完成，无法解析行数: {int(parsed_dt.isna().sum())}")

            # 其他列尝试转换为数值类型（跳过时间列）
            for col in df.columns:
                if time_col_name is not None and col == time_col_name:
                    continue
                try:
                    df_converted[col] = pd.to_numeric(df[col], errors="coerce")
                except Exception as _:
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
        执行数据库导入（支持异步上传的 JDBC JAR，从 MinIO 下载到临时目录后使用 jaydebeapi 连接）
        """
        # 基本配置参数
        bucket = self.get_config_value("bucket", "ai-instance-files")
        object_name = self.get_config_value(
            "object_name"
        )  # 主驱动JAR 在 MinIO 的对象名
        file_name = self.get_config_value("file_name")  # 前端展示的文件名
        username = self.get_config_value("username")
        password = self.get_config_value("password")
        driver_class = self.get_config_value("driver_class")
        connection_string = self.get_config_value("connection_string")  # JDBC URL
        query = self.get_config_value("query")

        # 校验必填参数
        if not connection_string:
            return False, "缺少connection_string参数", {}
        if not driver_class:
            return False, "缺少driver_class参数", {}
        if not object_name:
            return False, "缺少object_name参数，用于从MinIO获取JAR", {}
        if not query:
            return False, "必须提供query参数", {}

        # 构建查询语句
        if not query:
            query = f"SELECT 1"

        self.log("开始执行数据库导入（JDBC）")
        self.log(f"MinIO获取JAR: bucket={bucket}, object_name={object_name}")

        import tempfile
        import os

        tmp_jar_paths = []
        df = None

        # 下载主JAR
        file_data = self.minio_service.download_file(bucket, object_name)
        self.log(f"JAR文件下载成功，大小: {len(file_data)} 字节")
        fd, main_jar_path = tempfile.mkstemp(suffix=".jar")
        with os.fdopen(fd, "wb") as f:
            f.write(file_data)

        # 使用 URLClassLoader 直接连接并查询
        self.log("开始尝试数据库连接...")
        # 构建JAR路径列表
        jar_paths = [main_jar_path]

        # 自动加载项目内预置的 fastjson (用于解决 TDengine 驱动依赖)
        import os

        project_root = os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        )
        fastjson_path = os.path.join(
            project_root, "backend", "lib", "fastjson-1.2.83.jar"
        )
        if os.path.exists(fastjson_path):
            self.log(f"自动加载依赖库: {fastjson_path}")
            jar_paths.append(fastjson_path)

        if tmp_jar_paths and len(tmp_jar_paths) > 1:  # 额外的JAR文件（排除主JAR）
            jar_paths.extend(tmp_jar_paths[1:])
        self.log(f"JAR路径: {jar_paths}")
        self.log(f"驱动类: {driver_class}")
        self.log(f"连接字符串: {connection_string}")
        self.log(f"用户名: {username}")

        import jpype

        if not jpype.isJVMStarted():
            # 开启自动将 Java String 转换为 Python str，避免后续序列化问题
            # 添加 /usr/local/lib 到 java.library.path 以支持 TDengine 等原生库
            try:
                jvm_path = jpype.getDefaultJVMPath()
            except Exception:
                jvm_path = None

            # 基础参数
            jvm_args = ["-Djava.library.path=/usr/local/lib"]

            # 如果能找到JVM路径则显式指定，否则让jpype自动查找
            if jvm_path:
                jpype.startJVM(jvm_path, *jvm_args, convertStrings=True)
            else:
                jpype.startJVM(*jvm_args, convertStrings=True)
        URL = jpype.JClass("java.net.URL")
        File = jpype.JClass("java.io.File")
        URLClassLoader = jpype.JClass("java.net.URLClassLoader")
        Thread = jpype.JClass("java.lang.Thread")
        Class = jpype.JClass("java.lang.Class")
        Properties = jpype.JClass("java.util.Properties")

        # 以主JAR + 额外JAR 创建新的上下文类加载器
        urls = [File(p).toURI().toURL() for p in jar_paths]
        urls_arr = jpype.JArray(URL)(urls)
        parent = Thread.currentThread().getContextClassLoader()
        new_loader = URLClassLoader.newInstance(urls_arr, parent)
        Thread.currentThread().setContextClassLoader(new_loader)
        self.log("使用URLClassLoader加载所有JAR并设置为上下文加载器")

        # 加载驱动类并创建实例
        drv_class = Class.forName(driver_class, True, new_loader)
        drv = drv_class.newInstance()

        # 构建连接属性
        info = Properties()
        if username is not None:
            info.setProperty("user", str(username))
            # OSIsoft/部分驱动使用不同的键名
            info.setProperty("User ID", str(username))
            info.setProperty("UID", str(username))
        if password is not None:
            info.setProperty("password", str(password))
            info.setProperty("Password", str(password))
        # 额外属性（来自配置）
        extra_props = (
            self.get_config_value("jdbc_properties")
            or self.get_config_value("properties")
            or {}
        )
        if isinstance(extra_props, dict):
            for k, v in extra_props.items():
                try:
                    info.setProperty(str(k), str(v))
                except Exception:
                    pass
        # 打印连接属性明细（屏蔽密码）
        try:
            names = list(info.stringPropertyNames())
            pairs = []
            for k in names:
                v = info.getProperty(k)
                v_repr = "***" if str(k).lower().startswith("pass") else str(v)
                pairs.append(f"{k}={v_repr}")
            if pairs:
                self.log("连接属性明细: " + "; ".join(pairs))
        except Exception:
            pass

        conn_url = connection_string

        # 直接调用驱动connect（不依赖DriverManager注册）
        jconn = drv.connect(conn_url, info)
        if jconn is None:
            raise Exception("驱动不接受该URL或属性，连接失败")
        self.log("✅ URLClassLoader直接驱动连接成功! 开始执行查询")

        # 直接使用JDBC Statement执行查询并转换为DataFrame
        stmt = jconn.createStatement()
        rs = stmt.executeQuery(query)
        md = rs.getMetaData()
        col_count = md.getColumnCount()
        columns = [str(md.getColumnName(i)) for i in range(1, col_count + 1)]

        # 将 JDBC 值转换为 Python 原生类型，避免 Arrow 序列化报错
        def _to_py(v):
            try:
                if v is None:
                    return None
                # jpype Java对象：通过 javaClass 判断类型
                if hasattr(v, "javaClass"):
                    jname = v.javaClass().getName()
                    if jname == "java.lang.String":
                        return str(v)
                    if jname in ("java.lang.Integer", "java.lang.Long"):
                        try:
                            return int(v)
                        except Exception:
                            return int(str(v))
                    if jname in ("java.lang.Double", "java.lang.Float"):
                        try:
                            return float(v)
                        except Exception:
                            return float(str(v))
                    if jname in ("java.math.BigDecimal",):
                        # 保守转换为字符串或浮点，避免 Arrow 识别失败
                        try:
                            return float(str(v))
                        except Exception:
                            return str(v)
                    if jname in (
                        "java.sql.Date",
                        "java.util.Date",
                        "java.sql.Timestamp",
                    ):
                        try:
                            get_time = getattr(v, "getTime", None)
                            if callable(get_time):
                                return pd.to_datetime(get_time(), unit="ms")
                            return pd.to_datetime(str(v))
                        except Exception:
                            return str(v)
                    # 其他未识别类型统一转字符串，防止 Arrow 失败
                    return str(v)
                # 已是 Python 类型
                return v
            except Exception:
                try:
                    return str(v)
                except Exception:
                    return v

        rows_py = []
        while rs.next():
            row = []
            for i in range(1, col_count + 1):
                row.append(_to_py(rs.getObject(i)))
            rows_py.append(row)
        # 关闭ResultSet与Statement，并关闭连接
        try:
            rs.close()
        except Exception:
            pass
        try:
            stmt.close()
        except Exception:
            pass
        try:
            jconn.close()
        except Exception:
            pass

        df = pd.DataFrame(rows_py, columns=columns)
        # 额外保险：对整表进行一次对象转换，清理残留的 Java 值
        try:
            df = df.applymap(_to_py)
        except Exception:
            pass
        self.log(f"数据库导入成功(URLClassLoader): {df.shape[0]}行 × {df.shape[1]}列")

        # 输出数据准备与保存
        # 保存前的最终清洗：将仍为 object 类型的列安全地转成字符串，避免 Arrow 类型推断失败
        try:
            obj_cols = list(df.select_dtypes(include=["object"]).columns)
            if obj_cols:

                def _safe_obj_to_str(x):
                    try:
                        # 保留原生 Python 基本类型；非原生则转字符串
                        if isinstance(x, (str, int, float, bool, type(None))):
                            return x
                        return str(x)
                    except Exception:
                        return str(x)

                for c in obj_cols:
                    df[c] = df[c].apply(_safe_obj_to_str)
        except Exception:
            pass
        output_data = {
            "data": df,
            "columns": [str(c) for c in df.columns],
            "columnNames": [str(c) for c in df.columns],
            "shape": list(df.shape),
            "dtypes": {str(col): str(dtype) for col, dtype in df.dtypes.items()},
            "source_info": {
                "bucket": bucket,
                "object_name": object_name,
                "file_name": file_name,
                "driver_class": driver_class,
                "connection_string": connection_string,
                "query": query,
                "import_time": datetime.now().isoformat(),
            },
        }

        saved_output = self.save_outputs(output_data)
        return (
            True,
            f"数据库导入成功，共{df.shape[0]}行{df.shape[1]}列数据",
            saved_output,
        )
