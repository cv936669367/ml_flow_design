#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Redis管理器，支持多数据库分区管理。
"""

import json
import time
import uuid
from typing import Dict, Any, Optional, List
import redis
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class RedisManager:
    """
    Redis管理器
    
    支持4个数据库分区：
    - DB 0: 任务队列 (Celery)
    - DB 1: 任务状态缓存
    - DB 2: 流程变量池
    - DB 3: 分布式锁
    """
    
    def __init__(self, host='localhost', port=6379, password=None, decode_responses=True):
        """
        初始化Redis连接
        
        Args:
            host: Redis主机地址
            port: Redis端口
            password: Redis密码
            decode_responses: 是否解码响应
        """
        self.host = host
        self.port = port
        self.password = password
        self.decode_responses = decode_responses
        
        # 初始化各个数据库连接
        self.task_queue = self._create_connection(db=0)      # 任务队列
        self.task_status = self._create_connection(db=1)     # 任务状态
        self.variables = self._create_connection(db=2)       # 变量池
        self.locks = self._create_connection(db=3)           # 分布式锁
        
        logger.info("Redis管理器初始化完成")
    
    def _create_connection(self, db: int) -> redis.Redis:
        """
        创建Redis连接
        
        Args:
            db: 数据库编号
            
        Returns:
            Redis连接实例
        """
        try:
            connection = redis.Redis(
                host=self.host,
                port=self.port,
                db=db,
                password=self.password,
                decode_responses=self.decode_responses,
                socket_connect_timeout=5,
                socket_timeout=5,
                retry_on_timeout=True
            )
            # 测试连接
            connection.ping()
            logger.info(f"Redis DB{db} 连接成功")
            return connection
        except Exception as e:
            logger.error(f"Redis DB{db} 连接失败: {str(e)}")
            raise e
    
    # ==================== 任务状态管理 (DB 1) ====================
    
    def set_execution_status(self, execution_id: str, status_data: Dict[str, Any], expire: int = 3600) -> bool:
        """
        设置流程执行状态
        
        Args:
            execution_id: 执行ID
            status_data: 状态数据
            expire: 过期时间（秒）
            
        Returns:
            是否设置成功
        """
        try:
            key = f"flow:execution:{execution_id}:status"
            # 添加更新时间
            status_data['updated_at'] = datetime.utcnow().isoformat()
            
            # 序列化复杂数据类型
            serialized_data = {}
            for k, v in status_data.items():
                if isinstance(v, (dict, list)):
                    # 复杂数据类型序列化为JSON字符串
                    serialized_data[k] = json.dumps(v)
                else:
                    # 基本数据类型直接存储
                    serialized_data[k] = str(v) if v is not None else ''
            
            # 使用hash存储
            pipe = self.task_status.pipeline()
            pipe.delete(key)
            pipe.hmset(key, serialized_data)
            pipe.expire(key, expire)
            pipe.execute()
            
            logger.debug(f"设置执行状态: {execution_id} -> {status_data.get('status')}")
            return True
        except Exception as e:
            logger.error(f"设置执行状态失败 {execution_id}: {str(e)}")
            return False
    
    def get_execution_status(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """
        获取流程执行状态
        
        Args:
            execution_id: 执行ID
            
        Returns:
            状态数据或None
        """
        try:
            key = f"flow:execution:{execution_id}:status"
            status_data = self.task_status.hgetall(key)
            
            if not status_data:
                return None
            
            # 反序列化数据
            deserialized_data = {}
            for k, v in status_data.items():
                if k in ['error_details', 'metadata']:  # 已知的复杂数据类型字段
                    try:
                        deserialized_data[k] = json.loads(v) if v else None
                    except (json.JSONDecodeError, TypeError):
                        deserialized_data[k] = v  # 如果反序列化失败，保持原值
                elif k == 'progress':
                    # 特殊处理progress字段
                    try:
                        deserialized_data[k] = int(v)
                    except (ValueError, TypeError):
                        deserialized_data[k] = 0
                else:
                    # 其他字段保持字符串类型
                    deserialized_data[k] = v
            
            return deserialized_data
        except Exception as e:
            logger.error(f"获取执行状态失败 {execution_id}: {str(e)}")
            return None
    
    def get_instance_current_execution(self, instance_id: str) -> Optional[Dict[str, Any]]:
        """
        获取实例当前正在运行的执行状态
        
        Args:
            instance_id: 实例ID
            
        Returns:
            当前执行状态数据，如果没有正在运行的执行则返回None
        """
        try:
            # 查找该实例的所有执行状态
            pattern = f"flow:execution:*:status"
            keys = self.task_status.keys(pattern)
            
            current_execution = None
            latest_time = None
            
            for key in keys:
                execution_data = self.task_status.hgetall(key)
                if not execution_data:
                    continue
                
                # 检查是否属于当前实例
                if execution_data.get('instance_id') == instance_id:
                    status = execution_data.get('status')
                    # 只返回正在运行的执行
                    if status in ['running', 'pending']:
                        updated_at = execution_data.get('updated_at')
                        if updated_at and (latest_time is None or updated_at > latest_time):
                            latest_time = updated_at
                            current_execution = execution_data
            
            if current_execution:
                # 反序列化复杂数据类型
                deserialized_data = {}
                for k, v in current_execution.items():
                    if k in ['error_details', 'metadata']:  # 已知的复杂数据类型字段
                        try:
                            deserialized_data[k] = json.loads(v) if v else None
                        except (json.JSONDecodeError, TypeError):
                            deserialized_data[k] = v  # 如果反序列化失败，保持原值
                    elif k == 'progress':
                        # 特殊处理progress字段
                        try:
                            deserialized_data[k] = int(v)
                        except (ValueError, TypeError):
                            deserialized_data[k] = 0
                    else:
                        # 其他字段保持字符串类型
                        deserialized_data[k] = v
                
                return deserialized_data
            
            return None
            
        except Exception as e:
            logger.error(f"获取实例当前执行状态失败 {instance_id}: {str(e)}")
            return None
    
    def set_node_status(self, node_id: str, execution_id: str, status_data: Dict[str, Any], expire: int = 3600) -> bool:
        """
        设置节点执行状态
        
        Args:
            node_id: 节点ID
            execution_id: 执行ID
            status_data: 状态数据
            expire: 过期时间（秒）
            
        Returns:
            是否设置成功
        """
        try:
            key = f"node:execution:{execution_id}:{node_id}:status"
            # 添加更新时间
            status_data['updated_at'] = datetime.utcnow().isoformat()
            
            # 序列化复杂数据类型
            serialized_data = {}
            for k, v in status_data.items():
                if isinstance(v, (dict, list)):
                    # 复杂数据类型序列化为JSON字符串
                    serialized_data[k] = json.dumps(v)
                else:
                    # 基本数据类型直接存储
                    serialized_data[k] = str(v) if v is not None else ''
            
            # 使用hash存储
            pipe = self.task_status.pipeline()
            pipe.delete(key)
            pipe.hmset(key, serialized_data)
            pipe.expire(key, expire)
            pipe.execute()
            
            logger.debug(f"设置节点状态: {node_id} -> {status_data.get('status')}")
            return True
        except Exception as e:
            logger.error(f"设置节点状态失败 {node_id}: {str(e)}")
            return False
    
    def get_node_status(self, node_id: str, execution_id: str) -> Optional[Dict[str, Any]]:
        """
        获取节点执行状态
        
        Args:
            node_id: 节点ID
            execution_id: 执行ID
            
        Returns:
            状态数据或None
        """
        try:
            key = f"node:execution:{execution_id}:{node_id}:status"
            status_data = self.task_status.hgetall(key)
            
            if not status_data:
                return None
            
            # 反序列化数据
            deserialized_data = {}
            for k, v in status_data.items():
                if k in ['output', 'logs', 'error_details']:  # 已知的复杂数据类型字段
                    try:
                        deserialized_data[k] = json.loads(v) if v else None
                    except (json.JSONDecodeError, TypeError):
                        deserialized_data[k] = v  # 如果反序列化失败，保持原值
                elif k == 'progress':
                    # 特殊处理progress字段
                    try:
                        deserialized_data[k] = int(v)
                    except (ValueError, TypeError):
                        deserialized_data[k] = 0
                else:
                    # 其他字段保持字符串类型
                    deserialized_data[k] = v
            
            return deserialized_data
        except Exception as e:
            logger.error(f"获取节点状态失败 {node_id}: {str(e)}")
            return None
    
    def add_node_log(self, node_id: str, execution_id: str, log_message: str, level: str = "info") -> bool:
        """
        添加节点执行日志
        
        Args:
            node_id: 节点ID
            execution_id: 执行ID
            log_message: 日志消息
            level: 日志级别
            
        Returns:
            是否添加成功
        """
        try:
            key = f"node:execution:{execution_id}:{node_id}:status"
            
            # 获取现有日志
            logs_str = self.task_status.hget(key, 'logs') or '[]'
            try:
                logs = json.loads(logs_str)
            except json.JSONDecodeError:
                logs = []
            
            # 添加新日志
            log_entry = {
                'timestamp': datetime.utcnow().isoformat(),
                'level': level,
                'message': log_message
            }
            logs.append(log_entry)
            
            # 限制日志数量（最多保留100条）
            if len(logs) > 100:
                logs = logs[-100:]
            
            # 更新日志
            self.task_status.hset(key, 'logs', json.dumps(logs))
            
            logger.debug(f"添加节点日志: {node_id} -> {log_message}")
            return True
        except Exception as e:
            logger.error(f"添加节点日志失败 {node_id}: {str(e)}")
            return False
    
    # ==================== 流程变量池管理 (DB 2) ====================
    
    def set_node_variables(self, execution_id: str, node_id: str, output_data: Dict[str, Any], expire: int = 7200) -> bool:
        """
        设置节点输出变量
        
        Args:
            execution_id: 执行ID
            node_id: 节点ID
            output_data: 输出数据
            expire: 过期时间（秒）
            
        Returns:
            是否设置成功
        """
        try:
            # 节点输出变量
            node_key = f"flow:variables:{execution_id}:node:{node_id}:output"
            self.variables.set(node_key, json.dumps(output_data), ex=expire)
            
            # 更新流程变量索引
            index_key = f"flow:variables:{execution_id}:index"
            self.variables.sadd(index_key, node_id)
            self.variables.expire(index_key, expire)
            
            logger.debug(f"设置节点变量: {node_id} -> {len(output_data)} 个变量")
            return True
        except Exception as e:
            logger.error(f"设置节点变量失败 {node_id}: {str(e)}")
            return False
    
    def get_node_variables(self, execution_id: str, node_id: str) -> Optional[Dict[str, Any]]:
        """
        获取节点输出变量
        
        Args:
            execution_id: 执行ID
            node_id: 节点ID
            
        Returns:
            输出数据或None
        """
        try:
            key = f"flow:variables:{execution_id}:node:{node_id}:output"
            data = self.variables.get(key)
            
            if not data:
                return None
            
            return json.loads(data)
        except Exception as e:
            logger.error(f"获取节点变量失败 {node_id}: {str(e)}")
            return None
    
    def set_global_variable(self, execution_id: str, var_name: str, value: Any, expire: int = 7200) -> bool:
        """
        设置全局变量
        
        Args:
            execution_id: 执行ID
            var_name: 变量名
            value: 变量值
            expire: 过期时间（秒）
            
        Returns:
            是否设置成功
        """
        try:
            key = f"flow:variables:{execution_id}:global:{var_name}"
            self.variables.set(key, json.dumps(value), ex=expire)
            
            logger.debug(f"设置全局变量: {var_name} -> {value}")
            return True
        except Exception as e:
            logger.error(f"设置全局变量失败 {var_name}: {str(e)}")
            return False
    
    def get_global_variable(self, execution_id: str, var_name: str) -> Any:
        """
        获取全局变量
        
        Args:
            execution_id: 执行ID
            var_name: 变量名
            
        Returns:
            变量值或None
        """
        try:
            key = f"flow:variables:{execution_id}:global:{var_name}"
            data = self.variables.get(key)
            
            if not data:
                return None
            
            return json.loads(data)
        except Exception as e:
            logger.error(f"获取全局变量失败 {var_name}: {str(e)}")
            return None
    
    def clear_execution_variables(self, execution_id: str) -> bool:
        """
        清空执行相关的所有变量和状态
        
        Args:
            execution_id: 执行ID
            
        Returns:
            是否清空成功
        """
        try:
            # 清空变量池 (DB 2)
            pattern = f"flow:variables:{execution_id}:*"
            keys = self.variables.keys(pattern)
            
            if keys:
                self.variables.delete(*keys)
                logger.info(f"清空执行变量: {execution_id} -> {len(keys)} 个键")
            
            # 清空节点状态 (DB 1)
            status_pattern = f"node:execution:{execution_id}:*:status"
            status_keys = self.task_status.keys(status_pattern)
            
            if status_keys:
                self.task_status.delete(*status_keys)
                logger.info(f"清空节点状态: {execution_id} -> {len(status_keys)} 个键")
            
            # 清空执行状态 (DB 1)
            execution_pattern = f"flow:execution:{execution_id}:*"
            execution_keys = self.task_status.keys(execution_pattern)
            
            if execution_keys:
                self.task_status.delete(*execution_keys)
                logger.info(f"清空执行状态: {execution_id} -> {len(execution_keys)} 个键")
            
            return True
        except Exception as e:
            logger.error(f"清空执行数据失败 {execution_id}: {str(e)}")
            return False
    
    # ==================== 分布式锁管理 (DB 3) ====================
    
    def acquire_lock(self, resource_id: str, execution_id: str, timeout: int = 300) -> bool:
        """
        获取分布式锁
        
        Args:
            resource_id: 资源ID
            execution_id: 执行ID
            timeout: 锁超时时间（秒）
            
        Returns:
            是否获取成功
        """
        try:
            key = f"lock:{resource_id}"
            
            # 使用SET命令的NX和EX选项实现分布式锁
            result = self.locks.set(key, execution_id, nx=True, ex=timeout)
            
            if result:
                logger.debug(f"获取锁成功: {resource_id} -> {execution_id}")
                return True
            else:
                # 检查是否是同一个执行ID持有的锁
                current_holder = self.locks.get(key)
                if current_holder == execution_id:
                    # 续期锁
                    self.locks.expire(key, timeout)
                    logger.debug(f"续期锁成功: {resource_id} -> {execution_id}")
                    return True
                
                logger.debug(f"获取锁失败: {resource_id} -> 已被 {current_holder} 持有")
                return False
        except Exception as e:
            logger.error(f"获取锁失败 {resource_id}: {str(e)}")
            return False
    
    def release_lock(self, resource_id: str, execution_id: str) -> bool:
        """
        释放分布式锁
        
        Args:
            resource_id: 资源ID
            execution_id: 执行ID
            
        Returns:
            是否释放成功
        """
        try:
            key = f"lock:{resource_id}"
            
            # 使用Lua脚本确保原子性
            lua_script = """
            if redis.call("get", KEYS[1]) == ARGV[1] then
                return redis.call("del", KEYS[1])
            else
                return 0
            end
            """
            
            result = self.locks.eval(lua_script, 1, key, execution_id)
            
            if result:
                logger.debug(f"释放锁成功: {resource_id} -> {execution_id}")
                return True
            else:
                logger.debug(f"释放锁失败: {resource_id} -> 不是锁持有者")
                return False
        except Exception as e:
            logger.error(f"释放锁失败 {resource_id}: {str(e)}")
            return False
    
    def is_locked(self, resource_id: str) -> Optional[str]:
        """
        检查资源是否被锁定
        
        Args:
            resource_id: 资源ID
            
        Returns:
            锁持有者ID或None
        """
        try:
            key = f"lock:{resource_id}"
            holder = self.locks.get(key)
            return holder
        except Exception as e:
            logger.error(f"检查锁状态失败 {resource_id}: {str(e)}")
            return None
    
    # ==================== 缓存管理 ====================
    
    def set_cache(self, key: str, value: Any, expire: int = 3600, db: str = "variables") -> bool:
        """
        设置缓存
        
        Args:
            key: 缓存键
            value: 缓存值
            expire: 过期时间（秒）
            db: 数据库选择
            
        Returns:
            是否设置成功
        """
        try:
            redis_client = getattr(self, db, self.variables)
            redis_client.set(key, json.dumps(value), ex=expire)
            return True
        except Exception as e:
            logger.error(f"设置缓存失败 {key}: {str(e)}")
            return False
    
    def get_cache(self, key: str, db: str = "variables") -> Any:
        """
        获取缓存
        
        Args:
            key: 缓存键
            db: 数据库选择
            
        Returns:
            缓存值或None
        """
        try:
            redis_client = getattr(self, db, self.variables)
            data = redis_client.get(key)
            
            if not data:
                return None
            
            return json.loads(data)
        except Exception as e:
            logger.error(f"获取缓存失败 {key}: {str(e)}")
            return None
    
    def delete_cache(self, key: str, db: str = "variables") -> bool:
        """
        删除缓存
        
        Args:
            key: 缓存键
            db: 数据库选择
            
        Returns:
            是否删除成功
        """
        try:
            redis_client = getattr(self, db, self.variables)
            result = redis_client.delete(key)
            return result > 0
        except Exception as e:
            logger.error(f"删除缓存失败 {key}: {str(e)}")
            return False
    
    # ==================== 健康检查 ====================
    
    def health_check(self) -> Dict[str, bool]:
        """
        健康检查
        
        Returns:
            各数据库连接状态
        """
        status = {}
        
        for db_name, client in [
            ("task_queue", self.task_queue),
            ("task_status", self.task_status),
            ("variables", self.variables),
            ("locks", self.locks)
        ]:
            try:
                client.ping()
                status[db_name] = True
            except Exception as e:
                logger.error(f"Redis {db_name} 健康检查失败: {str(e)}")
                status[db_name] = False
        
        return status
    
    def clear_all(self):
        """
        清理所有数据库的数据（仅用于测试）
        """
        try:
            # 清理各个数据库
            databases = [
                ("task_status", self.task_status),
                ("variables", self.variables),
                ("locks", self.locks)
            ]
            
            for db_name, client in databases:
                try:
                    client.flushdb()
                    logger.debug(f"清理Redis {db_name} 数据库成功")
                except Exception as e:
                    logger.error(f"清理Redis {db_name} 数据库失败: {str(e)}")
            
            logger.info("Redis数据清理完成")
        except Exception as e:
            logger.error(f"清理Redis数据失败: {str(e)}")
    
    def close(self):
        """
        关闭所有连接
        """
        try:
            for client in [self.task_queue, self.task_status, self.variables, self.locks]:
                if client:
                    client.close()
            logger.info("Redis连接已关闭")
        except Exception as e:
            logger.error(f"关闭Redis连接失败: {str(e)}")


# 全局Redis管理器实例
redis_manager = None


def get_redis_manager() -> RedisManager:
    """
    获取Redis管理器实例（单例模式）
    
    Returns:
        Redis管理器实例
    """
    global redis_manager
    
    if redis_manager is None:
        from config import Config
        
        # 从配置中获取Redis连接信息
        redis_url = getattr(Config, 'REDIS_URL', 'redis://localhost:6379')
        
        # 解析Redis URL
        if redis_url.startswith('redis://'):
            # 简单解析，实际项目中可以使用更完善的URL解析
            parts = redis_url.replace('redis://', '').split(':')
            host = parts[0] if parts else 'localhost'
            port = int(parts[1]) if len(parts) > 1 else 6379
        else:
            host = 'localhost'
            port = 6379
        
        redis_manager = RedisManager(host=host, port=port)
    
    return redis_manager