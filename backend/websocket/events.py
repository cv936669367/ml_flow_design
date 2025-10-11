#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WebSocket事件处理器，实现实时状态推送。
"""

import json
import logging
import threading
import time
from typing import Dict, List, Set, Any
from flask_socketio import SocketIO, emit, join_room, leave_room, disconnect
from flask import request

from utils.redis_manager import get_redis_manager

logger = logging.getLogger(__name__)


class WebSocketManager:
    """
    WebSocket管理器

    负责管理WebSocket连接、房间订阅和消息推送
    """

    def __init__(self, socketio: SocketIO):
        """
        初始化WebSocket管理器

        Args:
            socketio: SocketIO实例
        """
        self.socketio = socketio
        self.redis_manager = get_redis_manager()

        # 延迟导入服务类，避免循环依赖
        from services.flow_instance_service import FlowInstanceService

        self.instance_service = FlowInstanceService()
        self.execution_service = None  # 延迟初始化

        # 保存Flask应用引用，用于在线程中访问应用上下文
        from flask import current_app

        try:
            self.app = current_app._get_current_object()
        except RuntimeError:
            self.app = None
            logger.warning("无法获取Flask应用实例，系统监控可能会失败")

        # 连接管理
        self.connections: Dict[str, Dict[str, Any]] = (
            {}
        )  # session_id -> connection_info
        self.subscriptions: Dict[str, Set[str]] = {}  # room -> set of session_ids

        # 系统资源监控
        self.system_monitor_thread = None
        self.system_monitor_running = False
        self.system_subscribers: Set[str] = set()  # 订阅系统状态的session_ids

        # 注册事件处理器
        self._register_events()

        # 启动系统资源监控
        self._start_system_monitor()

        logger.info("WebSocket管理器初始化完成")

    def _register_events(self):
        """
        注册WebSocket事件处理器
        """

        @self.socketio.on("connect")
        def handle_connect():
            """
            处理客户端连接
            """
            session_id = request.sid
            client_info = {
                "session_id": session_id,
                "connected_at": self._get_current_time(),
                "subscriptions": set(),
            }

            self.connections[session_id] = client_info

            logger.info(f"客户端连接: {session_id}")

            # 发送连接确认
            emit(
                "connected",
                {
                    "session_id": session_id,
                    "message": "连接成功",
                    "timestamp": self._get_current_time(),
                },
            )

        @self.socketio.on("disconnect")
        def handle_disconnect(auth=None):
            """
            处理客户端断开连接
            """
            session_id = request.sid

            if session_id in self.connections:
                # 清理订阅
                client_info = self.connections[session_id]
                # 创建订阅集合的副本以避免在迭代时修改集合
                subscriptions = client_info.get("subscriptions", set()).copy()
                for room in subscriptions:
                    self._leave_room(session_id, room)

                # 清理系统状态订阅
                self.system_subscribers.discard(session_id)

                # 移除连接记录
                del self.connections[session_id]

                logger.info(f"客户端断开连接: {session_id}")

        @self.socketio.on("subscribe_flow")
        def handle_subscribe_flow(data):
            """
            订阅流程执行状态

            Args:
                data: {'instance_id': 'xxx'}
            """
            session_id = request.sid
            logger.info(f"收到subscribe_flow请求: session_id={session_id}, data={data}")

            # 检查data参数是否为空
            if data is None:
                logger.error(f"subscribe_flow事件收到空数据: session_id={session_id}")
                emit("error", {"message": "请求数据为空"})
                return

            instance_id = data.get("instance_id")

            logger.info(f"解析参数: instance_id={instance_id}")

            if not instance_id:
                logger.error(f"缺少instance_id参数: {data}")
                emit("error", {"message": "缺少instance_id参数"})
                return

            # 验证流程实例是否存在（暂时跳过验证以便测试）
            # instance = self.instance_service.get_instance(instance_id)
            # if not instance:
            #     emit('error', {'message': '流程实例不存在'})
            #     return

            # 加入实例房间
            room = f"instance:{instance_id}"

            logger.info(f"准备加入房间: {room}")
            self._join_room(session_id, room)

            logger.info(f"客户端订阅流程成功: {session_id} -> {room}")

            # 发送当前实例的运行状态（如果有正在运行的执行）
            try:
                # 获取当前实例的最新执行状态
                current_execution = self.redis_manager.get_instance_current_execution(
                    instance_id
                )
                if current_execution:
                    logger.info(f"发送当前实例执行状态: {current_execution}")
                    emit("flow_status_update", current_execution)
            except Exception as e:
                logger.warning(f"获取实例当前执行状态失败: {str(e)}")

            emit(
                "subscribed",
                {
                    "room": room,
                    "message": "订阅成功",
                    "timestamp": self._get_current_time(),
                },
            )
            logger.info(f"订阅响应已发送: {session_id}")

        @self.socketio.on("unsubscribe_flow")
        def handle_unsubscribe_flow(data):
            """
            取消订阅流程执行状态

            Args:
                data: {'instance_id': 'xxx'}
            """
            session_id = request.sid

            # 检查data参数是否为空
            if data is None:
                logger.error(f"unsubscribe_flow事件收到空数据: session_id={session_id}")
                emit("error", {"message": "请求数据为空"})
                return

            instance_id = data.get("instance_id")

            if instance_id:
                room = f"instance:{instance_id}"
                self._leave_room(session_id, room)

                logger.info(f"客户端取消订阅流程: {session_id} -> {room}")

                emit(
                    "unsubscribed",
                    {
                        "room": room,
                        "message": "取消订阅成功",
                        "timestamp": self._get_current_time(),
                    },
                )

        @self.socketio.on("subscribe_node")
        def handle_subscribe_node(data):
            """
            订阅节点执行状态

            Args:
                data: {'node_id': 'xxx', 'execution_id': 'xxx'}
            """
            session_id = request.sid

            # 检查data参数是否为空
            if data is None:
                logger.error(f"subscribe_node事件收到空数据: session_id={session_id}")
                emit("error", {"message": "请求数据为空"})
                return

            node_id = data.get("node_id")
            execution_id = data.get("execution_id")

            if not node_id or not execution_id:
                emit("error", {"message": "缺少node_id或execution_id参数"})
                return

            # 加入房间
            room = f"node:{execution_id}:{node_id}"
            self._join_room(session_id, room)

            logger.info(f"客户端订阅节点: {session_id} -> {room}")

            # 发送当前状态
            current_status = self.redis_manager.get_node_status(node_id, execution_id)
            if current_status:
                emit(
                    "node_status_update",
                    {
                        "node_id": node_id,
                        "execution_id": execution_id,
                        **current_status,
                    },
                )

            emit(
                "subscribed",
                {
                    "room": room,
                    "message": "订阅成功",
                    "timestamp": self._get_current_time(),
                },
            )

        @self.socketio.on("unsubscribe_node")
        def handle_unsubscribe_node(data):
            """
            取消订阅节点执行状态

            Args:
                data: {'node_id': 'xxx', 'execution_id': 'xxx'}
            """
            session_id = request.sid

            # 检查data参数是否为空
            if data is None:
                logger.error(f"unsubscribe_node事件收到空数据: session_id={session_id}")
                emit("error", {"message": "请求数据为空"})
                return

            node_id = data.get("node_id")
            execution_id = data.get("execution_id")

            if node_id and execution_id:
                room = f"node:{execution_id}:{node_id}"
                self._leave_room(session_id, room)

                logger.info(f"客户端取消订阅节点: {session_id} -> {room}")

                emit(
                    "unsubscribed",
                    {
                        "room": room,
                        "message": "取消订阅成功",
                        "timestamp": self._get_current_time(),
                    },
                )

        @self.socketio.on("get_execution_status")
        def handle_get_execution_status(data):
            """
            获取执行状态

            Args:
                data: {'execution_id': 'xxx'}
            """
            session_id = request.sid

            # 检查data参数是否为空
            if data is None:
                logger.error(
                    f"get_execution_status事件收到空数据: session_id={session_id}"
                )
                emit("error", {"message": "请求数据为空"})
                return

            execution_id = data.get("execution_id")

            if not execution_id:
                emit("error", {"message": "缺少execution_id参数"})
                return

            status = self.redis_manager.get_execution_status(execution_id)
            if status:
                emit("execution_status_response", status)
            else:
                emit("error", {"message": "执行记录不存在"})

        @self.socketio.on("get_node_status")
        def handle_get_node_status(data):
            """
            获取节点状态

            Args:
                data: {'node_id': 'xxx', 'execution_id': 'xxx'}
            """
            session_id = request.sid

            # 检查data参数是否为空
            if data is None:
                logger.error(f"get_node_status事件收到空数据: session_id={session_id}")
                emit("error", {"message": "请求数据为空"})
                return

            node_id = data.get("node_id")
            execution_id = data.get("execution_id")

            if not node_id or not execution_id:
                emit("error", {"message": "缺少node_id或execution_id参数"})
                return

            status = self.redis_manager.get_node_status(node_id, execution_id)
            if status:
                emit(
                    "node_status_response",
                    {"node_id": node_id, "execution_id": execution_id, **status},
                )
            else:
                emit("error", {"message": "节点状态不存在"})

        @self.socketio.on("subscribe_system_status")
        def handle_subscribe_system_status():
            """
            订阅系统资源状态
            """
            session_id = request.sid

            # 添加到系统状态订阅者列表
            self.system_subscribers.add(session_id)

            logger.info(
                f"客户端订阅系统状态: {session_id}, 当前订阅者总数: {len(self.system_subscribers)}"
            )

            # 立即发送当前系统状态
            logger.debug(f"立即向新订阅者 {session_id} 发送当前系统状态")
            self._send_system_status_to_client(session_id)

            emit(
                "subscribed",
                {
                    "type": "system_status",
                    "message": "系统状态订阅成功",
                    "timestamp": self._get_current_time(),
                },
            )

            logger.debug(f"系统状态订阅响应已发送给 {session_id}")

        @self.socketio.on("unsubscribe_system_status")
        def handle_unsubscribe_system_status():
            """
            取消订阅系统资源状态
            """
            session_id = request.sid

            # 从系统状态订阅者列表中移除
            self.system_subscribers.discard(session_id)

            logger.info(f"客户端取消订阅系统状态: {session_id}")

            emit(
                "unsubscribed",
                {
                    "type": "system_status",
                    "message": "取消系统状态订阅成功",
                    "timestamp": self._get_current_time(),
                },
            )

    def _join_room(self, session_id: str, room: str):
        """
        加入房间

        Args:
            session_id: 会话ID
            room: 房间名
        """
        join_room(room)

        # 更新连接信息
        if session_id in self.connections:
            self.connections[session_id]["subscriptions"].add(room)

        # 更新订阅信息
        if room not in self.subscriptions:
            self.subscriptions[room] = set()
        self.subscriptions[room].add(session_id)

    def _leave_room(self, session_id: str, room: str):
        """
        离开房间

        Args:
            session_id: 会话ID
            room: 房间名
        """
        leave_room(room)

        # 更新连接信息
        if session_id in self.connections:
            self.connections[session_id]["subscriptions"].discard(room)

        # 更新订阅信息
        if room in self.subscriptions:
            self.subscriptions[room].discard(session_id)
            if not self.subscriptions[room]:
                del self.subscriptions[room]

    def _get_execution_service(self):
        """
        获取FlowExecutionService实例，延迟初始化以避免循环依赖
        """
        if self.execution_service is None:
            from services.flow_execution_service import FlowExecutionService

            self.execution_service = FlowExecutionService()
        return self.execution_service

    def _get_current_time(self) -> str:
        """
        获取当前时间字符串

        Returns:
            ISO格式时间字符串
        """
        from datetime import datetime

        return datetime.now().isoformat()

    # ==================== 消息推送方法 ====================

    def broadcast_flow_status_update(
        self, instance_id: str, status_data: Dict[str, Any]
    ):
        """
        广播流程状态更新

        Args:
            instance_id: 实例ID
            status_data: 状态数据
        """
        try:
            room = f"instance:{instance_id}"

            # 添加时间戳
            message = {
                "instance_id": instance_id,
                "timestamp": self._get_current_time(),
                **status_data,
            }

            self.socketio.emit("flow_status_update", message, room=room)

            logger.info(
                f"广播流程状态更新: {instance_id} -> {status_data.get('status')}, room: {room}, message: {message}"
            )

        except Exception as e:
            logger.error(f"广播流程状态更新失败: {str(e)}")

    def broadcast_instance_update(
        self,
        instance_id: str = None,
        instance_data: Dict[str, Any] = None,
    ):
        """
        广播实例更新

        Args:
            instance_id: 实例ID（必需，用于广播到实例房间）
            instance_data: 实例数据
        """
        try:
            # 添加时间戳
            message = {
                "timestamp": self._get_current_time(),
                **instance_data,
            }

            # 只向实例房间广播，确保打开同一实例的所有客户端都能同步状态
            if instance_id:
                instance_room = f"instance:{instance_id}"
                self.socketio.emit("instance_update", message, room=instance_room)
                logger.info(
                    f"广播实例更新: {instance_id} -> {instance_data.get('status')}, room: {instance_room}"
                )
            else:
                logger.warning(f"缺少instance_id，无法广播实例更新: {instance_id}")

        except Exception as e:
            logger.error(f"广播实例更新失败: {str(e)}")

    def broadcast_node_status_update(
        self,
        node_id: str,
        execution_id: str,
        status_data: Dict[str, Any],
        instance_id: str = None,
    ):
        """
        广播节点状态更新

        Args:
            node_id: 节点ID
            execution_id: 执行ID
            status_data: 状态数据
            instance_id: 实例ID（必需，用于广播到实例房间）
        """
        try:
            # 添加时间戳
            message = {
                "node_id": node_id,
                "execution_id": execution_id,
                "timestamp": self._get_current_time(),
                **status_data,
            }

            # 只向实例房间广播，确保打开同一实例的所有客户端都能同步状态
            if instance_id:
                instance_room = f"instance:{instance_id}"
                self.socketio.emit("node_status_update", message, room=instance_room)
                logger.info(
                    f"广播节点状态更新: {node_id} -> {status_data.get('status')}, room: {instance_room}"
                )
            else:
                logger.warning(f"缺少instance_id，无法广播节点状态更新: {node_id}")

        except Exception as e:
            logger.error(f"广播节点状态更新失败: {str(e)}")

    def broadcast_execution_log(self, execution_id: str, log_data: Dict[str, Any]):
        """
        广播执行日志

        Args:
            execution_id: 执行ID
            log_data: 日志数据
        """
        try:
            room = f"execution:{execution_id}"

            message = {
                "execution_id": execution_id,
                "timestamp": self._get_current_time(),
                **log_data,
            }

            self.socketio.emit("execution_log", message, room=room)

            logger.debug(f"广播执行日志: {execution_id}")

        except Exception as e:
            logger.error(f"广播执行日志失败: {str(e)}")

    def broadcast_node_log(
        self, node_id: str, execution_id: str, log_data: Dict[str, Any]
    ):
        """
        广播节点日志

        Args:
            node_id: 节点ID
            execution_id: 执行ID
            log_data: 日志数据
        """
        try:
            room = f"node:{execution_id}:{node_id}"

            message = {
                "node_id": node_id,
                "execution_id": execution_id,
                "timestamp": self._get_current_time(),
                **log_data,
            }

            self.socketio.emit("node_log", message, room=room)

            logger.debug(f"广播节点日志: {node_id}")

        except Exception as e:
            logger.error(f"广播节点日志失败: {str(e)}")

    def send_error_message(self, session_id: str, error_message: str):
        """
        发送错误消息给特定客户端

        Args:
            session_id: 会话ID
            error_message: 错误消息
        """
        try:
            self.socketio.emit(
                "error",
                {"message": error_message, "timestamp": self._get_current_time()},
                room=session_id,
            )

        except Exception as e:
            logger.error(f"发送错误消息失败: {str(e)}")

    def get_connection_stats(self) -> Dict[str, Any]:
        """
        获取连接统计信息

        Returns:
            连接统计信息
        """
        return {
            "total_connections": len(self.connections),
            "total_subscriptions": len(self.subscriptions),
            "rooms": list(self.subscriptions.keys()),
            "connections": {
                session_id: {
                    "connected_at": info["connected_at"],
                    "subscription_count": len(info["subscriptions"]),
                }
                for session_id, info in self.connections.items()
            },
        }

    def cleanup_inactive_connections(self):
        """
        清理非活跃连接
        """
        try:
            # 这里可以实现清理逻辑，比如检查连接是否还活跃
            # 由于SocketIO会自动处理断开的连接，这里主要是清理数据结构

            inactive_sessions = []
            for session_id in self.connections:
                # 检查连接是否还存在（这里简化处理）
                # 实际项目中可能需要更复杂的检查逻辑
                pass

            for session_id in inactive_sessions:
                if session_id in self.connections:
                    # 清理订阅
                    client_info = self.connections[session_id]
                    for room in client_info.get("subscriptions", set()):
                        self._leave_room(session_id, room)

                    # 移除连接记录
                    del self.connections[session_id]

            if inactive_sessions:
                logger.info(f"清理非活跃连接: {len(inactive_sessions)} 个")

        except Exception as e:
            logger.error(f"清理非活跃连接失败: {str(e)}")

    def _start_system_monitor(self):
        """
        启动系统资源监控线程
        """
        if (
            self.system_monitor_thread is None
            or not self.system_monitor_thread.is_alive()
        ):
            self.system_monitor_running = True
            self.system_monitor_thread = threading.Thread(
                target=self._system_monitor_loop, daemon=True, name="SystemMonitor"
            )
            self.system_monitor_thread.start()
            logger.info("系统资源监控线程已启动")

    def _stop_system_monitor(self):
        """
        停止系统资源监控线程
        """
        self.system_monitor_running = False
        if self.system_monitor_thread and self.system_monitor_thread.is_alive():
            self.system_monitor_thread.join(timeout=5)
            logger.info("系统资源监控线程已停止")

    def _system_monitor_loop(self):
        """
        系统监控循环
        """
        logger.info("系统监控循环开始")

        while self.system_monitor_running:
            try:
                # 记录订阅者数量
                logger.debug(f"当前系统状态订阅者数量: {len(self.system_subscribers)}")

                # 如果有订阅者，则获取并推送系统状态
                if self.system_subscribers:
                    logger.debug("开始广播系统状态...")
                    self._broadcast_system_status()
                else:
                    logger.debug("无系统状态订阅者，跳过广播")

                # 每5秒检查一次
                time.sleep(5)

            except Exception as e:
                logger.error(f"系统监控循环异常: {str(e)}")
                time.sleep(5)  # 出错后等待5秒再继续

        logger.info("系统监控循环结束")

    def _get_system_status(self) -> Dict[str, Any]:
        """
        获取系统状态信息

        Returns:
            系统状态字典
        """
        try:
            # 在应用上下文中获取系统状态
            if self.app:
                with self.app.app_context():
                    thread_pool_status = (
                        self._get_execution_service().get_thread_pool_status()
                    )
            else:
                # 如果没有应用实例，直接调用（可能会失败）
                thread_pool_status = (
                    self._get_execution_service().get_thread_pool_status()
                )
            import psutil

            # 获取内存信息（返回一个命名元组）
            mem = psutil.virtual_memory()

            # 计算内存使用量和总容量（转换为GB）
            mem_used_gb = round(mem.used / (1024**3), 2)
            mem_total_gb = round(mem.total / (1024**3), 2)
            # 基于实际使用量计算使用率，保持数据一致性
            mem_usage = round((mem.used / mem.total) * 100, 1)

            # 获取GPU显存信息
            gpu_info = self._get_gpu_memory_info()

            # 返回与前端期望格式匹配的系统状态
            return {
                "thread_pool": {
                    "usage_rate": thread_pool_status.get("usage_rate", 0),
                    "current_threads": thread_pool_status.get("current_threads", 0),
                    "max_workers": thread_pool_status.get("max_workers", 5),
                    "queue_size": thread_pool_status.get("queue_size", 0),
                    "total_executions": thread_pool_status.get("total_executions", 0),
                    "running_executions": thread_pool_status.get(
                        "running_executions", []
                    ),
                },
                "memory": {
                    "usage_rate": mem_usage,
                    "used_gb": mem_used_gb,
                    "total_gb": mem_total_gb,
                },
                "gpu": gpu_info,
                "timestamp": self._get_current_time(),
            }

        except Exception as e:
            logger.error(f"获取系统状态失败: {str(e)}")
            return {
                "thread_pool": {
                    "usage_rate": 0,
                    "current_threads": 0,
                    "max_workers": 5,
                    "queue_size": 0,
                    "total_executions": 0,
                    "running_executions": [],
                },
                "memory": {
                    "usage_rate": 0,
                    "used_gb": 0,
                    "total_gb": 0,
                },
                "gpu": {
                    "available": False,
                    "type": "unknown",
                    "usage_rate": 0,
                    "used_gb": 0,
                    "total_gb": 0,
                    "error": "系统状态获取失败",
                },
                "timestamp": self._get_current_time(),
                "error": str(e),
            }

    def _broadcast_system_status(self):
        """
        广播系统状态给所有订阅者
        """
        try:
            system_status = self._get_system_status()
            logger.debug(f"获取到系统状态: {system_status}")

            # 发送给所有系统状态订阅者
            successful_sends = 0
            for session_id in list(self.system_subscribers):  # 使用list()避免迭代时修改
                try:
                    logger.debug(f"向客户端 {session_id} 发送系统状态更新")
                    self.socketio.emit(
                        "system_status_update", system_status, room=session_id
                    )
                    successful_sends += 1
                except Exception as e:
                    logger.warning(f"发送系统状态给客户端 {session_id} 失败: {str(e)}")
                    # 移除失效的订阅者
                    self.system_subscribers.discard(session_id)

            if self.system_subscribers:
                logger.info(
                    f"系统状态已广播给 {successful_sends}/{len(self.system_subscribers)} 个订阅者"
                )
            else:
                logger.debug("没有系统状态订阅者")

        except Exception as e:
            logger.error(f"广播系统状态失败: {str(e)}")

    def _send_system_status_to_client(self, session_id: str):
        """
        发送系统状态给特定客户端

        Args:
            session_id: 客户端会话ID
        """
        try:
            system_status = self._get_system_status()
            logger.debug(f"准备发送系统状态给客户端 {session_id}: {system_status}")
            self.socketio.emit("system_status_update", system_status, room=session_id)
            logger.info(f"系统状态已发送给客户端: {session_id}")

        except Exception as e:
            logger.error(f"发送系统状态给客户端 {session_id} 失败: {str(e)}")

    def _get_gpu_memory_info(self):
        """
        获取GPU显存信息，支持Mac和NVIDIA显卡

        Returns:
            dict: GPU信息字典
        """

        gpu_info = {
            "available": False,
            "type": "unknown",
            "usage_rate": 0,
            "used_gb": 0,
            "total_gb": 0,
            "error": None,
        }

        try:
            try:
                import pynvml

                pynvml.nvmlInit()

                # 获取GPU数量
                device_count = pynvml.nvmlDeviceGetCount()
                if device_count > 0:
                    # 获取第一个GPU的信息
                    handle = pynvml.nvmlDeviceGetHandleByIndex(0)

                    # 获取显存信息
                    mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)

                    # 计算显存使用情况
                    total_gb = round(mem_info.total / (1024**3), 2)
                    used_gb = round(mem_info.used / (1024**3), 2)
                    usage_rate = round((mem_info.used / mem_info.total) * 100, 1)

                    # 获取GPU名称
                    gpu_name = pynvml.nvmlDeviceGetName(handle).decode("utf-8")

                    gpu_info.update(
                        {
                            "available": True,
                            "type": f"NVIDIA {gpu_name}",
                            "usage_rate": usage_rate,
                            "used_gb": used_gb,
                            "total_gb": total_gb,
                        }
                    )
                else:
                    gpu_info["error"] = "未检测到NVIDIA GPU"

            except ImportError:
                gpu_info["error"] = "pynvml未安装"
            except Exception as e:
                gpu_info["error"] = f"检测NVIDIA GPU失败: {str(e)}"

        except Exception as e:
            gpu_info["error"] = f"GPU检测失败: {str(e)}"

        return gpu_info

    def __del__(self):
        """
        析构函数，确保监控线程正确停止
        """
        self._stop_system_monitor()


# 全局WebSocket管理器实例
websocket_manager = None


def init_websocket(socketio: SocketIO) -> WebSocketManager:
    """
    初始化WebSocket管理器

    Args:
        socketio: SocketIO实例

    Returns:
        WebSocket管理器实例
    """
    global websocket_manager
    websocket_manager = WebSocketManager(socketio)
    return websocket_manager


def get_websocket_manager() -> WebSocketManager:
    """
    获取WebSocket管理器实例

    Returns:
        WebSocket管理器实例
    """
    if websocket_manager is None:
        raise RuntimeError("WebSocket管理器未初始化，请先调用init_websocket()")
    return websocket_manager
