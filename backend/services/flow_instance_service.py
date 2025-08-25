#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Flow instance service for managing workflow instances.
"""

import json
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import and_, or_

from models import db, FlowInstance, FlowNode, FlowEdge, NodeType
from utils.redis_manager import get_redis_manager

logger = logging.getLogger(__name__)


class FlowInstanceService:
    """
    流程实例服务类
    
    提供流程实例的创建、读取、更新、删除等操作
    """
    
    def __init__(self):
        """
        初始化服务
        """
        self.redis_manager = get_redis_manager()
    
    def create_instance(self, name: str, description: str = None, template_id: str = None, 
                       canvas_data: Dict[str, Any] = None) -> Tuple[bool, str, Optional[FlowInstance]]:
        """
        创建流程实例
        
        Args:
            name: 流程实例名称
            description: 流程描述
            template_id: 模板ID（如果基于模板创建）
            canvas_data: 画布数据
            
        Returns:
            (是否成功, 消息, 流程实例对象)
        """
        try:
            # 检查名称是否已存在
            existing = FlowInstance.query.filter_by(name=name, status=1).first()
            if existing:
                return False, f"流程实例名称 '{name}' 已存在", None
            
            # 创建流程实例
            instance = FlowInstance(
                name=name,
                description=description or "",
                template_id=template_id,
                canvas_data=canvas_data or {},
                flow_status="draft"
            )
            
            db.session.add(instance)
            db.session.commit()
            
            logger.info(f"创建流程实例成功: {instance.id} - {name}")
            return True, "创建成功", instance
            
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error(f"创建流程实例失败: {str(e)}")
            return False, f"数据库错误: {str(e)}", None
        except Exception as e:
            db.session.rollback()
            logger.error(f"创建流程实例失败: {str(e)}")
            return False, f"创建失败: {str(e)}", None
    
    def get_instance(self, instance_id: str) -> Optional[FlowInstance]:
        """
        获取流程实例
        
        Args:
            instance_id: 流程实例ID
            
        Returns:
            流程实例对象或None
        """
        try:
            instance = FlowInstance.query.filter_by(id=instance_id, status=1).first()
            return instance
        except Exception as e:
            logger.error(f"获取流程实例失败 {instance_id}: {str(e)}")
            return None
    
    def get_instance_with_details(self, instance_id: str) -> Optional[Dict[str, Any]]:
        """
        获取流程实例详细信息（包含节点和连线）
        
        Args:
            instance_id: 流程实例ID
            
        Returns:
            包含详细信息的字典或None
        """
        try:
            instance = self.get_instance(instance_id)
            if not instance:
                return None
            
            # 获取节点信息
            nodes = FlowNode.query.filter_by(instance_id=instance_id, status=1).all()
            
            # 获取连线信息
            edges = FlowEdge.query.filter_by(instance_id=instance_id, status=1).all()
            
            # 构建返回数据
            result = instance.to_dict()
            result['nodes'] = [node.to_dict() for node in nodes]
            result['edges'] = [edge.to_dict() for edge in edges]
            
            return result
            
        except Exception as e:
            logger.error(f"获取流程实例详情失败 {instance_id}: {str(e)}")
            return None
    
    def update_canvas(self, instance_id: str, canvas_data: Dict[str, Any]) -> Tuple[bool, str]:
        """
        更新画布数据
        
        Args:
            instance_id: 流程实例ID
            canvas_data: 画布数据
            
        Returns:
            (是否成功, 消息)
        """
        try:
            instance = self.get_instance(instance_id)
            if not instance:
                return False, "流程实例不存在"
            
            # 检查是否被锁定
            if instance.is_locked:
                return False, "流程实例已锁定，无法修改"
            
            # 更新画布数据
            instance.update_canvas_data(canvas_data)
            
            # 同步更新节点和连线数据
            self._sync_nodes_and_edges(instance_id, canvas_data)
            
            db.session.commit()
            
            logger.info(f"更新画布数据成功: {instance_id}")
            return True, "更新成功"
            
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error(f"更新画布数据失败: {str(e)}")
            return False, f"数据库错误: {str(e)}"
        except Exception as e:
            db.session.rollback()
            logger.error(f"更新画布数据失败: {str(e)}")
            return False, f"更新失败: {str(e)}"
    
    def _sync_nodes_and_edges(self, instance_id: str, canvas_data: Dict[str, Any]):
        """
        同步节点和连线数据到数据库
        
        Args:
            instance_id: 流程实例ID
            canvas_data: 画布数据
        """
        try:
            nodes_data = canvas_data.get('nodes', [])
            edges_data = canvas_data.get('edges', [])
            
            # 获取现有节点和连线
            existing_nodes = {node.canvas_id: node for node in 
                            FlowNode.query.filter_by(instance_id=instance_id, status=1).all()}
            existing_edges = {edge.canvas_id: edge for edge in 
                            FlowEdge.query.filter_by(instance_id=instance_id, status=1).all()}
            
            # 处理节点
            current_node_ids = set()
            for node_data in nodes_data:
                canvas_id = node_data.get('id')
                if not canvas_id:
                    continue
                
                current_node_ids.add(canvas_id)
                
                if canvas_id in existing_nodes:
                    # 更新现有节点
                    node = existing_nodes[canvas_id]
                    node.label = node_data.get('data', {}).get('label', node.label)
                    node.position = node_data.get('position', node.position)
                    node.parameters = node_data.get('data', {}).get('parameters', node.parameters)
                else:
                    # 创建新节点
                    node_type = node_data.get('type', 'default')
                    
                    # 获取节点类型定义
                    type_def = NodeType.query.filter_by(name=node_type, status=1).first()
                    
                    new_node = FlowNode(
                        instance_id=instance_id,
                        canvas_id=canvas_id,
                        node_type=node_type,
                        label=node_data.get('data', {}).get('label', node_type),
                        position=node_data.get('position', {'x': 0, 'y': 0}),
                        parameters=node_data.get('data', {}).get('parameters', {}),
                        input_schema=type_def.input_schema if type_def else {},
                        output_schema=type_def.output_schema if type_def else {}
                    )
                    db.session.add(new_node)
            
            # 删除不存在的节点
            for canvas_id, node in existing_nodes.items():
                if canvas_id not in current_node_ids:
                    node.status = 0  # 软删除
            
            # 处理连线
            current_edge_ids = set()
            for edge_data in edges_data:
                canvas_id = edge_data.get('id')
                if not canvas_id:
                    continue
                
                current_edge_ids.add(canvas_id)
                
                if canvas_id in existing_edges:
                    # 更新现有连线
                    edge = existing_edges[canvas_id]
                    # 连线的基本属性通常不变，只更新必要字段
                    pass
                else:
                    # 创建新连线
                    source_id = edge_data.get('source')
                    target_id = edge_data.get('target')
                    source_handle = edge_data.get('sourceHandle', 'output')
                    target_handle = edge_data.get('targetHandle', 'input')
                    
                    # 查找对应的节点数据库ID
                    source_node = FlowNode.query.filter_by(
                        instance_id=instance_id, canvas_id=source_id, status=1
                    ).first()
                    target_node = FlowNode.query.filter_by(
                        instance_id=instance_id, canvas_id=target_id, status=1
                    ).first()
                    
                    if source_node and target_node:
                        new_edge = FlowEdge(
                            instance_id=instance_id,
                            canvas_id=canvas_id,
                            source_node_id=source_node.id,
                            target_node_id=target_node.id,
                            source_port=source_handle,
                            target_port=target_handle,
                            data_type='any',  # 默认类型，后续可以推断
                            is_required=False
                        )
                        db.session.add(new_edge)
            
            # 删除不存在的连线
            for canvas_id, edge in existing_edges.items():
                if canvas_id not in current_edge_ids:
                    edge.status = 0  # 软删除
                    
        except Exception as e:
            logger.error(f"同步节点和连线失败: {str(e)}")
            raise e
    
    def lock_instance(self, instance_id: str, execution_id: str) -> Tuple[bool, str]:
        """
        锁定流程实例
        
        Args:
            instance_id: 流程实例ID
            execution_id: 执行ID
            
        Returns:
            (是否成功, 消息)
        """
        try:
            # 获取分布式锁
            if not self.redis_manager.acquire_lock(f"flow:{instance_id}", execution_id):
                return False, "流程实例正在被其他执行占用"
            
            instance = self.get_instance(instance_id)
            if not instance:
                self.redis_manager.release_lock(f"flow:{instance_id}", execution_id)
                return False, "流程实例不存在"
            
            # 锁定实例
            instance.lock()
            db.session.commit()
            
            logger.info(f"锁定流程实例成功: {instance_id} -> {execution_id}")
            return True, "锁定成功"
            
        except Exception as e:
            db.session.rollback()
            self.redis_manager.release_lock(f"flow:{instance_id}", execution_id)
            logger.error(f"锁定流程实例失败: {str(e)}")
            return False, f"锁定失败: {str(e)}"
    
    def unlock_instance(self, instance_id: str, execution_id: str) -> Tuple[bool, str]:
        """
        解锁流程实例
        
        Args:
            instance_id: 流程实例ID
            execution_id: 执行ID
            
        Returns:
            (是否成功, 消息)
        """
        try:
            instance = self.get_instance(instance_id)
            if not instance:
                return False, "流程实例不存在"
            
            # 解锁实例
            instance.unlock()
            db.session.commit()
            
            # 释放分布式锁
            self.redis_manager.release_lock(f"flow:{instance_id}", execution_id)
            
            logger.info(f"解锁流程实例成功: {instance_id}")
            return True, "解锁成功"
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"解锁流程实例失败: {str(e)}")
            return False, f"解锁失败: {str(e)}"
    
    def delete_instance(self, instance_id: str) -> Tuple[bool, str]:
        """
        删除流程实例
        
        Args:
            instance_id: 流程实例ID
            
        Returns:
            (是否成功, 消息)
        """
        try:
            instance = self.get_instance(instance_id)
            if not instance:
                return False, "流程实例不存在"
            
            # 检查是否被锁定
            if instance.is_locked:
                return False, "流程实例已锁定，无法删除"
            
            # 软删除实例（会级联删除相关的节点和连线）
            instance.status = 0
            db.session.commit()
            
            logger.info(f"删除流程实例成功: {instance_id}")
            return True, "删除成功"
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"删除流程实例失败: {str(e)}")
            return False, f"删除失败: {str(e)}"
    
    def list_instances(self, page: int = 1, per_page: int = 20, 
                      status_filter: str = None, search: str = None,
                      template_id: str = None, sort_by: str = 'create_time',
                      sort_order: str = 'desc') -> Dict[str, Any]:
        """
        获取流程实例列表
        
        Args:
            page: 页码
            per_page: 每页数量
            status_filter: 状态过滤
            search: 搜索关键词
            template_id: 模板ID过滤
            sort_by: 排序字段
            sort_order: 排序方向
            
        Returns:
            分页结果
        """
        try:
            query = FlowInstance.query.filter_by(status=1)
            
            # 状态过滤
            if status_filter:
                query = query.filter(FlowInstance.flow_status == status_filter)
            
            # 模板过滤
            if template_id:
                query = query.filter(FlowInstance.template_id == template_id)
            
            # 搜索过滤
            if search:
                search_pattern = f"%{search}%"
                query = query.filter(
                    or_(
                        FlowInstance.name.like(search_pattern),
                        FlowInstance.description.like(search_pattern)
                    )
                )
            
            # 动态排序
            sort_column = getattr(FlowInstance, sort_by, FlowInstance.create_time)
            if sort_order.lower() == 'asc':
                query = query.order_by(sort_column.asc())
            else:
                query = query.order_by(sort_column.desc())
            
            # 分页
            pagination = query.paginate(
                page=page, per_page=per_page, error_out=False
            )
            
            return {
                'items': [instance.to_dict() for instance in pagination.items],
                'total': pagination.total,
                'page': page,
                'per_page': per_page,
                'pages': pagination.pages,
                'has_prev': pagination.has_prev,
                'has_next': pagination.has_next
            }
            
        except Exception as e:
            logger.error(f"获取流程实例列表失败: {str(e)}")
            return {
                'items': [],
                'total': 0,
                'page': page,
                'per_page': per_page,
                'pages': 0,
                'has_prev': False,
                'has_next': False
            }
    
    def validate_instance(self, instance_id: str) -> Tuple[bool, List[str], List[str]]:
        """
        验证流程实例
        
        Args:
            instance_id: 流程实例ID
            
        Returns:
            (是否有效, 错误列表, 警告列表)
        """
        try:
            instance = self.get_instance(instance_id)
            if not instance:
                return False, ["流程实例不存在"], []
            
            errors = []
            warnings = []
            
            # 获取节点和连线
            nodes = FlowNode.query.filter_by(instance_id=instance_id, status=1).all()
            edges = FlowEdge.query.filter_by(instance_id=instance_id, status=1).all()
            
            if not nodes:
                warnings.append("流程中没有节点")
                return True, errors, warnings
            
            # 验证节点
            node_ids = {node.id for node in nodes}
            for node in nodes:
                # 检查节点类型是否存在
                node_type = NodeType.query.filter_by(name=node.node_type, status=1).first()
                if not node_type:
                    errors.append(f"节点 {node.label} 的类型 {node.node_type} 不存在")
            
            # 验证连线
            for edge in edges:
                # 检查源节点和目标节点是否存在
                if edge.source_node_id not in node_ids:
                    errors.append(f"连线的源节点不存在")
                if edge.target_node_id not in node_ids:
                    errors.append(f"连线的目标节点不存在")
                
                # 验证连接有效性
                if edge.source_node_id in node_ids and edge.target_node_id in node_ids:
                    is_valid, message = edge.validate_connection()
                    if not is_valid:
                        errors.append(f"连线验证失败: {message}")
            
            # 检查循环依赖
            if self._has_cycle(nodes, edges):
                errors.append("流程中存在循环依赖")
            
            # 检查孤立节点
            connected_nodes = set()
            for edge in edges:
                connected_nodes.add(edge.source_node_id)
                connected_nodes.add(edge.target_node_id)
            
            for node in nodes:
                if node.id not in connected_nodes and len(nodes) > 1:
                    warnings.append(f"节点 {node.label} 未连接")
            
            is_valid = len(errors) == 0
            return is_valid, errors, warnings
            
        except Exception as e:
            logger.error(f"验证流程实例失败: {str(e)}")
            return False, [f"验证过程出错: {str(e)}"], []
    
    def _has_cycle(self, nodes: List[FlowNode], edges: List[FlowEdge]) -> bool:
        """
        检查是否存在循环依赖
        
        Args:
            nodes: 节点列表
            edges: 连线列表
            
        Returns:
            是否存在循环
        """
        try:
            # 构建邻接表
            graph = {node.id: [] for node in nodes}
            for edge in edges:
                graph[edge.source_node_id].append(edge.target_node_id)
            
            # DFS检查循环
            visited = set()
            rec_stack = set()
            
            def dfs(node_id):
                visited.add(node_id)
                rec_stack.add(node_id)
                
                for neighbor in graph.get(node_id, []):
                    if neighbor not in visited:
                        if dfs(neighbor):
                            return True
                    elif neighbor in rec_stack:
                        return True
                
                rec_stack.remove(node_id)
                return False
            
            for node in nodes:
                if node.id not in visited:
                    if dfs(node.id):
                        return True
            
            return False
            
        except Exception:
            return False
    
    def get_execution_order(self, instance_id: str) -> List[str]:
        """
        获取节点执行顺序（拓扑排序）
        
        Args:
            instance_id: 流程实例ID
            
        Returns:
            节点ID列表（按执行顺序）
        """
        try:
            nodes = FlowNode.query.filter_by(instance_id=instance_id, status=1).all()
            edges = FlowEdge.query.filter_by(instance_id=instance_id, status=1).all()
            
            # 构建邻接表和入度表
            graph = {node.id: [] for node in nodes}
            in_degree = {node.id: 0 for node in nodes}
            
            for edge in edges:
                graph[edge.source_node_id].append(edge.target_node_id)
                in_degree[edge.target_node_id] += 1
            
            # Kahn算法进行拓扑排序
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
            logger.error(f"获取执行顺序失败: {str(e)}")
            return [node.id for node in 
                   FlowNode.query.filter_by(instance_id=instance_id, status=1).all()]