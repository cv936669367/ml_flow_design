import json
import os
import uuid
import threading
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging
from concurrent.futures import ThreadPoolExecutor, Future
from enum import Enum

logger = logging.getLogger(__name__)

class NodeStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    ERROR = "error"
    CANCELLED = "cancelled"

class FlowStatus(Enum):
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    ERROR = "error"
    CANCELLED = "cancelled"

class FlowService:
    def __init__(self, flows_dir='flows', data_service=None, model_service=None, 
                 optimize_service=None, visualization_service=None):
        self.flows_dir = flows_dir
        self.data_service = data_service
        self.model_service = model_service
        self.optimize_service = optimize_service
        self.visualization_service = visualization_service
        
        # 流程存储
        self.flows = {}  # 保存的流程
        self.flow_metadata = {}  # 流程元数据
        self.flow_templates = {}  # 流程模板
        
        # 执行状态管理
        self.execution_states = {}  # 当前执行状态
        self.execution_history = {}  # 执行历史
        self.execution_futures = {}  # 执行Future对象
        self.executor = ThreadPoolExecutor(max_workers=5)  # 线程池
        
        # 确保目录存在
        os.makedirs(flows_dir, exist_ok=True)
        os.makedirs(os.path.join(flows_dir, 'templates'), exist_ok=True)
        os.makedirs(os.path.join(flows_dir, 'history'), exist_ok=True)
        
        # 加载已存在的流程
        self._load_existing_flows()
    
    def _load_existing_flows(self):
        """加载已存在的流程"""
        try:
            # 加载流程元数据
            metadata_file = os.path.join(self.flows_dir, 'flow_metadata.json')
            if os.path.exists(metadata_file):
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    self.flow_metadata = json.load(f)
            
            # 加载流程模板
            template_metadata_file = os.path.join(self.flows_dir, 'template_metadata.json')
            if os.path.exists(template_metadata_file):
                with open(template_metadata_file, 'r', encoding='utf-8') as f:
                    template_metadata = json.load(f)
                    
                # 加载模板内容
                for template_id, meta in template_metadata.items():
                    template_path = meta.get('template_path')
                    if template_path and os.path.exists(template_path):
                        with open(template_path, 'r', encoding='utf-8') as f:
                            self.flow_templates[template_id] = json.load(f)
            
            # 加载执行历史
            history_metadata_file = os.path.join(self.flows_dir, 'history_metadata.json')
            if os.path.exists(history_metadata_file):
                with open(history_metadata_file, 'r', encoding='utf-8') as f:
                    self.execution_history = json.load(f)
                    
            logger.info(f"已加载 {len(self.flow_metadata)} 个流程和 {len(self.flow_templates)} 个模板")
            
        except Exception as e:
            logger.error(f"加载流程失败: {str(e)}")
    
    def _save_flow_metadata(self):
        """保存流程元数据"""
        try:
            metadata_file = os.path.join(self.flows_dir, 'flow_metadata.json')
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(self.flow_metadata, f, ensure_ascii=False, indent=2, default=str)
        except Exception as e:
            logger.error(f"保存流程元数据失败: {str(e)}")
    
    def _save_template_metadata(self):
        """保存模板元数据"""
        try:
            metadata_file = os.path.join(self.flows_dir, 'template_metadata.json')
            template_metadata = {}
            for template_id in self.flow_templates.keys():
                template_metadata[template_id] = {
                    'template_id': template_id,
                    'template_path': os.path.join(self.flows_dir, 'templates', f'{template_id}.json'),
                    'created_at': datetime.now().isoformat()
                }
            
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(template_metadata, f, ensure_ascii=False, indent=2, default=str)
        except Exception as e:
            logger.error(f"保存模板元数据失败: {str(e)}")
    
    def _save_execution_history(self):
        """保存执行历史"""
        try:
            history_file = os.path.join(self.flows_dir, 'history_metadata.json')
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(self.execution_history, f, ensure_ascii=False, indent=2, default=str)
        except Exception as e:
            logger.error(f"保存执行历史失败: {str(e)}")
    
    def save_flow(self, flow_data, flow_name=None):
        """保存流程"""
        try:
            flow_id = str(uuid.uuid4())
            
            # 验证流程数据
            if not self._validate_flow_data(flow_data):
                raise Exception("流程数据格式无效")
            
            # 保存流程文件
            flow_path = os.path.join(self.flows_dir, f'{flow_id}.json')
            with open(flow_path, 'w', encoding='utf-8') as f:
                json.dump(flow_data, f, ensure_ascii=False, indent=2)
            
            # 缓存流程
            self.flows[flow_id] = flow_data
            
            # 更新元数据
            self.flow_metadata[flow_id] = {
                'flow_id': flow_id,
                'name': flow_name or f'流程_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
                'flow_path': flow_path,
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat(),
                'node_count': len(flow_data.get('nodes', [])),
                'edge_count': len(flow_data.get('edges', []))
            }
            
            self._save_flow_metadata()
            
            logger.info(f"流程已保存: {flow_id}")
            
            return {
                'flow_id': flow_id,
                'name': self.flow_metadata[flow_id]['name'],
                'node_count': self.flow_metadata[flow_id]['node_count'],
                'edge_count': self.flow_metadata[flow_id]['edge_count']
            }
            
        except Exception as e:
            logger.error(f"保存流程失败: {str(e)}")
            raise Exception(f"保存流程失败: {str(e)}")
    
    def load_flow(self, flow_id):
        """加载流程"""
        try:
            if flow_id in self.flows:
                return self.flows[flow_id]
            
            # 从文件加载
            if flow_id in self.flow_metadata:
                flow_path = self.flow_metadata[flow_id]['flow_path']
                if os.path.exists(flow_path):
                    with open(flow_path, 'r', encoding='utf-8') as f:
                        flow_data = json.load(f)
                    
                    # 缓存流程
                    self.flows[flow_id] = flow_data
                    return flow_data
            
            raise Exception(f"流程不存在: {flow_id}")
            
        except Exception as e:
            logger.error(f"加载流程失败: {str(e)}")
            raise Exception(f"加载流程失败: {str(e)}")
    
    def _validate_flow_data(self, flow_data):
        """验证流程数据格式"""
        try:
            if not isinstance(flow_data, dict):
                return False
            
            if 'nodes' not in flow_data or 'edges' not in flow_data:
                return False
            
            nodes = flow_data['nodes']
            edges = flow_data['edges']
            
            if not isinstance(nodes, list) or not isinstance(edges, list):
                return False
            
            # 验证节点
            node_ids = set()
            for node in nodes:
                if not isinstance(node, dict):
                    return False
                if 'id' not in node or 'type' not in node:
                    return False
                node_ids.add(node['id'])
            
            # 验证边
            for edge in edges:
                if not isinstance(edge, dict):
                    return False
                if 'source' not in edge or 'target' not in edge:
                    return False
                if edge['source'] not in node_ids or edge['target'] not in node_ids:
                    return False
            
            return True
            
        except Exception:
            return False
    
    def validate_flow(self, flow_data):
        """验证流程"""
        try:
            validation_result = {
                'valid': True,
                'errors': [],
                'warnings': []
            }
            
            # 基本格式验证
            if not self._validate_flow_data(flow_data):
                validation_result['valid'] = False
                validation_result['errors'].append('流程数据格式无效')
                return validation_result
            
            nodes = flow_data['nodes']
            edges = flow_data['edges']
            
            # 检查节点类型
            valid_node_types = {
                'csv_import', 'excel_import', 'api_import', 'database_import',
                'data_completion', 'data_cleaning', 'train_test_split',
                'pca', 'pls', 'decision_tree', 'random_forest', 'sarima',
                'differential_evolution', 'slsqp',
                'table_chart', 'line_chart', 'bar_chart', 'scatter_chart', 
                'histogram', 'pie_chart', 'heatmap'
            }
            
            for node in nodes:
                if node['type'] not in valid_node_types:
                    validation_result['errors'].append(f"未知节点类型: {node['type']}")
                    validation_result['valid'] = False
            
            # 检查循环依赖
            if self._has_cycle(nodes, edges):
                validation_result['errors'].append('流程中存在循环依赖')
                validation_result['valid'] = False
            
            # 检查孤立节点
            connected_nodes = set()
            for edge in edges:
                connected_nodes.add(edge['source'])
                connected_nodes.add(edge['target'])
            
            for node in nodes:
                if node['id'] not in connected_nodes and len(nodes) > 1:
                    validation_result['warnings'].append(f"节点 {node.get('label', node['id'])} 未连接")
            
            # 检查数据流
            data_nodes = [n for n in nodes if n['type'] in ['csv_import', 'excel_import', 'api_import', 'database_import']]
            if not data_nodes:
                validation_result['warnings'].append('流程中没有数据导入节点')
            
            logger.info(f"流程验证完成: {'有效' if validation_result['valid'] else '无效'}")
            
            return validation_result
            
        except Exception as e:
            logger.error(f"流程验证失败: {str(e)}")
            return {
                'valid': False,
                'errors': [f'验证过程出错: {str(e)}'],
                'warnings': []
            }
    
    def _has_cycle(self, nodes, edges):
        """检查是否存在循环依赖"""
        try:
            # 构建邻接表
            graph = {node['id']: [] for node in nodes}
            for edge in edges:
                graph[edge['source']].append(edge['target'])
            
            # DFS检查循环
            visited = set()
            rec_stack = set()
            
            def dfs(node_id):
                visited.add(node_id)
                rec_stack.add(node_id)
                
                for neighbor in graph[node_id]:
                    if neighbor not in visited:
                        if dfs(neighbor):
                            return True
                    elif neighbor in rec_stack:
                        return True
                
                rec_stack.remove(node_id)
                return False
            
            for node in nodes:
                if node['id'] not in visited:
                    if dfs(node['id']):
                        return True
            
            return False
            
        except Exception:
            return False
    
    def execute_flow(self, flow_data, execution_name=None):
        """执行流程"""
        try:
            execution_id = str(uuid.uuid4())
            
            # 验证流程
            validation_result = self.validate_flow(flow_data)
            if not validation_result['valid']:
                raise Exception(f"流程验证失败: {', '.join(validation_result['errors'])}")
            
            # 初始化执行状态
            execution_state = {
                'execution_id': execution_id,
                'name': execution_name or f'执行_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
                'status': FlowStatus.RUNNING.value,
                'start_time': datetime.now().isoformat(),
                'end_time': None,
                'flow_data': flow_data,
                'node_states': {},
                'execution_order': [],
                'results': {},
                'error_message': None
            }
            
            # 初始化节点状态
            for node in flow_data['nodes']:
                execution_state['node_states'][node['id']] = {
                    'status': NodeStatus.PENDING.value,
                    'start_time': None,
                    'end_time': None,
                    'result': None,
                    'error_message': None
                }
            
            self.execution_states[execution_id] = execution_state
            
            # 提交执行任务
            future = self.executor.submit(self._execute_flow_async, execution_id)
            self.execution_futures[execution_id] = future
            
            logger.info(f"流程执行已启动: {execution_id}")
            
            return {
                'execution_id': execution_id,
                'status': FlowStatus.RUNNING.value,
                'start_time': execution_state['start_time']
            }
            
        except Exception as e:
            logger.error(f"启动流程执行失败: {str(e)}")
            raise Exception(f"启动流程执行失败: {str(e)}")
    
    def _execute_flow_async(self, execution_id):
        """异步执行流程"""
        try:
            execution_state = self.execution_states[execution_id]
            flow_data = execution_state['flow_data']
            
            # 计算执行顺序（拓扑排序）
            execution_order = self._topological_sort(flow_data['nodes'], flow_data['edges'])
            execution_state['execution_order'] = execution_order
            
            # 按顺序执行节点
            for node_id in execution_order:
                if execution_state['status'] == FlowStatus.CANCELLED.value:
                    break
                
                try:
                    self._execute_node(execution_id, node_id)
                except Exception as e:
                    # 节点执行失败
                    execution_state['status'] = FlowStatus.ERROR.value
                    execution_state['error_message'] = str(e)
                    execution_state['node_states'][node_id]['status'] = NodeStatus.ERROR.value
                    execution_state['node_states'][node_id]['error_message'] = str(e)
                    execution_state['node_states'][node_id]['end_time'] = datetime.now().isoformat()
                    break
            
            # 更新执行状态
            if execution_state['status'] == FlowStatus.RUNNING.value:
                execution_state['status'] = FlowStatus.COMPLETED.value
            
            execution_state['end_time'] = datetime.now().isoformat()
            
            # 保存到执行历史
            self.execution_history[execution_id] = execution_state.copy()
            self._save_execution_history()
            
            logger.info(f"流程执行完成: {execution_id}, 状态: {execution_state['status']}")
            
        except Exception as e:
            logger.error(f"流程执行异常: {str(e)}")
            execution_state = self.execution_states.get(execution_id, {})
            execution_state['status'] = FlowStatus.ERROR.value
            execution_state['error_message'] = str(e)
            execution_state['end_time'] = datetime.now().isoformat()
    
    def _topological_sort(self, nodes, edges):
        """拓扑排序计算执行顺序"""
        try:
            # 构建邻接表和入度表
            graph = {node['id']: [] for node in nodes}
            in_degree = {node['id']: 0 for node in nodes}
            
            for edge in edges:
                graph[edge['source']].append(edge['target'])
                in_degree[edge['target']] += 1
            
            # Kahn算法
            queue = [node_id for node_id, degree in in_degree.items() if degree == 0]
            result = []
            
            while queue:
                node_id = queue.pop(0)
                result.append(node_id)
                
                for neighbor in graph[node_id]:
                    in_degree[neighbor] -= 1
                    if in_degree[neighbor] == 0:
                        queue.append(neighbor)
            
            return result
            
        except Exception as e:
            logger.error(f"拓扑排序失败: {str(e)}")
            return [node['id'] for node in nodes]  # 回退到原始顺序
    
    def _execute_node(self, execution_id, node_id):
        """执行单个节点"""
        try:
            execution_state = self.execution_states[execution_id]
            flow_data = execution_state['flow_data']
            
            # 找到节点
            node = None
            for n in flow_data['nodes']:
                if n['id'] == node_id:
                    node = n
                    break
            
            if not node:
                raise Exception(f"节点不存在: {node_id}")
            
            # 更新节点状态
            node_state = execution_state['node_states'][node_id]
            node_state['status'] = NodeStatus.RUNNING.value
            node_state['start_time'] = datetime.now().isoformat()
            
            logger.info(f"开始执行节点: {node_id} ({node['type']})")
            
            # 根据节点类型执行
            result = self._execute_node_by_type(node, execution_state)
            
            # 更新节点状态
            node_state['status'] = NodeStatus.SUCCESS.value
            node_state['result'] = result
            node_state['end_time'] = datetime.now().isoformat()
            
            # 保存结果
            execution_state['results'][node_id] = result
            
            logger.info(f"节点执行成功: {node_id}")
            
        except Exception as e:
            logger.error(f"节点执行失败 {node_id}: {str(e)}")
            raise e
    
    def _execute_node_by_type(self, node, execution_state):
        """根据节点类型执行"""
        node_type = node['type']
        params = node.get('params', {})
        
        # 处理参数连接，将连接的参数值替换为实际值
        resolved_params = self._resolve_parameter_connections(node, execution_state, params)
        
        try:
            # 数据导入节点
            if node_type == 'csv_import':
                if not self.data_service:
                    raise Exception("数据服务未初始化")
                return self.data_service.import_csv(
                    resolved_params.get('file_path'),
                    resolved_params.get('encoding', 'utf-8'),
                    resolved_params.get('separator', ',')
                )
            
            elif node_type == 'excel_import':
                if not self.data_service:
                    raise Exception("数据服务未初始化")
                return self.data_service.import_excel(
                    resolved_params.get('file_path'),
                    resolved_params.get('sheet_name', 0)
                )
            
            elif node_type == 'api_import':
                if not self.data_service:
                    raise Exception("数据服务未初始化")
                return self.data_service.import_api(
                    resolved_params.get('url'),
                    resolved_params.get('method', 'GET'),
                    resolved_params.get('headers', {}),
                    resolved_params.get('params', {})
                )
            
            # 数据处理节点
            elif node_type == 'data_completion':
                if not self.data_service:
                    raise Exception("数据服务未初始化")
                data_id = self._get_input_data_id(node, execution_state)
                return self.data_service.fill_missing_values(
                    data_id,
                    resolved_params.get('method', 'mean'),
                    resolved_params.get('columns')
                )
            
            elif node_type == 'data_cleaning':
                if not self.data_service:
                    raise Exception("数据服务未初始化")
                data_id = self._get_input_data_id(node, execution_state)
                return self.data_service.clean_data(
                    data_id,
                    resolved_params.get('remove_duplicates', True),
                    resolved_params.get('handle_outliers', False)
                )
            
            elif node_type == 'train_test_split':
                if not self.data_service:
                    raise Exception("数据服务未初始化")
                data_id = self._get_input_data_id(node, execution_state)
                return self.data_service.split_train_test(
                    data_id,
                    resolved_params.get('target_column'),
                    resolved_params.get('test_size', 0.2),
                    resolved_params.get('random_state', 42)
                )
            
            # 机器学习模型节点
            elif node_type in ['pca', 'pls', 'decision_tree', 'random_forest', 'sarima']:
                if not self.model_service:
                    raise Exception("模型服务未初始化")
                data_id = self._get_input_data_id(node, execution_state)
                
                if node_type == 'pca':
                    return self.model_service.train_pca(
                        data_id,
                        resolved_params.get('n_components', 2)
                    )
                elif node_type == 'pls':
                    return self.model_service.train_pls(
                        data_id,
                        resolved_params.get('target_column'),
                        resolved_params.get('n_components', 2)
                    )
                elif node_type == 'decision_tree':
                    return self.model_service.train_decision_tree(
                        data_id,
                        resolved_params.get('target_column'),
                        resolved_params.get('max_depth'),
                        resolved_params.get('min_samples_split', 2),
                        resolved_params.get('min_samples_leaf', 1)
                    )
                elif node_type == 'random_forest':
                    return self.model_service.train_random_forest(
                        data_id,
                        resolved_params.get('target_column'),
                        resolved_params.get('n_estimators', 100),
                        resolved_params.get('max_depth'),
                        resolved_params.get('min_samples_split', 2)
                    )
                elif node_type == 'sarima':
                    return self.model_service.train_sarima(
                        data_id,
                        resolved_params.get('target_column'),
                        resolved_params.get('order', [1, 1, 1]),
                        resolved_params.get('seasonal_order', [1, 1, 1, 12])
                    )
            
            # 优化算法节点
            elif node_type in ['differential_evolution', 'slsqp']:
                if not self.optimize_service:
                    raise Exception("优化服务未初始化")
                
                if node_type == 'differential_evolution':
                    return self.optimize_service.differential_evolution_optimize(
                        params.get('objective_function_code'),
                        params.get('bounds'),
                        params.get('maxiter', 1000),
                        params.get('popsize', 15)
                    )
                elif node_type == 'slsqp':
                    return self.optimize_service.slsqp_optimize(
                        params.get('objective_function_code'),
                        params.get('x0'),
                        params.get('bounds'),
                        params.get('constraints')
                    )
            
            # 可视化节点
            elif node_type in ['table_chart', 'line_chart', 'bar_chart', 'scatter_chart', 
                              'histogram', 'pie_chart', 'heatmap']:
                if not self.visualization_service:
                    raise Exception("可视化服务未初始化")
                data_id = self._get_input_data_id(node, execution_state)
                
                if node_type == 'table_chart':
                    return self.visualization_service.create_table_chart(
                        data_id,
                        params.get('title', '数据表格'),
                        params.get('columns'),
                        params.get('max_rows', 100)
                    )
                elif node_type == 'line_chart':
                    return self.visualization_service.create_line_chart(
                        data_id,
                        params.get('x_column'),
                        params.get('y_columns'),
                        params.get('title', '折线图')
                    )
                elif node_type == 'bar_chart':
                    return self.visualization_service.create_bar_chart(
                        data_id,
                        params.get('x_column'),
                        params.get('y_column'),
                        params.get('title', '柱状图')
                    )
                elif node_type == 'scatter_chart':
                    return self.visualization_service.create_scatter_chart(
                        data_id,
                        params.get('x_column'),
                        params.get('y_column'),
                        params.get('title', '散点图')
                    )
                elif node_type == 'histogram':
                    return self.visualization_service.create_histogram(
                        data_id,
                        params.get('column'),
                        params.get('title', '直方图')
                    )
                elif node_type == 'pie_chart':
                    return self.visualization_service.create_pie_chart(
                        data_id,
                        params.get('column'),
                        params.get('title', '饼图')
                    )
                elif node_type == 'heatmap':
                    return self.visualization_service.create_heatmap(
                        data_id,
                        params.get('title', '热力图')
                    )
            
            else:
                raise Exception(f"不支持的节点类型: {node_type}")
                
        except Exception as e:
            logger.error(f"执行节点 {node['id']} 失败: {str(e)}")
            raise e
    
    def _resolve_parameter_connections(self, node, execution_state, params):
        """解析参数连接，将连接的参数值替换为实际值"""
        try:
            flow_data = execution_state['flow_data']
            resolved_params = params.copy()
            
            # 查找参数连接边
            parameter_edges = [e for e in flow_data['edges'] 
                             if e['target'] == node['id'] and e.get('type') == 'parameter']
            
            for edge in parameter_edges:
                source_node_id = edge['source']
                target_param = edge.get('targetParam')
                source_output = edge.get('sourceOutput', 'output')
                
                if not target_param:
                    continue
                    
                # 获取源节点的执行结果
                source_result = execution_state['results'].get(source_node_id)
                if not source_result:
                    continue
                    
                # 提取连接的值
                connected_value = self._extract_connected_value(source_result, source_output)
                if connected_value is not None:
                    resolved_params[target_param] = connected_value
                    
            return resolved_params
            
        except Exception as e:
            logger.error(f"解析参数连接失败: {str(e)}")
            return params
    
    def _extract_connected_value(self, source_result, output_key):
        """从源节点结果中提取连接值"""
        try:
            if isinstance(source_result, dict):
                if output_key == 'output':
                    # 默认输出，尝试常见的键
                    for key in ['result', 'data', 'value', 'output']:
                        if key in source_result:
                            return source_result[key]
                    return source_result
                else:
                    # 指定的输出键
                    return source_result.get(output_key)
            else:
                # 简单值
                return source_result
                
        except Exception as e:
            logger.error(f"提取连接值失败: {str(e)}")
            return None
    
    def _get_input_data_id(self, node, execution_state):
        """获取节点的输入数据ID"""
        try:
            flow_data = execution_state['flow_data']
            
            # 找到输入边
            input_edges = [e for e in flow_data['edges'] if e['target'] == node['id']]
            
            if not input_edges:
                raise Exception(f"节点 {node['id']} 没有输入数据")
            
            # 获取第一个输入的结果
            source_node_id = input_edges[0]['source']
            source_result = execution_state['results'].get(source_node_id)
            
            if not source_result:
                raise Exception(f"输入节点 {source_node_id} 没有结果")
            
            # 提取数据ID
            if isinstance(source_result, dict):
                return source_result.get('data_id') or source_result.get('dataset_id')
            
            return source_result
            
        except Exception as e:
            logger.error(f"获取输入数据ID失败: {str(e)}")
            raise e
    
    def execute_single_node(self, flow_data, node_id):
        """执行单个节点"""
        try:
            # 创建临时执行状态
            execution_id = f"single_{uuid.uuid4()}"
            execution_state = {
                'execution_id': execution_id,
                'flow_data': flow_data,
                'node_states': {},
                'results': {}
            }
            
            # 初始化所有节点状态（用于依赖查找）
            for node in flow_data['nodes']:
                execution_state['node_states'][node['id']] = {
                    'status': NodeStatus.PENDING.value
                }
            
            # 执行节点
            self._execute_node(execution_id, node_id)
            
            result = execution_state['results'].get(node_id)
            
            logger.info(f"单节点执行完成: {node_id}")
            
            return {
                'node_id': node_id,
                'status': 'success',
                'result': result
            }
            
        except Exception as e:
            logger.error(f"单节点执行失败: {str(e)}")
            return {
                'node_id': node_id,
                'status': 'error',
                'error_message': str(e)
            }
    
    def get_execution_status(self, execution_id):
        """获取执行状态"""
        try:
            if execution_id in self.execution_states:
                return self.execution_states[execution_id]
            elif execution_id in self.execution_history:
                return self.execution_history[execution_id]
            else:
                raise Exception(f"执行记录不存在: {execution_id}")
                
        except Exception as e:
            logger.error(f"获取执行状态失败: {str(e)}")
            raise Exception(f"获取执行状态失败: {str(e)}")
    
    def stop_execution(self, execution_id):
        """停止执行"""
        try:
            if execution_id not in self.execution_states:
                raise Exception(f"执行记录不存在: {execution_id}")
            
            execution_state = self.execution_states[execution_id]
            execution_state['status'] = FlowStatus.CANCELLED.value
            execution_state['end_time'] = datetime.now().isoformat()
            
            # 取消Future
            if execution_id in self.execution_futures:
                future = self.execution_futures[execution_id]
                future.cancel()
                del self.execution_futures[execution_id]
            
            logger.info(f"执行已停止: {execution_id}")
            
            return {
                'execution_id': execution_id,
                'status': FlowStatus.CANCELLED.value
            }
            
        except Exception as e:
            logger.error(f"停止执行失败: {str(e)}")
            raise Exception(f"停止执行失败: {str(e)}")
    
    def execute_node(self, node_data, input_data=None):
        """执行单个节点（API接口用）"""
        try:
            start_time = datetime.now()
            
            # 创建简化的执行状态
            execution_state = {
                'flow_data': {'nodes': [node_data], 'edges': []},
                'results': {},
                'node_states': {}
            }
            
            # 如果有输入数据，将其添加到结果中
            if input_data:
                execution_state['results'].update(input_data)
            
            # 直接执行节点
            result = self._execute_node_by_type(node_data, execution_state)
            
            end_time = datetime.now()
            execution_time = (end_time - start_time).total_seconds()
            
            logger.info(f"节点执行成功: {node_data.get('id', 'unknown')}")
            
            return {
                'node_id': node_data.get('id'),
                'status': 'success',
                'output_data': result,
                'execution_time': execution_time,
                'metrics': {}
            }
            
        except Exception as e:
            logger.error(f"节点执行失败: {str(e)}")
            return {
                'node_id': node_data.get('id'),
                'status': 'error',
                'error': str(e),
                'execution_time': 0,
                'metrics': {}
            }
    
    def list_flows(self):
        """列出所有流程"""
        try:
            flows_info = []
            
            for flow_id, meta in self.flow_metadata.items():
                flows_info.append({
                    'flow_id': flow_id,
                    'name': meta.get('name', 'Unknown'),
                    'created_at': meta.get('created_at'),
                    'updated_at': meta.get('updated_at'),
                    'node_count': meta.get('node_count', 0),
                    'edge_count': meta.get('edge_count', 0)
                })
            
            return flows_info
            
        except Exception as e:
            logger.error(f"列出流程失败: {str(e)}")
            raise Exception(f"列出流程失败: {str(e)}")
    
    def list_execution_history(self, limit=50):
        """列出执行历史"""
        try:
            history_list = []
            
            # 按时间倒序排列
            sorted_history = sorted(
                self.execution_history.items(),
                key=lambda x: x[1].get('start_time', ''),
                reverse=True
            )
            
            for execution_id, history in sorted_history[:limit]:
                history_list.append({
                    'execution_id': execution_id,
                    'name': history.get('name', 'Unknown'),
                    'status': history.get('status'),
                    'start_time': history.get('start_time'),
                    'end_time': history.get('end_time'),
                    'node_count': len(history.get('node_states', {})),
                    'error_message': history.get('error_message')
                })
            
            return history_list
            
        except Exception as e:
            logger.error(f"列出执行历史失败: {str(e)}")
            raise Exception(f"列出执行历史失败: {str(e)}")
    
    def create_flow_template(self, flow_data, template_name, description=None):
        """创建流程模板"""
        try:
            template_id = str(uuid.uuid4())
            
            # 验证流程数据
            if not self._validate_flow_data(flow_data):
                raise Exception("流程数据格式无效")
            
            # 清理流程数据（移除执行相关的临时数据）
            clean_flow_data = {
                'nodes': flow_data['nodes'],
                'edges': flow_data['edges'],
                'template_info': {
                    'name': template_name,
                    'description': description,
                    'created_at': datetime.now().isoformat()
                }
            }
            
            # 保存模板
            template_path = os.path.join(self.flows_dir, 'templates', f'{template_id}.json')
            with open(template_path, 'w', encoding='utf-8') as f:
                json.dump(clean_flow_data, f, ensure_ascii=False, indent=2)
            
            # 缓存模板
            self.flow_templates[template_id] = clean_flow_data
            
            self._save_template_metadata()
            
            logger.info(f"流程模板已创建: {template_id}")
            
            return {
                'template_id': template_id,
                'name': template_name,
                'description': description,
                'node_count': len(flow_data['nodes']),
                'edge_count': len(flow_data['edges'])
            }
            
        except Exception as e:
            logger.error(f"创建流程模板失败: {str(e)}")
            raise Exception(f"创建流程模板失败: {str(e)}")
    
    def list_flow_templates(self):
        """列出所有流程模板"""
        try:
            templates_info = []
            
            for template_id, template_data in self.flow_templates.items():
                template_info = template_data.get('template_info', {})
                templates_info.append({
                    'template_id': template_id,
                    'name': template_info.get('name', 'Unknown'),
                    'description': template_info.get('description'),
                    'created_at': template_info.get('created_at'),
                    'node_count': len(template_data.get('nodes', [])),
                    'edge_count': len(template_data.get('edges', []))
                })
            
            return templates_info
            
        except Exception as e:
            logger.error(f"列出流程模板失败: {str(e)}")
            raise Exception(f"列出流程模板失败: {str(e)}")
    
    def load_flow_template(self, template_id):
        """加载流程模板"""
        try:
            if template_id not in self.flow_templates:
                raise Exception(f"流程模板不存在: {template_id}")
            
            return self.flow_templates[template_id]
            
        except Exception as e:
            logger.error(f"加载流程模板失败: {str(e)}")
            raise Exception(f"加载流程模板失败: {str(e)}")
    
    def export_flow(self, flow_id, format_type='json'):
        """导出流程"""
        try:
            flow_data = self.load_flow(flow_id)
            flow_meta = self.flow_metadata.get(flow_id, {})
            
            export_data = {
                'metadata': flow_meta,
                'flow_data': flow_data
            }
            
            # 生成导出文件路径
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            if format_type == 'json':
                export_path = os.path.join(self.flows_dir, f'export_{flow_id}_{timestamp}.json')
                with open(export_path, 'w', encoding='utf-8') as f:
                    json.dump(export_data, f, ensure_ascii=False, indent=2, default=str)
            else:
                raise Exception(f"不支持的导出格式: {format_type}")
            
            logger.info(f"流程已导出: {export_path}")
            
            return {
                'export_path': export_path,
                'format': format_type,
                'file_size': os.path.getsize(export_path)
            }
            
        except Exception as e:
            logger.error(f"导出流程失败: {str(e)}")
            raise Exception(f"导出流程失败: {str(e)}")
    
    def import_flow(self, file_path):
        """导入流程"""
        try:
            if not os.path.exists(file_path):
                raise Exception(f"文件不存在: {file_path}")
            
            with open(file_path, 'r', encoding='utf-8') as f:
                import_data = json.load(f)
            
            # 提取流程数据
            if 'flow_data' in import_data:
                flow_data = import_data['flow_data']
                flow_name = import_data.get('metadata', {}).get('name', '导入的流程')
            else:
                flow_data = import_data
                flow_name = '导入的流程'
            
            # 保存流程
            result = self.save_flow(flow_data, f"{flow_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
            
            logger.info(f"流程已导入: {result['flow_id']}")
            
            return result
            
        except Exception as e:
            logger.error(f"导入流程失败: {str(e)}")
            raise Exception(f"导入流程失败: {str(e)}")
    
    def delete_flow(self, flow_id):
        """删除流程"""
        try:
            if flow_id not in self.flow_metadata:
                return False
            
            # 从内存中删除
            if flow_id in self.flows:
                del self.flows[flow_id]
            
            # 删除文件
            meta = self.flow_metadata[flow_id]
            flow_path = meta.get('flow_path')
            if flow_path and os.path.exists(flow_path):
                os.remove(flow_path)
            
            # 删除元数据
            del self.flow_metadata[flow_id]
            
            self._save_flow_metadata()
            
            logger.info(f"流程已删除: {flow_id}")
            return True
            
        except Exception as e:
            logger.error(f"删除流程失败: {str(e)}")
            raise Exception(f"删除流程失败: {str(e)}")