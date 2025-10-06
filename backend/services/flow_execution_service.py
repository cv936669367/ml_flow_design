#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Flow execution service for managing workflow executions.
"""

import json
import logging
import threading
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, Future
from sqlalchemy.exc import SQLAlchemyError
from flask import current_app

import pandas as pd
from models import db, FlowInstance, FlowExecution, NodeExecution
from utils.redis_manager import get_redis_manager
from .flow_instance_service import FlowInstanceService
from websocket.events import get_websocket_manager

logger = logging.getLogger(__name__)


class FlowExecutionService:
    """
    流程执行服务类

    提供流程执行、状态管理、进度跟踪等功能
    使用单例模式确保全局只有一个实例
    """

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(FlowExecutionService, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        # 防止重复初始化
        if hasattr(self, "_initialized"):
            return

        self.redis_manager = get_redis_manager()
        self.instance_service = FlowInstanceService()
        self.executor = ThreadPoolExecutor(max_workers=5)  # 线程池
        self.execution_futures = {}  # 执行Future对象
        self._execution_lock = (
            threading.Lock()
        )  # 重命名为_execution_lock避免与类级别的_lock冲突

        # 保存Flask应用实例的引用，用于在线程中访问应用上下文
        self.app = None  # 初始化时设为None，在需要时动态获取

        # 延迟获取WebSocket管理器，避免循环依赖
        self.websocket_manager = None

        self._initialized = True

    def _get_websocket_manager(self):
        """
        获取WebSocket管理器实例，延迟初始化以避免循环依赖
        """
        if self.websocket_manager is None:
            try:
                self.websocket_manager = get_websocket_manager()
            except RuntimeError:
                # WebSocket管理器未初始化时的处理
                logger.warning("WebSocket管理器未初始化，将跳过WebSocket广播")
                return None
        return self.websocket_manager

    def _get_app_instance(self):
        """
        动态获取Flask应用实例

        Returns:
            Flask应用实例或None
        """
        if self.app is None:
            try:
                self.app = current_app._get_current_object()
            except RuntimeError:
                # 如果当前没有应用上下文，尝试从Flask全局获取
                try:
                    from flask import Flask

                    # 获取当前运行的Flask应用实例
                    import flask

                    if hasattr(flask, "g") and hasattr(flask.g, "app"):
                        self.app = flask.g.app
                    else:
                        # 最后的尝试：从全局变量获取
                        import sys

                        for name, obj in sys.modules.items():
                            if hasattr(obj, "app") and isinstance(
                                getattr(obj, "app"), Flask
                            ):
                                self.app = getattr(obj, "app")
                                break
                except Exception:
                    pass
        return self.app

    def start_execution(
        self, instance_id: str, clear_previous: bool = True
    ) -> Tuple[bool, str, Optional[str]]:
        """
        开始执行流程

        Args:
            instance_id: 流程实例ID
            clear_previous: 是否清空之前的执行结果

        Returns:
            (是否成功, 消息, 执行ID)
        """
        try:
            # 获取流程实例
            instance = self.instance_service.get_instance(instance_id)
            if not instance:
                return False, "流程实例不存在", None

            # 验证流程
            is_valid, errors, warnings = self.instance_service.validate_instance(
                instance_id
            )
            if not is_valid:
                return False, f"流程验证失败: {'; '.join(errors)}", None

            # 锁定流程实例
            execution_id = self._generate_execution_id()
            success, message = self.instance_service.lock_instance(
                instance_id, execution_id
            )
            if not success:
                return False, message, None

            try:
                # 创建执行记录
                execution = FlowExecution(
                    instance_id=instance_id, execution_status="pending"
                )
                execution.id = execution_id  # 使用预生成的ID

                db.session.add(execution)
                db.session.commit()

                # 清空之前的执行结果
                if clear_previous:
                    self._clear_previous_execution_data(execution_id)

                # 初始化节点执行记录
                self._initialize_node_executions(instance_id, execution_id)

                # 设置Redis状态
                self.redis_manager.set_execution_status(
                    execution_id,
                    {
                        "status": "pending",
                        "progress": 0,
                        "instance_id": instance_id,
                        "instance_name": instance.name,
                        "start_time": datetime.utcnow().isoformat(),
                    },
                )
                # 确保Flask应用实例可用
                app = self._get_app_instance()
                if app is None:
                    logger.error("无法获取Flask应用实例")
                    return False, "Flask应用实例不可用，无法执行异步任务", None
                else:
                    logger.debug(f"Flask应用实例已可用")

                # 提交异步执行任务
                future = self.executor.submit(self._execute_flow_async, execution_id)
                logger.debug(f"异步任务已提交: {execution_id}")

                # 检查Future对象状态
                logger.debug(
                    f"Future状态 - running: {future.running()}, done: {future.done()}, cancelled: {future.cancelled()}"
                )
                logger.debug(
                    f"线程池状态 - 活跃线程: {self.executor._threads}, 队列大小: {self.executor._work_queue.qsize()}"
                )

                with self._execution_lock:
                    self.execution_futures[execution_id] = future

                # 尝试立即检查Future结果（非阻塞）
                try:
                    import time

                    time.sleep(0.1)  # 等待一小段时间
                    logger.debug(
                        f"0.1秒后Future状态 - running: {future.running()}, done: {future.done()}"
                    )
                    if future.done():
                        try:
                            result = future.result(timeout=0)
                            logger.debug(f"Future执行结果: {result}")
                        except Exception as e:
                            logger.debug(f"Future执行异常: {e}")
                except Exception as debug_e:
                    logger.debug(f"调试代码异常: {debug_e}")

                logger.info(f"开始执行流程: {instance_id} -> {execution_id}")
                return True, "执行已开始", execution_id

            except Exception as e:
                # 如果创建执行记录失败，解锁实例
                self.instance_service.unlock_instance(instance_id, execution_id)
                raise e

        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error(f"开始执行流程失败: {str(e)}")
            return False, f"数据库错误: {str(e)}", None
        except Exception as e:
            db.session.rollback()
            logger.error(f"开始执行流程失败: {str(e)}")
            return False, f"执行失败: {str(e)}", None

    def _generate_execution_id(self) -> str:
        """
        生成执行ID

        Returns:
            执行ID
        """
        import uuid

        return str(uuid.uuid4()).replace("-", "").lower()

    def get_thread_pool_status(self) -> Dict[str, Any]:
        """
        获取线程池状态信息

        Returns:
            线程池状态字典
        """
        max_workers = self.executor._max_workers
        try:
            # 获取线程池基本信息
            total_threads = len(self.executor._threads)  # 线程池中的总线程数
            queue_size = self.executor._work_queue.qsize()

            # 获取当前运行的执行实例（简化版）
            running_executions = []
            with self._execution_lock:
                for execution_id, future in self.execution_futures.items():
                    if future.running():
                        # 获取执行状态
                        status = self.redis_manager.get_execution_status(execution_id)
                        if status:
                            # 获取实例名称
                            instance_id = status.get("instance_id")
                            instance_name = status.get("instance_name", "未命名实例")
                            if instance_id:
                                try:
                                    from models.flow_instances import FlowInstance

                                    # 在应用上下文中查询数据库
                                    app = self._get_app_instance()
                                    if app:
                                        with app.app_context():
                                            instance = FlowInstance.query.get(
                                                instance_id
                                            )
                                            if instance and instance.name:
                                                instance_name = instance.name
                                    else:
                                        logger.warning(
                                            "Flask应用实例未初始化，无法查询实例名称"
                                        )
                                except Exception as e:
                                    logger.error(f"获取实例名称失败: {str(e)}")
                                    pass

                            running_executions.append(
                                {
                                    "instance_id": instance_id,
                                    "execution_id": execution_id,
                                    "instance_name": instance_name,
                                    "progress": int(status.get("progress", 0)),
                                }
                            )

            # current_threads 表示正在运行任务的线程数（即正在运行的任务数量）
            current_threads = len(running_executions)
            # 计算使用率（基于正在运行的任务数量）
            usage_rate = (current_threads / max_workers) * 100 if max_workers > 0 else 0

            return {
                "max_workers": max_workers,
                "current_threads": current_threads,  # 正在运行的任务数
                "total_threads": total_threads,  # 线程池中的总线程数
                "queue_size": queue_size,
                "usage_rate": round(usage_rate, 2),
                "running_executions": running_executions,
                "total_executions": len(self.execution_futures),
                "timestamp": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            logger.error(f"获取线程池状态失败: {str(e)}")
            return {
                "max_workers": max_workers,
                "current_threads": 0,
                "queue_size": 0,
                "usage_rate": 0,
                "running_executions": [],
                "total_executions": 0,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat(),
            }

    def _clear_previous_execution_data(self, execution_id: str):
        """
        清空之前的执行数据

        Args:
            execution_id: 执行ID
        """
        try:
            # 清空Redis中的变量和状态
            self.redis_manager.clear_execution_variables(execution_id)

            # 清空数据库中的节点执行记录
            NodeExecution.query.filter_by(execution_id=execution_id).delete()
            db.session.commit()

            logger.debug(f"清空执行数据: {execution_id}")
        except Exception as e:
            logger.error(f"清空执行数据失败: {str(e)}")
            db.session.rollback()

    def _initialize_node_executions(self, instance_id: str, execution_id: str):
        """
        初始化节点执行记录

        Args:
            instance_id: 流程实例ID
            execution_id: 执行ID
        """
        try:
            # 从FlowInstance的flow_data中获取节点
            instance = FlowInstance.query.get(instance_id)
            if not instance or not instance.flow_data:
                raise Exception(f"流程实例不存在或无数据: {instance_id}")

            nodes = instance.flow_data.get("nodes", [])

            for node in nodes:
                node_execution = NodeExecution(
                    execution_id=execution_id,
                    node_canvas_id=node["id"],
                    node_status="pending",
                )
                db.session.add(node_execution)
                # 更新Redis状态
                node_pending_data = {
                    "status": "pending",
                    "node_type": node["data"]["type"],
                    "label": node.get("text", node["data"]["type"]),
                    "category": node["data"]["category"],
                }
                # 设置Redis状态
                self.redis_manager.set_node_status(
                    node["id"], execution_id, node_pending_data
                )

                # WebSocket广播：节点初始化状态
                websocket_manager = self._get_websocket_manager()
                logger.info(f"WebSocket管理器状态: {websocket_manager is not None}")
                if websocket_manager:
                    logger.info(
                        f"广播节点初始化状态: node_id={node['id']}, execution_id={execution_id}, instance_id={instance_id}, status=pending"
                    )
                    websocket_manager.broadcast_node_status_update(
                        node["id"], execution_id, node_pending_data, instance_id
                    )
                else:
                    logger.error("WebSocket管理器未初始化，无法广播节点状态")

            db.session.commit()
            logger.debug(f"初始化节点执行记录: {len(nodes)} 个节点")

        except Exception as e:
            logger.error(f"初始化节点执行记录失败: {str(e)}")
            raise e

    def _execute_flow_async(self, execution_id: str):
        """
        异步执行流程

        Args:
            execution_id: 执行ID
        """
        logger.debug(f"_execute_flow_async 开始执行 - execution_id: {execution_id}")
        logger.debug(f"当前线程ID: {threading.current_thread().ident}")
        logger.debug(f"当前线程名称: {threading.current_thread().name}")

        try:
            logger.debug("准备进入Flask应用上下文...")
            # 检查应用实例是否可用
            app = self._get_app_instance()
            if app is None:
                logger.error(f"Flask应用实例不可用，无法执行异步任务: {execution_id}")
                return

            # 使用保存的Flask应用实例创建应用上下文
            with app.app_context():
                try:
                    # WebSocket管理器通过延迟初始化获取
                    logger.debug("WebSocket管理器将在需要时获取")

                    execution = FlowExecution.query.get(execution_id)
                    instance = self.instance_service.get_instance(execution.instance_id)
                    if not execution:
                        logger.error(f"执行记录不存在: {execution_id}")
                        return

                    # 开始执行
                    execution.start_execution()
                    db.session.commit()

                    # 更新Redis状态
                    status_data = {
                        "status": "running",
                        "progress": 0,
                        "instance_id": execution.instance_id,
                        "instance_name": instance.name,
                        "start_time": execution.start_time.isoformat(),
                    }
                    self.redis_manager.set_execution_status(execution_id, status_data)

                    # 广播流程开始状态
                    if execution:
                        websocket_manager = self._get_websocket_manager()
                        if websocket_manager:
                            websocket_manager.broadcast_flow_status_update(
                                execution.instance_id,
                                {
                                    "status": "running",
                                    "message": "流程开始执行",
                                    "timestamp": datetime.now().isoformat(),
                                },
                            )

                    # 获取执行顺序
                    execution_order = self.instance_service.get_execution_order(
                        execution.instance_id
                    )

                    total_nodes = len(execution_order)

                    execution.add_log(f"开始执行流程，共 {total_nodes} 个节点")

                    # 按顺序执行节点
                    completed_nodes = 0
                    for i, node_id in enumerate(execution_order):
                        try:
                            # 检查是否被取消
                            current_status = self.redis_manager.get_execution_status(
                                execution_id
                            )
                            if (
                                current_status
                                and current_status.get("status") == "cancelled"
                            ):
                                execution.cancel_execution()
                                db.session.commit()
                                return

                            # 执行节点
                            success, message = self._execute_single_node(
                                execution_id=execution_id, node_id=node_id, exec_num=i
                            )

                            if success:
                                completed_nodes += 1
                                progress = int((completed_nodes / total_nodes) * 100)

                                # 更新进度
                                execution.update_progress(progress, node_id)
                                progress_data = {
                                    "status": "running",
                                    "progress": progress,
                                    "current_node": node_id,
                                    "instance_id": execution.instance_id,
                                }
                                self.redis_manager.set_execution_status(
                                    execution_id, progress_data
                                )

                                # WebSocket广播：进度更新
                                websocket_manager = self._get_websocket_manager()
                                if websocket_manager:
                                    websocket_manager.broadcast_flow_status_update(
                                        execution.instance_id, progress_data
                                    )

                                execution.add_log(
                                    f"节点执行成功: {node_id} ({completed_nodes}/{total_nodes})"
                                )
                            else:
                                # 节点执行失败，终止流程
                                execution.fail_execution(
                                    f"节点 {node_id} 执行失败: {message}"
                                )
                                db.session.commit()

                                error_data = {
                                    "status": "error",
                                    "progress": int(
                                        (completed_nodes / total_nodes) * 100
                                    ),
                                    "current_node": node_id,
                                    "instance_id": execution.instance_id,
                                    "error": f"节点 {node_id} 执行失败: {message}",
                                }
                                self.redis_manager.set_execution_status(
                                    execution_id, error_data
                                )

                                # WebSocket广播：执行失败
                                websocket_manager = self._get_websocket_manager()
                                if websocket_manager:
                                    websocket_manager.broadcast_flow_status_update(
                                        execution.instance_id, error_data
                                    )
                                return

                        except Exception as e:
                            logger.error(f"执行节点失败 {node_id}: {str(e)}")
                            execution.fail_execution(
                                f"节点 {node_id} 执行异常: {str(e)}"
                            )
                            db.session.commit()

                            exception_data = {
                                "status": "error",
                                "progress": int((completed_nodes / total_nodes) * 100),
                                "current_node": node_id,
                                "instance_id": execution.instance_id,
                                "error": str(e),
                            }
                            self.redis_manager.set_execution_status(
                                execution_id, exception_data
                            )

                            # WebSocket广播：执行异常
                            websocket_manager = self._get_websocket_manager()
                            if websocket_manager:
                                websocket_manager.broadcast_flow_status_update(
                                    execution.instance_id, exception_data
                                )
                            return

                    # 执行完成
                    execution.complete_execution()
                    db.session.commit()

                    completed_data = {
                        "status": "completed",
                        "progress": 100,
                        "instance_id": execution.instance_id,
                        "end_time": execution.end_time.isoformat(),
                    }
                    self.redis_manager.set_execution_status(
                        execution_id, completed_data
                    )

                    # WebSocket广播：执行完成
                    websocket_manager = self._get_websocket_manager()
                    if websocket_manager:
                        websocket_manager.broadcast_flow_status_update(
                            execution.instance_id, completed_data
                        )

                    execution.add_log("流程执行完成")
                    logger.info(f"流程执行完成: {execution_id}")

                except Exception as e:
                    logger.error(f"流程执行异常: {str(e)}")
                    try:
                        execution = FlowExecution.query.get(execution_id)
                        if execution:
                            execution.fail_execution(f"流程执行异常: {str(e)}")
                            db.session.commit()

                            flow_error_data = {
                                "status": "error",
                                "instance_id": execution.instance_id,
                                "error": str(e),
                            }
                            self.redis_manager.set_execution_status(
                                execution_id, flow_error_data
                            )

                            # WebSocket广播：流程执行异常
                            websocket_manager = self._get_websocket_manager()
                            if websocket_manager:
                                websocket_manager.broadcast_flow_status_update(
                                    execution.instance_id, flow_error_data
                                )
                    except Exception:
                        pass
                finally:
                    # 解锁流程实例
                    try:
                        execution = FlowExecution.query.get(execution_id)
                        if execution:
                            self.instance_service.unlock_instance(
                                execution.instance_id, execution_id
                            )
                    except Exception:
                        pass
        except Exception as outer_e:
            logger.error(
                f"=== _execute_flow_async 外层异常捕获 - execution_id: {execution_id} ==="
            )
            logger.error(f"异常类型: {type(outer_e).__name__}")
            logger.error(f"异常信息: {str(outer_e)}")
            import traceback

            logger.error(f"异常堆栈: {traceback.format_exc()}")
            logger.error(f"_execute_flow_async 执行失败: {str(outer_e)}")
        finally:
            print(
                f"=== _execute_flow_async 执行结束 - execution_id: {execution_id} ==="
            )
            # 清理Future对象
            with self._execution_lock:
                self.execution_futures.pop(execution_id, None)

    def _execute_single_node(
        self, execution_id: str, node_id: str, exec_num: int, is_redo: bool = False
    ) -> Tuple[bool, str]:
        """
        执行单个节点

        使用分布式锁防止同一节点在同一次流程执行中被重复执行

        Args:
            execution_id: 执行ID
            node_id: 节点ID
            exec_num: 执行次数
            is_redo: 是否重新执行

        Returns:
            是否执行成功
        """
        # 节点执行锁的键
        lock_key = f"node_execution:{execution_id}:{node_id}"

        try:
            # 获取节点执行锁
            # 尝试获取节点执行锁（防止重复执行）
            if not self.redis_manager.acquire_lock(lock_key, execution_id, timeout=300):
                logger.warning(f"节点 {node_id} 正在执行中或已执行完成，跳过重复执行")
                return (
                    True,
                    "节点已在执行中或已完成，跳过重复执行",
                )  # 返回True表示不需要重复执行

            try:
                # 获取节点执行记录
                node_execution = NodeExecution.query.filter_by(
                    execution_id=execution_id, node_canvas_id=node_id
                ).first()

                if not node_execution:
                    logger.error(f"节点执行记录不存在: {node_id}")
                    return False, f"节点执行记录不存在: {node_id}"

                # 检查节点是否已经执行过
                if node_execution.node_status == "success" and not is_redo:
                    logger.debug(f"节点 {node_id} 已执行成功，跳过重复执行")
                    return True, "节点已执行成功，跳过重复执行"

                # 获取节点信息
                execution = FlowExecution.query.get(execution_id)
                if not execution:
                    logger.error(f"执行记录不存在: {execution_id}")
                    return False, f"执行记录不存在: {execution_id}"

                instance = FlowInstance.query.get(execution.instance_id)
                if not instance or not instance.flow_data:
                    logger.error(f"流程实例不存在或无数据: {execution.instance_id}")
                    return False, f"流程实例不存在或无数据: {execution.instance_id}"

                # 从flow_data中查找节点
                nodes = instance.flow_data.get("nodes", [])
                node = next((n for n in nodes if n["id"] == node_id), None)
                node_data = node["data"]
                if not node:
                    logger.error(f"节点不存在: {node_id}")
                    return False, f"节点不存在: {node_id}"

                # 检查节点依赖
                if not self._check_node_dependencies(execution_id, node_id):
                    logger.debug(f"节点依赖未满足: {node_id}")
                    return False, f"节点依赖未满足: {node_id}"

                # 开始执行节点
                input_data = self._resolve_node_inputs(execution_id, node_id)
                node_execution.start_execution(input_data, exec_num)
                # 更新Redis状态
                node_running_data = {
                    "status": "running",
                    "start_time": node_execution.start_time.isoformat(),
                    "node_type": node["data"]["type"],
                    "label": node.get("text", node["data"]["type"]),
                    "category": node["data"]["category"],
                }
                self.redis_manager.set_node_status(
                    node_id, execution_id, node_running_data
                )
                # WebSocket广播：节点开始执行
                websocket_manager = self._get_websocket_manager()
                if websocket_manager:
                    websocket_manager.broadcast_node_status_update(
                        node_id, execution_id, node_running_data, execution.instance_id
                    )
                node_execution.add_log(
                    f"开始执行节点: {node.get('text', node['data']['type'])} ({node_data['type']})"
                )
                logger.info(
                    f"开始执行节点: {node_id} ({node.get('text', node['data']['type'])})"
                )

                # 调用节点执行引擎执行具体逻辑
                from services.node_execution_engine import get_node_execution_engine

                engine = get_node_execution_engine()

                # 从node对象中提取参数
                node_type = node["data"]["type"]
                node_label = node.get("text", node_type)

                # 获取配置数据并进行类型检查
                node_config = node["data"].get("config", {})
                node_options = node["data"].get("options", {})

                # 类型检查和日志记录
                logger.debug(
                    f"节点 {node_id} 配置数据类型: config={type(node_config)}, options={type(node_options)}"
                )

                # 确保都是字典类型才进行合并
                if not isinstance(node_config, dict):
                    logger.warning(
                        f"节点 {node_id} 的config不是字典类型: {type(node_config)}, 使用空字典"
                    )
                    node_config = {}

                if not isinstance(node_options, dict):
                    logger.warning(
                        f"节点 {node_id} 的options不是字典类型: {type(node_options)}, 使用空字典"
                    )
                    node_options = {}

                # 安全合并配置，config优先级更高
                merged_options = {**node_options, **node_config}
                logger.debug(f"节点 {node_id} 合并后的配置: {merged_options}")

                success, message, output_data = engine.execute_node(
                    node_id,
                    node_type,
                    node_label,
                    input_data,
                    merged_options,
                    execution_id,
                )

                if success:
                    # 完成执行
                    node_execution.complete_execution(output_data)
                    db.session.commit()

                    # 保存输出到Redis变量池
                    logger.debug(
                        f"节点 {node_id} 输出数据类型和键: {type(output_data)}, 键: {list(output_data.keys()) if isinstance(output_data, dict) else 'N/A'}"
                    )
                    # 记录每个输出端口的数据类型
                    if isinstance(output_data, dict):
                        for key, value in output_data.items():
                            logger.debug(
                                f"节点 {node_id} 输出端口 {key}: 类型={type(value)}, 是否DataFrame={isinstance(value, pd.DataFrame)}"
                            )
                            if (
                                isinstance(value, dict)
                                and "bucket" in value
                                and "object_name" in value
                            ):
                                logger.debug(
                                    f"节点 {node_id} 输出端口 {key}: MinIO引用 -> {value['object_name']}"
                                )

                    self.redis_manager.set_node_variables(
                        execution_id, node_id, output_data
                    )

                    # 更新Redis状态
                    # 计算执行时长
                    duration_seconds = (
                        node_execution.end_time - node_execution.start_time
                    ).total_seconds()
                    duration_minutes = int(duration_seconds // 60)
                    duration_remaining_seconds = int(duration_seconds % 60)
                    duration_formatted = (
                        f"{duration_minutes}:{duration_remaining_seconds:02d}"
                    )

                    node_success_data = {
                        "status": "success",
                        "message": message,
                        "start_time": node_execution.start_time.isoformat(),
                        "end_time": node_execution.end_time.isoformat(),
                        "duration": duration_formatted,
                        "node_type": node["data"]["type"],
                        "label": node.get("text", node["data"]["type"]),
                        "category": node["data"]["category"],
                        "exec_num": exec_num + 1,
                        "output": output_data,
                    }
                    self.redis_manager.set_node_status(
                        node_id, execution_id, node_success_data
                    )

                    # WebSocket广播：节点执行成功
                    websocket_manager = self._get_websocket_manager()
                    if websocket_manager:
                        websocket_manager.broadcast_node_status_update(
                            node_id,
                            execution_id,
                            node_success_data,
                            execution.instance_id,
                        )

                    node_execution.add_log(
                        f"节点执行成功: {node.get('text', node['data']['type'])}"
                    )
                    logger.info(
                        f"节点执行成功: {node_id} ({node.get('text', node['data']['type'])})"
                    )
                    return (
                        True,
                        f"节点执行成功: {node.get('text', node['data']['type'])}",
                    )

                else:
                    # 执行失败
                    node_execution.fail_execution(message)
                    db.session.commit()

                    # 更新Redis状态
                    node_error_data = {"status": "error", "error": message}
                    self.redis_manager.set_node_status(
                        node_id, execution_id, node_error_data
                    )

                    # WebSocket广播：节点执行失败
                    websocket_manager = self._get_websocket_manager()
                    if websocket_manager:
                        websocket_manager.broadcast_node_status_update(
                            node_id,
                            execution_id,
                            node_error_data,
                            execution.instance_id,
                        )

                    node_execution.add_log(f"{message}")
                    logger.error(f"{node_id} - {message}")
                    return False, f"{message}"

            finally:
                # 释放节点执行锁
                self.redis_manager.release_lock(lock_key, execution_id)

        except Exception as e:
            logger.error(f"执行节点异常 {node_id}: {str(e)}")

            try:
                # 释放锁
                self.redis_manager.release_lock(lock_key, execution_id)

                # 更新执行记录
                node_execution = NodeExecution.query.filter_by(
                    execution_id=execution_id, node_canvas_id=node_id
                ).first()

                if node_execution:
                    node_execution.fail_execution(str(e))
                    db.session.commit()

                    # 更新Redis状态
                    node_exception_data = {"status": "error", "error": str(e)}
                    self.redis_manager.set_node_status(
                        node_id, execution_id, node_exception_data
                    )

                    # WebSocket广播：节点执行异常
                    websocket_manager = self._get_websocket_manager()
                    if websocket_manager:
                        websocket_manager.broadcast_node_status_update(
                            node_id,
                            execution_id,
                            node_exception_data,
                            execution.instance_id,
                        )
            except Exception:
                pass

            return False, f"节点执行异常: {str(e)}"

    def _check_node_dependencies(self, execution_id: str, node_id: str) -> bool:
        """
        检查节点依赖是否满足

        关键逻辑：即使参数不是必需的，但如果有连线连接，就必须等待所有连接的节点执行完成

        Args:
            execution_id: 执行ID
            node_id: 节点ID

        Returns:
            依赖是否满足
        """
        try:
            # 获取输入连线
            execution = FlowExecution.query.get(execution_id)
            if not execution:
                return True

            instance = FlowInstance.query.get(execution.instance_id)
            if not instance or not instance.flow_data:
                return True

            # 从flow_data中筛选目标节点的输入连线
            edges = instance.flow_data.get("edges", [])
            incoming_edges = [edge for edge in edges if edge.get("to") == node_id]

            # 如果没有输入连线，则可以执行
            if not incoming_edges:
                return True

            # 检查所有有连线的输入节点是否已完成（不管参数是否必需）
            for edge in incoming_edges:
                # 检查源节点是否已完成执行
                source_execution = NodeExecution.query.filter_by(
                    execution_id=execution_id, node_canvas_id=edge.get("from")
                ).first()

                # 源节点必须执行成功
                if not source_execution or source_execution.node_status != "success":
                    logger.debug(
                        f"节点 {node_id} 等待依赖节点 {edge.get('from')} 完成执行"
                    )
                    return False

                # 检查源节点的输出数据是否可用
                source_output = self.redis_manager.get_node_variables(
                    execution_id, edge.get("from")
                )
                if not source_output:
                    logger.debug(
                        f"节点 {node_id} 等待依赖节点 {edge.get('from')} 的输出数据"
                    )
                    return False

                # 检查具体的输出端口（flow_data中的边结构可能不包含is_required字段）
                from_port = edge.get("fromPort")
                to_port = edge.get("toPort")
                logger.debug(
                    f"检查端口: {edge.get('from')}.{from_port} -> {node_id}.{to_port}"
                )
                logger.debug(f"源节点输出数据键: {list(source_output.keys())}")
                if from_port and from_port not in source_output:
                    logger.debug(
                        f"节点 {node_id} 缺少必需输入: {to_port} (来自 {edge.get('from')}.{from_port})"
                    )
                    return False

            logger.debug(f"节点 {node_id} 的所有依赖都已满足")
            return True

        except Exception as e:
            logger.error(f"检查节点依赖失败: {str(e)}")
            return False

    def _resolve_node_inputs(self, execution_id: str, node_id: str) -> Dict[str, Any]:
        """
        解析节点输入数据

        从所有连接的源节点获取输出数据，支持多入参连接一个出参的特殊节点

        Args:
            execution_id: 执行ID
            node_id: 节点ID

        Returns:
            输入数据字典
        """
        try:
            input_data = {}

            # 获取输入连线
            execution = FlowExecution.query.get(execution_id)
            if not execution:
                return {}

            instance = FlowInstance.query.get(execution.instance_id)
            if not instance or not instance.flow_data:
                return {}

            # 从flow_data中筛选目标节点的输入连线
            edges = instance.flow_data.get("edges", [])
            incoming_edges = [edge for edge in edges if edge.get("to") == node_id]

            # 按目标端口分组，支持多个源连接到同一个目标端口
            port_connections = {}
            for edge in incoming_edges:
                target_port = edge.get("toPort")
                if target_port not in port_connections:
                    port_connections[target_port] = []
                port_connections[target_port].append(edge)

            for target_port, edges in port_connections.items():
                if len(edges) == 1:
                    # 单一连接
                    edge = edges[0]
                    source_output = self.redis_manager.get_node_variables(
                        execution_id, edge.get("from")
                    )

                    logger.debug(
                        f"节点 {node_id} 从源节点 {edge.get('from')} 获取的输出数据: {type(source_output)}, 键: {list(source_output.keys()) if isinstance(source_output, dict) else 'N/A'}"
                    )

                    source_port = edge.get("fromPort")
                    if source_output and source_port in source_output:
                        source_data = source_output[source_port]
                        logger.debug(
                            f"节点 {node_id} 获取输入 {target_port} 来自 {edge.get('from')}.{source_port}, 数据类型: {type(source_data)}"
                        )
                        if (
                            isinstance(source_data, dict)
                            and "bucket" in source_data
                            and "object_name" in source_data
                        ):
                            logger.debug(
                                f"节点 {node_id} 输入端口 {target_port}: 接收到MinIO引用 -> {source_data['object_name']}"
                            )
                        input_data[target_port] = source_data
                        logger.debug(
                            f"节点 {node_id} 获取输入 {target_port} 来自 {edge.get('from')}.{source_port}"
                        )

            logger.debug(
                f"节点 {node_id} 输入数据解析完成，共 {len(input_data)} 个输入端口"
            )
            return input_data

        except Exception as e:
            logger.error(f"解析节点输入失败: {str(e)}")
            return {}

    def stop_execution(self, execution_id: str) -> Tuple[bool, str]:
        """
        停止流程执行

        Args:
            execution_id: 执行ID

        Returns:
            (是否成功, 消息)
        """
        try:
            execution = FlowExecution.query.get(execution_id)
            if not execution:
                return False, "执行记录不存在"

            if execution.execution_status not in ["pending", "running"]:
                return False, "执行已完成或已停止"

            # 设置取消状态
            self.redis_manager.set_execution_status(
                execution_id,
                {"status": "cancelled", "instance_id": execution.instance_id},
            )

            # 取消Future任务
            with self._execution_lock:
                future = self.execution_futures.get(execution_id)
                if future and not future.done():
                    future.cancel()

            execution.cancel_execution()
            execution.add_log("流程执行已取消")
            db.session.commit()

            # 解锁流程实例
            self.instance_service.unlock_instance(execution.instance_id, execution_id)

            logger.info(f"停止流程执行: {execution_id}")
            return True, "执行已停止"

        except Exception as e:
            logger.error(f"停止流程执行失败: {str(e)}")
            return False, f"停止失败: {str(e)}"

    def get_execution_status(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """
        获取执行状态

        Args:
            execution_id: 执行ID

        Returns:
            执行状态信息
        """
        try:
            # 优先从Redis获取实时状态
            redis_status = self.redis_manager.get_execution_status(execution_id)

            # 从数据库获取详细信息
            execution = FlowExecution.query.get(execution_id)
            if not execution:
                return None

            result = execution.to_dict()

            # 合并Redis状态
            if redis_status:
                result.update(redis_status)

            # 获取节点执行状态
            node_executions = NodeExecution.query.filter_by(
                execution_id=execution_id
            ).all()
            result["node_executions"] = [ne.to_dict() for ne in node_executions]

            return result

        except Exception as e:
            logger.error(f"获取执行状态失败: {str(e)}")
            return None

    def execute_single_node(
        self,
        instance_id: str,
        execution_id: str,
        node_id: str,
        validate_inputs: bool = True,
    ) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """
        执行单个节点

        Args:
            instance_id: 流程实例ID
            execution_id: 执行ID
            node_id: 节点ID
            validate_inputs: 是否验证输入约束

        Returns:
            (是否成功, 消息, 输出数据)
        """
        try:
            # 获取执行记录和实例
            execution = FlowExecution.query.get(execution_id)
            if not execution:
                logger.error(f"执行记录不存在: {execution_id}")
                return False, "执行记录不存在", None

            instance = self.instance_service.get_instance(execution.instance_id)
            if not instance:
                logger.error(f"流程实例不存在: {execution.instance_id}")
                return False, "流程实例不存在", None

            # 从flow_data中查找节点
            nodes = instance.flow_data.get("nodes", [])
            node = next((n for n in nodes if n["id"] == node_id), None)
            if not node:
                logger.error(f"节点不存在: {node_id}")
                return False, "节点不存在", None

            # 验证输入约束（如果需要）
            if validate_inputs:
                # 检查必需的输入是否已连接
                edges = instance.flow_data.get("edges", [])
                node_inputs = node.get("data", {}).get("inputs", [])

                for input_param in node_inputs:
                    if input_param.get("required", False):
                        # 检查是否有连线连接到这个输入
                        has_connection = any(
                            edge.get("to") == node_id
                            and edge.get("toPort") == input_param.get("name")
                            for edge in edges
                        )
                        if not has_connection:
                            error_msg = (
                                f"必需输入参数 '{input_param.get('name')}' 未连接"
                            )
                            logger.warning(error_msg)
                            return False, error_msg, None

            # 检查是否被取消
            current_status = self.redis_manager.get_execution_status(execution_id)
            if current_status and current_status.get("status") == "cancelled":
                execution.cancel_execution()
                db.session.commit()
                return False, "执行已被取消", None

            # 确保节点执行记录存在
            node_execution = NodeExecution.query.filter_by(
                execution_id=execution_id, node_canvas_id=node_id
            ).first()

            if not node_execution:
                # 创建节点执行记录
                node_execution = NodeExecution(
                    execution_id=execution_id,
                    node_canvas_id=node_id,
                    node_status="pending",
                )
                db.session.add(node_execution)
                db.session.commit()

                # 初始化Redis状态
                node_pending_data = {
                    "status": "pending",
                    "node_type": node["data"]["type"],
                    "label": node.get("data", {}).get("label", node["data"]["type"]),
                    "category": node["data"].get("category", "unknown"),
                }
                self.redis_manager.set_node_status(
                    node_id, execution_id, node_pending_data
                )

            # 执行节点（调用实际的节点执行逻辑）
            try:
                # 调用_execute_single_node方法执行节点
                success, message = self._execute_single_node(
                    execution_id=execution_id, node_id=node_id, exec_num=0
                )

                if success:
                    # 从Redis获取节点的输出数据
                    node_variables = self.redis_manager.get_node_variables(
                        execution_id, node_id
                    )

                    output_data = {
                        "result": message,
                        "timestamp": datetime.utcnow().isoformat(),
                        "node_type": node["data"]["type"],
                        "label": node.get("data", {}).get(
                            "label", node["data"]["type"]
                        ),
                        "execution_type": "single",
                        "node_id": node_id,
                        "variables": node_variables or {},
                    }

                    logger.info(f"单节点执行成功: {node_id}")
                    return True, message, output_data
                else:
                    logger.error(f"单节点执行失败: {node_id}, 错误: {message}")
                    return False, message, None

            except Exception as node_exec_error:
                logger.error(f"节点执行失败: {node_id}, 错误: {str(node_exec_error)}")
                return False, f"节点执行失败: {str(node_exec_error)}", None

        except Exception as e:
            logger.error(f"单节点执行失败: {str(e)}")
            return False, f"执行失败: {str(e)}", None

    def execute_previous_nodes(
        self, instance_id: str, node_id: str, validate_inputs: bool = True
    ) -> str:
        """
        执行指定节点的所有前置节点，不包括指定节点本身

        Args:
            instance_id: 流程实例ID
            node_id: 目标节点ID
            validate_inputs: 是否验证输入约束

        Returns:
            执行ID
        """
        try:
            # 获取流程实例
            instance = FlowInstance.query.get(instance_id)
            if not instance or not instance.flow_data:
                raise ValueError("流程实例不存在或无数据")

            # 获取前置节点，不包括目标节点本身
            nodes_to_execute = self._get_previous_nodes(instance.flow_data, node_id)

            # 创建执行记录
            execution_id = self._generate_execution_id()
            execution = FlowExecution(
                id=execution_id,
                instance_id=instance_id,
                execution_status="running",
                start_time=datetime.utcnow(),
                current_node_id=node_id,  # 使用current_node_id存储目标节点
            )
            db.session.add(execution)
            db.session.commit()

            # 初始化节点执行记录
            self._initialize_node_executions(instance_id, execution_id)

            # 设置Redis状态
            self.redis_manager.set_execution_status(
                execution_id,
                {
                    "status": "running",
                    "progress": 0,
                    "instance_id": instance_id,
                    "instance_name": instance.name,
                    "start_time": datetime.utcnow().isoformat(),
                    "execution_mode": "previous_nodes",
                    "target_node_id": node_id,
                    "nodes_to_execute": nodes_to_execute,
                },
            )

            # 确保Flask应用实例可用
            app = self._get_app_instance()
            if app is None:
                logger.error("无法获取Flask应用实例")
                raise RuntimeError("Flask应用实例不可用，无法执行异步任务")

            # 使用专门的前置节点执行方法
            future = self.executor.submit(
                self._execute_previous_nodes_async, execution_id, nodes_to_execute
            )

            with self._execution_lock:
                self.execution_futures[execution_id] = future

            logger.info(
                f"开始执行前置节点: {execution_id}, 目标节点: {node_id}, 执行节点: {nodes_to_execute}"
            )
            return execution_id

        except Exception as e:
            logger.error(f"执行前置节点失败: {str(e)}")
            # 尝试解锁流程实例
            try:
                self.instance_service.unlock_instance(instance_id, execution_id)
                logger.info(f"已解锁流程实例: {instance_id}")
            except Exception as unlock_error:
                logger.error(
                    f"解锁流程实例失败: {instance_id}, 错误: {str(unlock_error)}"
                )
            raise

    def _get_previous_nodes(self, flow_data: Dict[str, Any], node_id: str) -> List[str]:
        """
        获取指定节点的所有前置节点（按拓扑顺序）

        Args:
            flow_data: 流程数据
            node_id: 目标节点ID

        Returns:
            前置节点ID列表（按拓扑顺序）
        """
        try:
            nodes = flow_data.get("nodes", [])
            node_ids = [node["id"] for node in nodes]

            # 获取完整的拓扑排序
            topological_order = self._topological_sort(flow_data, node_ids)

            # 找到目标节点的位置，返回它之前的所有节点
            if node_id in topological_order:
                target_index = topological_order.index(node_id)
                return topological_order[:target_index]
            else:
                logger.warning(f"目标节点 {node_id} 不在流程中")
                return []

        except Exception as e:
            logger.error(f"获取前置节点失败: {str(e)}")
            return []

    def _topological_sort(
        self, flow_data: Dict[str, Any], node_ids: List[str]
    ) -> List[str]:
        """
        对指定节点进行拓扑排序

        Args:
            flow_data: 流程数据
            node_ids: 需要排序的节点ID列表

        Returns:
            排序后的节点ID列表
        """
        try:
            edges = flow_data.get("edges", [])

            # 构建子图的邻接表和入度表
            graph = {node_id: [] for node_id in node_ids}
            in_degree = {node_id: 0 for node_id in node_ids}

            for edge in edges:
                from_node = edge.get("from")
                to_node = edge.get("to")
                if from_node in node_ids and to_node in node_ids:
                    graph[from_node].append(to_node)
                    in_degree[to_node] += 1

            # Kahn算法进行拓扑排序
            queue = [node_id for node_id in node_ids if in_degree[node_id] == 0]
            result = []

            while queue:
                current = queue.pop(0)
                result.append(current)

                for neighbor in graph[current]:
                    in_degree[neighbor] -= 1
                    if in_degree[neighbor] == 0:
                        queue.append(neighbor)

            return result

        except Exception as e:
            logger.error(f"拓扑排序失败: {str(e)}")
            return node_ids

    def _execute_previous_nodes_async(
        self, execution_id: str, nodes_to_execute: List[str]
    ):
        """
        异步执行指定的节点列表（previous_nodes模式）

        Args:
            execution_id: 执行ID
            nodes_to_execute: 需要执行的节点列表
        """
        try:
            app = self._get_app_instance()
            with app.app_context():
                execution = FlowExecution.query.get(execution_id)
                if not execution:
                    logger.error(f"执行记录不存在: {execution_id}")
                    return

                instance = FlowInstance.query.get(execution.instance_id)
                if not instance:
                    logger.error(f"流程实例不存在: {execution.instance_id}")
                    return

                try:
                    # 设置执行状态
                    status_data = {
                        "status": "running",
                        "progress": 0,
                        "instance_id": execution.instance_id,
                        "instance_name": instance.name,
                        "start_time": datetime.utcnow().isoformat(),
                        "execution_mode": "previous_nodes",
                    }
                    self.redis_manager.set_execution_status(execution_id, status_data)

                    # 广播流程开始状态
                    websocket_manager = self._get_websocket_manager()
                    if websocket_manager:
                        websocket_manager.broadcast_flow_status_update(
                            execution.instance_id,
                            {
                                "status": "running",
                                "message": "前置节点开始执行",
                                "timestamp": datetime.now().isoformat(),
                            },
                        )

                    total_nodes = len(nodes_to_execute)
                    execution.add_log(f"开始执行前置节点，共 {total_nodes} 个节点")

                    # 按顺序执行节点
                    completed_nodes = 0
                    for i, node_id in enumerate(nodes_to_execute):
                        try:
                            # 检查是否被取消
                            current_status = self.redis_manager.get_execution_status(
                                execution_id
                            )
                            if (
                                current_status
                                and current_status.get("status") == "cancelled"
                            ):
                                execution.cancel_execution()
                                db.session.commit()
                                # 解锁流程实例
                                try:
                                    self.instance_service.unlock_instance(
                                        execution.instance_id, execution_id
                                    )
                                    logger.info(
                                        f"流程被取消，已解锁流程实例: {execution.instance_id}"
                                    )
                                except Exception as unlock_error:
                                    logger.error(
                                        f"解锁流程实例失败: {execution.instance_id}, 错误: {str(unlock_error)}"
                                    )
                                return

                            # 执行节点
                            success, message = self._execute_single_node(
                                execution_id=execution_id, node_id=node_id, exec_num=i
                            )

                            if success:
                                completed_nodes += 1
                                progress = int((completed_nodes / total_nodes) * 100)

                                # 更新进度
                                execution.update_progress(progress, node_id)
                                progress_data = {
                                    "status": "running",
                                    "progress": progress,
                                    "current_node": node_id,
                                    "instance_id": execution.instance_id,
                                }
                                self.redis_manager.set_execution_status(
                                    execution_id, progress_data
                                )

                                # WebSocket广播：进度更新
                                if websocket_manager:
                                    websocket_manager.broadcast_flow_status_update(
                                        execution.instance_id, progress_data
                                    )

                                execution.add_log(
                                    f"节点执行成功: {node_id} ({completed_nodes}/{total_nodes})"
                                )
                            else:
                                # 节点执行失败，终止流程
                                execution.fail_execution(
                                    f"节点 {node_id} 执行失败: {message}"
                                )
                                db.session.commit()

                                error_data = {
                                    "status": "error",
                                    "progress": int(
                                        (completed_nodes / total_nodes) * 100
                                    ),
                                    "error": f"节点 {node_id} 执行失败: {message}",
                                    "instance_id": execution.instance_id,
                                }
                                self.redis_manager.set_execution_status(
                                    execution_id, error_data
                                )

                                # WebSocket广播：执行失败
                                if websocket_manager:
                                    websocket_manager.broadcast_flow_status_update(
                                        execution.instance_id, error_data
                                    )

                                # 解锁流程实例
                                try:
                                    self.instance_service.unlock_instance(
                                        execution.instance_id, execution_id
                                    )
                                    logger.info(
                                        f"节点执行失败，已解锁流程实例: {execution.instance_id}"
                                    )
                                except Exception as unlock_error:
                                    logger.error(
                                        f"解锁流程实例失败: {execution.instance_id}, 错误: {str(unlock_error)}"
                                    )
                                return

                        except Exception as e:
                            # 节点执行异常
                            logger.error(f"节点 {node_id} 执行异常: {str(e)}")
                            execution.fail_execution(
                                f"节点 {node_id} 执行异常: {str(e)}"
                            )
                            db.session.commit()

                            exception_data = {
                                "status": "error",
                                "progress": int((completed_nodes / total_nodes) * 100),
                                "error": f"节点 {node_id} 执行异常: {str(e)}",
                                "instance_id": execution.instance_id,
                            }
                            self.redis_manager.set_execution_status(
                                execution_id, exception_data
                            )

                            # WebSocket广播：执行异常
                            if websocket_manager:
                                websocket_manager.broadcast_flow_status_update(
                                    execution.instance_id, exception_data
                                )

                            # 解锁流程实例
                            try:
                                self.instance_service.unlock_instance(
                                    execution.instance_id, execution_id
                                )
                                logger.info(
                                    f"节点执行异常，已解锁流程实例: {execution.instance_id}"
                                )
                            except Exception as unlock_error:
                                logger.error(
                                    f"解锁流程实例失败: {execution.instance_id}, 错误: {str(unlock_error)}"
                                )
                            return

                    # 所有节点执行完成
                    execution.complete_execution()
                    db.session.commit()

                    completion_data = {
                        "status": "completed",
                        "progress": 100,
                        "instance_id": execution.instance_id,
                        "end_time": datetime.utcnow().isoformat(),
                    }
                    self.redis_manager.set_execution_status(
                        execution_id, completion_data
                    )

                    # WebSocket广播：执行完成
                    if websocket_manager:
                        websocket_manager.broadcast_flow_status_update(
                            execution.instance_id,
                            {
                                "status": "completed",
                                "message": f"成功执行了 {completed_nodes} 个节点",
                                "timestamp": datetime.now().isoformat(),
                            },
                        )

                    execution.add_log(
                        f"前置节点执行完成，共执行 {completed_nodes} 个节点"
                    )
                    logger.info(f"前置节点执行完成: {execution_id}")

                except Exception as e:
                    # 流程执行异常
                    logger.error(f"前置节点执行异常: {str(e)}")
                    try:
                        execution = FlowExecution.query.get(execution_id)
                        if execution:
                            execution.fail_execution(f"执行异常: {str(e)}")
                            db.session.commit()

                            flow_error_data = {
                                "status": "error",
                                "error": f"执行异常: {str(e)}",
                                "instance_id": execution.instance_id,
                            }
                            self.redis_manager.set_execution_status(
                                execution_id, flow_error_data
                            )

                            # WebSocket广播：流程执行异常
                            websocket_manager = self._get_websocket_manager()
                            if websocket_manager:
                                websocket_manager.broadcast_flow_status_update(
                                    execution.instance_id, flow_error_data
                                )
                    except Exception:
                        pass
                finally:
                    # 解锁流程实例
                    try:
                        execution = FlowExecution.query.get(execution_id)
                        if execution:
                            self.instance_service.unlock_instance(
                                execution.instance_id, execution_id
                            )
                            logger.info(
                                f"前置节点执行结束，已解锁流程实例: {execution.instance_id}"
                            )
                    except Exception as unlock_error:
                        logger.error(
                            f"解锁流程实例失败: {execution.instance_id}, 错误: {str(unlock_error)}"
                        )

        except Exception as outer_e:
            logger.error(f"异步执行前置节点失败: {str(outer_e)}")
            # 尝试解锁流程实例
            try:
                execution = FlowExecution.query.get(execution_id)
                if execution:
                    self.instance_service.unlock_instance(
                        execution.instance_id, execution_id
                    )
                    logger.info(f"外层异常，已解锁流程实例: {execution.instance_id}")
            except Exception as unlock_error:
                logger.error(
                    f"解锁流程实例失败: {execution.instance_id}, 错误: {str(unlock_error)}"
                )
        finally:
            # 清理Future对象
            with self._execution_lock:
                if execution_id in self.execution_futures:
                    del self.execution_futures[execution_id]

    def _handle_execution_error(self, execution_id: str, error_message: str):
        """
        处理执行错误

        Args:
            execution_id: 执行ID
            error_message: 错误消息
        """
        try:
            app = self._get_app_instance()
            with app.app_context():
                execution = FlowExecution.query.get(execution_id)
                if execution:
                    execution.execution_status = "failed"
                    execution.end_time = datetime.utcnow()
                    execution.error_message = error_message
                    db.session.commit()

                    # 更新Redis状态
                    self.redis_manager.set_execution_status(
                        execution_id,
                        {
                            "status": "failed",
                            "error_message": error_message,
                            "end_time": datetime.utcnow().isoformat(),
                        },
                    )

                    # 发送错误通知
                    self.websocket_manager.emit_to_room(
                        f"flow_{execution.instance_id}",
                        "execution_error",
                        {
                            "execution_id": execution_id,
                            "error_message": error_message,
                        },
                    )

        except Exception as e:
            logger.error(f"处理执行错误失败: {str(e)}")

    def get_execution_logs(self, execution_id: str) -> List[str]:
        """
        获取执行日志

        Args:
            execution_id: 执行ID

        Returns:
            日志列表
        """
        try:
            execution = FlowExecution.query.get(execution_id)
            if not execution or not execution.execution_logs:
                return []

            return execution.execution_logs.split("\n")

        except Exception as e:
            logger.error(f"获取执行日志失败: {str(e)}")
            return []

    def get_execution_variables(self, execution_id: str) -> Dict[str, Any]:
        """
        获取执行变量

        Args:
            execution_id: 执行ID

        Returns:
            变量字典
        """
        try:
            # 从数据库获取
            execution = FlowExecution.query.get(execution_id)
            if not execution:
                return {}

            variables = execution.variables or {}

            # 从Redis获取节点输出变量
            # 从FlowInstance的flow_data中获取节点
            instance = FlowInstance.query.get(execution.instance_id)
            if not instance or not instance.flow_data:
                logger.error(f"流程实例不存在或无数据: {execution.instance_id}")
                return variables

            nodes = instance.flow_data.get("nodes", [])
            for node in nodes:
                node_vars = self.redis_manager.get_node_variables(
                    execution_id, node["id"]
                )
                if node_vars:
                    # 使用节点ID作为变量键，因为flow_data中可能没有canvas_id字段
                    variables[f"node_{node['id']}"] = node_vars

            return variables

        except Exception as e:
            logger.error(f"获取执行变量失败: {str(e)}")
            return {}

    def cleanup_completed_executions(self, days: int = 7):
        """
        清理已完成的执行记录

        Args:
            days: 保留天数
        """
        try:
            from datetime import timedelta

            cutoff_date = datetime.utcnow() - timedelta(days=days)

            # 查找过期的执行记录
            old_executions = FlowExecution.query.filter(
                FlowExecution.execution_status.in_(["completed", "error", "cancelled"]),
                FlowExecution.end_time < cutoff_date,
            ).all()

            for execution in old_executions:
                # 清理Redis数据
                self.redis_manager.clear_execution_variables(execution.id)

                # 软删除数据库记录
                execution.status = 0

            db.session.commit()

            logger.info(f"清理执行记录: {len(old_executions)} 条")

        except Exception as e:
            logger.error(f"清理执行记录失败: {str(e)}")
