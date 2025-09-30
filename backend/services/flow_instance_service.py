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

from models import db, FlowInstance, NodeType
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

    def create_instance(
        self,
        name: str,
        description: str = None,
        template_id: str = None,
        flow_data: Dict[str, Any] = None,
    ) -> Tuple[bool, str, Optional[FlowInstance]]:
        """
        创建流程实例

        Args:
            name: 流程实例名称
            description: 流程描述
            template_id: 模板ID（如果基于模板创建）
            flow_data: 流程数据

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
                flow_data=flow_data or {"nodes": [], "edges": []},
                flow_status="draft",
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

            # 直接返回实例数据，flow_data中已包含节点和连线信息
            result = instance.to_dict()

            return result

        except Exception as e:
            logger.error(f"获取流程实例详情失败 {instance_id}: {str(e)}")
            return None

    def update_instance(
        self,
        instance_id: str,
        name: str = None,
        description: str = None,
        flow_data: Dict[str, Any] = None,
    ) -> Tuple[bool, str, Optional[FlowInstance]]:
        """
        更新流程实例基本信息

        Args:
            instance_id: 流程实例ID
            name: 新的流程实例名称（可选）
            description: 新的流程描述（可选）
            flow_data: 新的流程数据（可选）

        Returns:
            (是否成功, 消息, 更新后的流程实例对象)
        """
        try:
            # 获取流程实例
            instance = self.get_instance(instance_id)
            if not instance:
                return False, "流程实例不存在", None

            # 检查是否被锁定
            if instance.is_locked:
                return False, "流程实例已锁定，无法修改", None

            # 如果要更新名称，检查名称唯一性
            if name and name != instance.name:
                existing = FlowInstance.query.filter(
                    and_(
                        FlowInstance.name == name,
                        FlowInstance.status == 1,
                        FlowInstance.id != instance_id,
                    )
                ).first()
                if existing:
                    return False, f"流程实例名称 '{name}' 已存在", None

            # 更新基本信息
            updated = False
            if name and name != instance.name:
                instance.name = name
                updated = True
                logger.info(f"更新流程实例名称: {instance_id} -> {name}")

            if description is not None and description != instance.description:
                instance.description = description
                updated = True
                logger.info(f"更新流程实例描述: {instance_id}")

            if flow_data is not None:
                instance.update_flow_data(flow_data)
                updated = True
                logger.info(f"更新流程实例数据: {instance_id}")

            if not updated:
                return True, "没有需要更新的内容", instance

            # 更新修改时间
            instance.update_time = datetime.now()

            db.session.commit()

            logger.info(f"更新流程实例成功: {instance_id}")
            return True, "更新成功", instance

        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error(f"更新流程实例失败: {str(e)}")
            return False, f"数据库错误: {str(e)}", None
        except Exception as e:
            db.session.rollback()
            logger.error(f"更新流程实例失败: {str(e)}")
            return False, f"更新失败: {str(e)}", None

    def update_flow_data(
        self, instance_id: str, flow_data: Dict[str, Any]
    ) -> Tuple[bool, str]:
        """
        更新流程数据

        Args:
            instance_id: 流程实例ID
            flow_data: 流程数据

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

            # 更新流程数据
            instance.update_flow_data(flow_data)

            db.session.commit()

            logger.info(f"更新流程数据成功: {instance_id}")
            return True, "更新成功"

        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error(f"更新流程数据失败: {str(e)}")
            return False, f"数据库错误: {str(e)}"
        except Exception as e:
            db.session.rollback()
            logger.error(f"更新流程数据失败: {str(e)}")
            return False, f"更新失败: {str(e)}"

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

    def unlock_instance(self, instance_id: str, execution_id: str = None) -> Tuple[bool, str]:
        """
        解锁流程实例

        Args:
            instance_id: 流程实例ID
            execution_id: 执行ID（可选，用于释放分布式锁）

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

            # 释放分布式锁（如果提供了execution_id）
            if execution_id:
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

    def list_instances(
        self,
        page: int = 1,
        per_page: int = 20,
        status_filter: str = None,
        search: str = None,
        template_id: str = None,
        sort_by: str = "create_time",
        sort_order: str = "desc",
    ) -> Dict[str, Any]:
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
                        FlowInstance.description.like(search_pattern),
                    )
                )

            # 动态排序
            sort_column = getattr(FlowInstance, sort_by, FlowInstance.create_time)
            if sort_order.lower() == "asc":
                query = query.order_by(sort_column.asc())
            else:
                query = query.order_by(sort_column.desc())

            # 分页
            pagination = query.paginate(page=page, per_page=per_page, error_out=False)

            return {
                "items": [instance.to_dict() for instance in pagination.items],
                "total": pagination.total,
                "page": page,
                "per_page": per_page,
                "pages": pagination.pages,
                "has_prev": pagination.has_prev,
                "has_next": pagination.has_next,
            }

        except Exception as e:
            logger.error(f"获取流程实例列表失败: {str(e)}")
            return {
                "items": [],
                "total": 0,
                "page": page,
                "per_page": per_page,
                "pages": 0,
                "has_prev": False,
                "has_next": False,
            }

    def validate_instance(self, instance_id: str) -> Optional[Dict[str, Any]]:
        """
        验证流程实例

        Args:
            instance_id: 流程实例ID

        Returns:
            验证结果字典或None
        """
        try:
            instance = self.get_instance(instance_id)
            if not instance:
                return None

            errors = []
            warnings = []

            # 从flow_data中获取节点和连线
            flow_data = instance.flow_data or {}
            nodes = flow_data.get("nodes", [])
            edges = flow_data.get("edges", [])

            if not nodes:
                warnings.append("流程中没有节点")
                return {"is_valid": True, "errors": errors, "warnings": warnings}

            # 验证节点
            node_ids = {node.get("id") for node in nodes if node.get("id")}
            for node in nodes:
                node_type = node.get("data", {}).get("type")
                if node_type:
                    # 检查节点类型是否存在
                    type_def = NodeType.query.filter_by(
                        name=node_type, status=1
                    ).first()
                    if not type_def:
                        errors.append(
                            f"节点 {node.get('text', 'Unknown')} 的类型 {node_type} 不存在"
                        )

            # 验证连线
            for edge in edges:
                from_node = edge.get("from")
                to_node = edge.get("to")

                # 检查源节点和目标节点是否存在
                if from_node not in node_ids:
                    errors.append(f"连线的源节点不存在: {from_node}")
                if to_node not in node_ids:
                    errors.append(f"连线的目标节点不存在: {to_node}")

            # 检查循环依赖
            if self._has_cycle_in_flow_data(nodes, edges):
                errors.append("流程中存在循环依赖")

            # 检查孤立节点
            connected_nodes = set()
            for edge in edges:
                connected_nodes.add(edge.get("from"))
                connected_nodes.add(edge.get("to"))

            for node in nodes:
                node_id = node.get("id")
                if node_id not in connected_nodes and len(nodes) > 1:
                    warnings.append(f"节点 {node.get('text', 'Unknown')} 未连接")

            is_valid = len(errors) == 0
            return {"is_valid": is_valid, "errors": errors, "warnings": warnings}

        except Exception as e:
            logger.error(f"验证流程实例失败: {str(e)}")
            return {
                "is_valid": False,
                "errors": [f"验证过程出错: {str(e)}"],
                "warnings": [],
            }

    def _has_cycle_in_flow_data(self, nodes: List[Dict], edges: List[Dict]) -> bool:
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
            graph = {node.get("id"): [] for node in nodes if node.get("id")}
            for edge in edges:
                from_node = edge.get("from")
                to_node = edge.get("to")
                if from_node and to_node and from_node in graph:
                    graph[from_node].append(to_node)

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
                node_id = node.get("id")
                if node_id and node_id not in visited:
                    if dfs(node_id):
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
            instance = self.get_instance(instance_id)
            if not instance:
                return []

            flow_data = instance.flow_data or {}
            nodes = flow_data.get("nodes", [])
            edges = flow_data.get("edges", [])

            # 构建邻接表和入度表
            node_ids = [node.get("id") for node in nodes if node.get("id")]
            graph = {node_id: [] for node_id in node_ids}
            in_degree = {node_id: 0 for node_id in node_ids}

            for edge in edges:
                from_node = edge.get("from")
                to_node = edge.get("to")
                if from_node in graph and to_node in in_degree:
                    graph[from_node].append(to_node)
                    in_degree[to_node] += 1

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
            return []
