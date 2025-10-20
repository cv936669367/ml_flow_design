import json
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from sqlalchemy.exc import SQLAlchemyError
import pandas as pd
from io import BytesIO
import os

from models import db, FlowInstance
from models.flow_instances import FlowInstance
from services.minio_storage_service import MinIOStorageService
from services.flow_execution_service import FlowExecutionService
from services.executors.base_executor import BaseNodeExecutor

# 创建MinIO存储服务实例
minio_service = MinIOStorageService()

logger = logging.getLogger(__name__)


class NodeUtilsService:
    """
    节点工具服务类
    用于处理节点间的连接关系和参数获取
    """

    def __init__(self):
        pass

    def get_temp_input_options(
        self,
        flow_instance_id: str,
        execution_id: str,
        node_id: str,
        input_param_name: str,
    ) -> Dict[str, Any]:
        """
        获取临时输入选项

        Args:
            flow_instance_id: 流程实例ID
            execution_id: 执行ID 可以为空，为空时表示获取实例参数
            node_id: 目标节点ID
            input_param_name: 输入参数名称

        Returns:
            Dict: 包含选项数据的字典
        """
        try:
            # 1. 获取流程实例
            flow_instance = FlowInstance.query.filter_by(id=flow_instance_id).first()
            if not flow_instance:
                raise ValueError(f"Flow instance not found: {flow_instance_id}")

            # 2. 获取flow_data
            flow_data = flow_instance.flow_data
            if not flow_data:
                raise ValueError("Flow data is empty")

            # 3. 查找连接到目标节点指定参数的边
            source_node_id, source_port = self._find_source_node(
                flow_data, node_id, input_param_name
            )
            if not source_node_id:
                return {"options": [], "message": "No connected source node found"}

            # 4. 获取源节点信息
            source_node = self._find_node_by_id(flow_data, source_node_id)
            if not source_node:
                raise ValueError(f"Source node not found: {source_node_id}")

            # 5. 如果传递了execution_id，使用实际执行数据获取列名
            if execution_id:
                logger.info(
                    f"检测到 execution_id: {execution_id}，尝试从执行数据获取选项"
                )
                try:
                    options = self._get_options_from_execution_data(
                        execution_id, node_id, input_param_name
                    )
                    logger.info(
                        f"从执行数据获取到的选项数量: {len(options) if options else 0}"
                    )
                    if options:
                        result = {
                            "options": options,
                            "source_node_id": source_node_id,
                            "source_port": source_port,
                            "node_type": source_node.get("data", {}).get("type"),
                            "data_source": "execution_data",
                        }
                        logger.info(f"成功返回执行数据选项: {result}")
                        return result
                    else:
                        logger.warning("从执行数据获取的选项为空，回退到节点配置")
                except Exception as e:
                    logger.warning(
                        f"Failed to get options from execution data: {str(e)}, falling back to node config"
                    )
                    import traceback

                    logger.error(f"详细错误信息: {traceback.format_exc()}")
            else:
                logger.info("未提供 execution_id，使用节点配置获取选项")

            # 6. 根据源节点类型获取选项（原有逻辑）
            node_type = source_node.get("data", {}).get("type")
            options = self._get_options_by_node_type(
                node_type, source_port, source_node
            )

            return {
                "options": options,
                "source_node_id": source_node_id,
                "source_port": source_port,
                "node_type": node_type,
                "data_source": "node_config",
            }

        except Exception as e:
            logger.error(f"Error getting temp input options: {str(e)}")
            raise e

    def _find_source_node(
        self, flow_data: Dict, target_node_id: str, target_param_name: str
    ) -> Tuple[Optional[str], Optional[str]]:
        """
        查找连接到目标节点指定参数的源节点

        Args:
            flow_data: 流程数据
            target_node_id: 目标节点ID
            target_param_name: 目标参数名称

        Returns:
            Tuple: (源节点ID, 源端口名称)
        """
        edges = flow_data.get("edges", [])

        for edge in edges:
            if (
                edge.get("to") == target_node_id
                and edge.get("toPort") == target_param_name
            ):
                return edge.get("from"), edge.get("fromPort")

        return None, None

    def _find_node_by_id(self, flow_data: Dict, node_id: str) -> Optional[Dict]:
        """
        根据节点ID查找节点

        Args:
            flow_data: 流程数据
            node_id: 节点ID

        Returns:
            Dict: 节点数据
        """
        nodes = flow_data.get("nodes", [])

        for node in nodes:
            if node.get("id") == node_id:
                return node

        return None

    def _get_options_by_node_type(
        self, node_type: str, source_port: str, source_node: Dict
    ) -> List[Dict]:
        """
        根据节点类型获取选项数据

        Args:
            node_type: 节点类型
            source_port: 源端口名称
            source_node: 源节点数据

        Returns:
            List: 选项列表
        """
        if node_type == "excel_import":
            return self._get_excel_import_columns_options(source_node)

        # 可以在这里添加其他节点类型的处理
        return []

    def _get_excel_import_columns_options(self, source_node: Dict) -> List[Dict]:
        """
        获取Excel导入节点的列选项

        Args:
            source_node: Excel导入节点数据

        Returns:
            List: 列选项列表
        """
        try:
            # 从节点配置中获取文件信息
            config = source_node.get("data", {}).get("config", {})
            bucket = config.get("bucket", "")
            object_name = config.get("object_name", "")
            sheet_name = config.get("sheet_name", "Sheet1")
            column_row = config.get("column_row", 1)
            column_name_row = config.get("column_name_row", 2)
            data_start_col = config.get("data_start_col", 2)
            # 参数验证
            if not bucket or not object_name:
                logger.warning("Missing bucket or object_name in config")
                return []

            # 检查MinIO服务是否可用
            try:
                # 尝试连接MinIO服务
                pass
            except Exception as e:
                logger.warning(f"MinIO service is not available: {e}")
                return []

            # 检查文件是否存在
            if not minio_service.file_exists(bucket, object_name):
                logger.warning(f"File not found in MinIO: {bucket}/{object_name}")
                return []

            # 从MinIO下载文件
            file_data = minio_service.download_file(bucket, object_name)

            # 创建BytesIO对象
            file_stream = BytesIO(file_data)

            # 根据文件扩展名选择读取方式
            file_extension = os.path.splitext(object_name)[1].lower()

            # 读取Excel文件
            if file_extension == ".xlsx":
                # 读取xlsx文件
                df = pd.read_excel(
                    file_stream, sheet_name=sheet_name, header=None, engine="openpyxl"
                )
            elif file_extension == ".xls":
                # 读取xls文件
                df = pd.read_excel(
                    file_stream, sheet_name=sheet_name, header=None, engine="xlrd"
                )
            else:
                logger.error(f"Unsupported file format: {file_extension}")
                return []

            # 获取列名（使用column_name_row行作为列名，注意pandas是0索引）
            column_name_row_index = column_name_row - 1
            column_row_index = column_row - 1

            if column_row_index >= len(df):
                logger.error(f"Column name row {column_row} exceeds file rows")
                return []

            # 获取列名行的数据
            columns = df.iloc[column_row_index].tolist()
            column_names = df.iloc[column_name_row_index].tolist()

            # 构建列选项列表
            columns_options = []
            # 确保两个数组长度一致
            min_length = min(len(columns), len(column_names))

            # 计算起始列索引（data_start_col是1-based，需要转换为0-based）
            start_col_index = max(0, data_start_col - 1)

            # 确保起始索引不超过数组长度
            if start_col_index >= min_length:
                logger.warning(
                    f"data_start_col {data_start_col} exceeds available columns {min_length}"
                )
                return []

            for i in range(start_col_index, min_length):
                col_value = columns[i]  # column_row行的值作为value
                col_label = column_names[i]  # column_name_row行的值作为label

                # 检查两个值都不为空
                if (
                    pd.notna(col_value)
                    and str(col_value).strip()
                    and pd.notna(col_label)
                    and str(col_label).strip()
                ):

                    # 尝试推断数据类型（从数据开始行往下看几行）
                    data_start_row = max(column_name_row, column_row)
                    col_type = self._infer_column_type(df, i, data_start_row)

                    columns_options.append(
                        {
                            "label": str(
                                col_label
                            ).strip(),  # 使用column_name_row行的值作为label
                            "value": str(
                                col_value
                            ).strip(),  # 使用column_row行的值作为value
                            "type": col_type,
                            "index": i,
                        }
                    )

            logger.info(
                f"Successfully extracted {len(columns_options)} columns from {bucket}/{object_name}"
            )
            return columns_options

        except Exception as e:
            logger.error(f"Error getting excel import columns options: {str(e)}")
            return []

    def _infer_column_type(
        self, df: pd.DataFrame, col_index: int, start_row: int
    ) -> str:
        """
        推断列的数据类型

        Args:
            df: DataFrame对象
            col_index: 列索引
            start_row: 数据开始行号（1-based）

        Returns:
            str: 数据类型 ('number', 'string', 'date', 'boolean')
        """
        try:
            # 获取数据开始行之后的几行数据来推断类型
            start_index = start_row - 1  # 转换为0-based索引
            sample_data = df.iloc[start_index : start_index + 5, col_index].dropna()

            if len(sample_data) == 0:
                return "string"

            # 尝试转换为数字
            numeric_count = 0
            date_count = 0
            boolean_count = 0

            for value in sample_data:
                try:
                    # 检查是否为数字
                    pd.to_numeric(value)
                    numeric_count += 1
                except:
                    try:
                        # 检查是否为日期
                        pd.to_datetime(value)
                        date_count += 1
                    except:
                        # 检查是否为布尔值
                        if str(value).lower() in [
                            "true",
                            "false",
                            "是",
                            "否",
                            "1",
                            "0",
                        ]:
                            boolean_count += 1

            total_count = len(sample_data)

            # 根据比例判断类型
            if numeric_count / total_count >= 0.8:
                return "number"
            elif date_count / total_count >= 0.8:
                return "date"
            elif boolean_count / total_count >= 0.8:
                return "boolean"
            else:
                return "string"

        except Exception as e:
            logger.warning(f"Error inferring column type: {str(e)}")
            return "string"

    def _get_options_from_execution_data(
        self, execution_id: str, node_id: str, input_param_name: str
    ) -> List[Dict]:
        """
        从执行数据中获取选项（DataFrame的列名）

        Args:
            execution_id: 执行ID
            node_id: 节点ID
            input_param_name: 输入参数名称

        Returns:
            List[Dict]: 选项列表
        """
        try:
            logger.info(
                f"开始从执行数据获取选项: execution_id={execution_id}, node_id={node_id}, input_param_name={input_param_name}"
            )

            # 1. 使用 FlowExecutionService 的 _resolve_node_inputs 方法获取输入数据
            flow_execution_service = FlowExecutionService()
            logger.info(f"创建 FlowExecutionService 实例成功")

            input_data = flow_execution_service._resolve_node_inputs(
                execution_id, node_id
            )
            logger.info(f"_resolve_node_inputs 返回数据: {input_data}")

            if not input_data:
                logger.warning(
                    f"No input data found for node {node_id} in execution {execution_id}"
                )
                return []

            logger.info(f"输入数据键: {list(input_data.keys())}")

            # 2. 创建一个临时的执行器实例来使用 prepare_inputs 方法
            # 由于 BaseNodeExecutor 是抽象类，我们创建一个简单的具体实现
            class TempExecutor(BaseNodeExecutor):
                def execute(self, input_data):
                    # 临时实现，不会被调用
                    return True, "success", {}

            temp_executor = TempExecutor(
                node_id=node_id,
                node_type="temp",
                node_label="temp",
                config={},
                execution_id=execution_id,
            )
            logger.info(f"创建临时执行器成功")

            # 3. 使用 prepare_inputs 处理数据
            prepared_data = temp_executor.prepare_inputs(input_data)
            logger.info(f"prepare_inputs 返回数据: {prepared_data}")
            logger.info(
                f"准备好的数据键: {list(prepared_data.keys()) if prepared_data else 'None'}"
            )

            # 4. 从准备好的数据中获取指定参数的DataFrame
            if input_param_name not in prepared_data:
                logger.warning(
                    f"Parameter {input_param_name} not found in prepared data. Available keys: {list(prepared_data.keys())}"
                )
                return []

            data = prepared_data[input_param_name]
            logger.info(f"获取到参数 {input_param_name} 的数据类型: {type(data)}")

            # 5. 检查数据是否为DataFrame
            if not isinstance(data, pd.DataFrame):
                logger.warning(
                    f"Data for parameter {input_param_name} is not a DataFrame: {type(data)}"
                )
                logger.info(f"数据内容: {data}")
                logger.info(f"数据类型: {type(data)}")
                if type(data) == list:
                    options = []
                    for i in data:
                        options.append(
                            {
                                "label": str(i),
                                "value": str(i),
                                "type": "string",
                                "index": i,
                            }
                        )
                    return options
                return []

            logger.info(f"DataFrame 形状: {data.shape}")
            logger.info(f"DataFrame 列名: {list(data.columns)}")

            # 6. 获取DataFrame的列名并转换为选项格式
            options = []
            for i, column in enumerate(data.columns):
                # 推断列类型
                column_type = self._infer_column_type(data, i, 0)

                options.append(
                    {
                        "label": str(column),
                        "value": str(column),
                        "type": column_type,
                        "index": i,
                    }
                )

            logger.info(
                f"Successfully extracted {len(options)} columns from execution data: {[opt['label'] for opt in options]}"
            )
            return options

        except Exception as e:
            logger.error(f"Error getting options from execution data: {str(e)}")
            import traceback

            logger.error(f"Traceback: {traceback.format_exc()}")
            raise
