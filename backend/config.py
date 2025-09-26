#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Application configuration settings.
"""

import os
from typing import Optional


class Config:
    """
    基础配置类
    """

    # Flask配置
    SECRET_KEY = os.getenv("SECRET_KEY", "ai-flow-design-secret-key-2024")
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"

    # 数据库配置
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = os.getenv("DB_PORT", "5432")
    DB_NAME = os.getenv("DB_NAME", "ai_flow_design")
    DB_USER = os.getenv("DB_USER", "postgres")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "ai_flow_design")

    # SQLAlchemy配置
    SQLALCHEMY_DATABASE_URI = (
        f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_size": 10,
        "max_overflow": 20,
        "pool_pre_ping": True,
        "pool_recycle": 3600,
    }

    # 文件上传配置
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "uploads")
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH", 30 * 1024 * 1024))  # 16MB
    ALLOWED_EXTENSIONS = {"csv", "xlsx", "xls", "json", "txt"}

    # 数据存储配置
    DATA_FOLDER = os.getenv("DATA_FOLDER", "data")
    FLOWS_FOLDER = os.getenv("FLOWS_FOLDER", "flows")
    MODELS_FOLDER = os.getenv("MODELS_FOLDER", "models")
    VISUALIZATIONS_FOLDER = os.getenv("VISUALIZATIONS_FOLDER", "visualizations")

    # 日志配置
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "app.log")

    # CORS配置
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*")

    # 缓存配置
    CACHE_TYPE = os.getenv("CACHE_TYPE", "simple")
    CACHE_DEFAULT_TIMEOUT = int(os.getenv("CACHE_DEFAULT_TIMEOUT", 300))

    # Redis配置
    REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
    REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", None)
    REDIS_DB_TASK_QUEUE = int(os.getenv("REDIS_DB_TASK_QUEUE", 0))  # 任务队列
    REDIS_DB_TASK_STATUS = int(os.getenv("REDIS_DB_TASK_STATUS", 1))  # 任务状态
    REDIS_DB_FLOW_VARIABLES = int(os.getenv("REDIS_DB_FLOW_VARIABLES", 2))  # 流程变量池
    REDIS_DB_DISTRIBUTED_LOCKS = int(
        os.getenv("REDIS_DB_DISTRIBUTED_LOCKS", 3)
    )  # 分布式锁

    # 任务队列配置
    CELERY_BROKER_URL = os.getenv(
        "CELERY_BROKER_URL", f"redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB_TASK_QUEUE}"
    )
    CELERY_RESULT_BACKEND = os.getenv(
        "CELERY_RESULT_BACKEND",
        f"redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB_TASK_QUEUE}",
    )

    # WebSocket配置
    WEBSOCKET_ENABLED = os.getenv("WEBSOCKET_ENABLED", "True").lower() == "true"
    WEBSOCKET_CORS_ALLOWED_ORIGINS = os.getenv("WEBSOCKET_CORS_ALLOWED_ORIGINS", "*")
    WEBSOCKET_PING_TIMEOUT = int(os.getenv("WEBSOCKET_PING_TIMEOUT", 60))
    WEBSOCKET_PING_INTERVAL = int(os.getenv("WEBSOCKET_PING_INTERVAL", 25))
    WEBSOCKET_MAX_CONNECTIONS = int(os.getenv("WEBSOCKET_MAX_CONNECTIONS", 1000))

    # API配置
    API_VERSION = os.getenv("API_VERSION", "v1")
    API_PREFIX = f"/api/{API_VERSION}"

    # 分页配置
    DEFAULT_PAGE_SIZE = int(os.getenv("DEFAULT_PAGE_SIZE", 20))
    MAX_PAGE_SIZE = int(os.getenv("MAX_PAGE_SIZE", 100))

    # 执行配置
    MAX_CONCURRENT_EXECUTIONS = int(os.getenv("MAX_CONCURRENT_EXECUTIONS", 10))
    EXECUTION_TIMEOUT = int(os.getenv("EXECUTION_TIMEOUT", 3600))  # 1小时
    NODE_EXECUTION_TIMEOUT = int(os.getenv("NODE_EXECUTION_TIMEOUT", 300))  # 5分钟

    # 锁配置
    LOCK_TIMEOUT = int(os.getenv("LOCK_TIMEOUT", 300))  # 5分钟
    LOCK_RETRY_DELAY = float(os.getenv("LOCK_RETRY_DELAY", 0.1))  # 100毫秒

    # 清理配置
    CLEANUP_INTERVAL = int(os.getenv("CLEANUP_INTERVAL", 3600))  # 1小时
    EXECUTION_RETENTION_DAYS = int(os.getenv("EXECUTION_RETENTION_DAYS", 30))  # 30天

    # MinIO配置
    MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
    MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "root")
    MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "savemodelstore25")
    MINIO_SECURE = os.getenv("MINIO_SECURE", "False").lower() == "true"
    MINIO_TEMP_BUCKET = os.getenv("MINIO_TEMP_BUCKET", "temp-files")
    MINIO_FORMAL_BUCKET = os.getenv("MINIO_FORMAL_BUCKET", "formal-files")
    MINIO_REGION = os.getenv("MINIO_REGION", "us-east-1")

    @staticmethod
    def init_app(app):
        """
        初始化应用配置
        """
        pass


class DevelopmentConfig(Config):
    """
    开发环境配置
    """

    DEBUG = True
    SQLALCHEMY_ECHO = False  # 关闭SQL语句输出，减少日志冗余
    LOG_LEVEL = "INFO"  # 改为INFO级别，减少调试信息


class ProductionConfig(Config):
    """
    生产环境配置
    """

    DEBUG = False
    SQLALCHEMY_ECHO = False


class TestingConfig(Config):
    """
    测试环境配置
    """

    DEBUG = True
    SQLALCHEMY_ECHO = True
    LOG_LEVEL = "DEBUG"


# 配置字典
config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig,
}


def get_config(config_name: Optional[str] = None) -> Config:
    """
    获取配置对象

    Args:
        config_name: 配置名称，如果为None则从环境变量获取

    Returns:
        配置对象
    """
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "default")

    return config.get(config_name, config["default"])


# 数据库配置函数
def get_database_config():
    """
    获取数据库配置
    """
    return {
        "host": Config.DB_HOST,
        "port": Config.DB_PORT,
        "database": Config.DB_NAME,
        "user": Config.DB_USER,
        "password": Config.DB_PASSWORD,
        "uri": Config.SQLALCHEMY_DATABASE_URI,
    }


# Redis配置函数
def get_redis_config():
    """
    获取Redis配置
    """
    return {
        "host": Config.REDIS_HOST,
        "port": Config.REDIS_PORT,
        "password": Config.REDIS_PASSWORD,
        "db_task_queue": Config.REDIS_DB_TASK_QUEUE,
        "db_task_status": Config.REDIS_DB_TASK_STATUS,
        "db_flow_variables": Config.REDIS_DB_FLOW_VARIABLES,
        "db_distributed_locks": Config.REDIS_DB_DISTRIBUTED_LOCKS,
    }


# WebSocket配置函数
def get_websocket_config():
    """
    获取WebSocket配置
    """
    return {
        "enabled": Config.WEBSOCKET_ENABLED,
        "cors_allowed_origins": Config.WEBSOCKET_CORS_ALLOWED_ORIGINS,
        "ping_timeout": Config.WEBSOCKET_PING_TIMEOUT,
        "ping_interval": Config.WEBSOCKET_PING_INTERVAL,
        "max_connections": Config.WEBSOCKET_MAX_CONNECTIONS,
    }


# MinIO配置函数
def get_minio_config():
    """
    获取MinIO配置
    """
    return {
        "endpoint": Config.MINIO_ENDPOINT,
        "access_key": Config.MINIO_ACCESS_KEY,
        "secret_key": Config.MINIO_SECRET_KEY,
        "secure": Config.MINIO_SECURE,
        "temp_bucket": Config.MINIO_TEMP_BUCKET,
        "formal_bucket": Config.MINIO_FORMAL_BUCKET,
        "region": Config.MINIO_REGION,
    }


# 创建目录函数
def create_directories():
    """
    创建必要的目录
    """
    directories = [
        Config.UPLOAD_FOLDER,
        Config.DATA_FOLDER,
        Config.FLOWS_FOLDER,
        Config.MODELS_FOLDER,
        Config.VISUALIZATIONS_FOLDER,
    ]

    for directory in directories:
        os.makedirs(directory, exist_ok=True)
