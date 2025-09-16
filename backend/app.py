#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
幻想机器学习低代码流程设计器 - 主应用文件

整合Flask应用、WebSocket、数据库、Redis等组件
"""

import logging
import os
from flask import Flask
from flask_cors import CORS
from flask_socketio import SocketIO
from flask_migrate import Migrate

from config import get_config, create_directories, get_websocket_config
from models import db
from routes import register_blueprints
from websocket import init_websocket
from utils.redis_manager import get_redis_manager

# 配置日志
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

# 设置SQLAlchemy日志级别为WARNING，减少SQL查询日志
logging.getLogger('sqlalchemy.engine').setLevel(logging.WARNING)
logging.getLogger('sqlalchemy.dialects').setLevel(logging.WARNING)
logging.getLogger('sqlalchemy.pool').setLevel(logging.WARNING)
logging.getLogger('sqlalchemy.orm').setLevel(logging.WARNING)

logger = logging.getLogger(__name__)


def create_app(config_name=None):
    """
    创建Flask应用

    Args:
        config_name: 配置名称

    Returns:
        Flask应用实例
    """
    # 创建Flask应用
    app = Flask(__name__)

    # 加载配置
    config = get_config(config_name)
    app.config.from_object(config)

    # 初始化配置
    config.init_app(app)

    # 创建必要目录
    create_directories()

    # 初始化数据库
    db.init_app(app)

    # 初始化Flask-Migrate
    migrate = Migrate(app, db)

    # 配置CORS - 添加完整的CORS支持
    CORS(
        app,
        origins=app.config.get(
            "CORS_ORIGINS", ["http://localhost:3000", "http://127.0.0.1:3000"]
        ),
        methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
        allow_headers=[
            "Content-Type",
            "Authorization",
            "X-Requested-With",
            "Accept",
            "Origin",
        ],
        supports_credentials=True,
        expose_headers=["Content-Range", "X-Content-Range"],
    )

    # 注册蓝图
    register_blueprints(app)

    # 注册错误处理器
    register_error_handlers(app)

    # 注册请求钩子
    register_request_hooks(app)

    # 在应用上下文中进行初始化（替代before_first_request）
    with app.app_context():
        try:
            # 初始化Redis连接
            redis_manager = get_redis_manager()
            if redis_manager.health_check():
                logger.info("Redis连接正常")
            else:
                logger.warning("Redis连接异常")
        except Exception as e:
            logger.error(f"Redis初始化失败: {str(e)}")

    logger.info(f"Flask应用创建完成 - 配置: {config_name or 'default'}")

    return app


def create_socketio_app(app=None, config_name=None):
    """
    创建带WebSocket支持的Flask应用

    Args:
        app: Flask应用实例，如果为None则创建新的
        config_name: 配置名称

    Returns:
        (Flask应用实例, SocketIO实例)
    """
    if app is None:
        app = create_app(config_name)

    # 获取WebSocket配置
    ws_config = get_websocket_config()

    if not ws_config["enabled"]:
        logger.info("WebSocket功能已禁用")
        return app, None

    # 创建SocketIO实例
    socketio = SocketIO(
        app,
        cors_allowed_origins=ws_config["cors_allowed_origins"],
        ping_timeout=ws_config["ping_timeout"],
        ping_interval=ws_config["ping_interval"],
        async_mode="threading",  # 使用线程模式
    )

    # 初始化WebSocket管理器
    websocket_manager = init_websocket(socketio)

    logger.info("WebSocket功能已启用")

    return app, socketio


def register_error_handlers(app):
    """
    注册错误处理器

    Args:
        app: Flask应用实例
    """
    from utils.response import error_response

    @app.errorhandler(404)
    def not_found(error):
        """处理404错误"""
        return error_response(message="请求的资源不存在", status_code=404)

    @app.errorhandler(400)
    def bad_request(error):
        """处理400错误"""
        return error_response(message="请求参数错误", status_code=400)

    @app.errorhandler(401)
    def unauthorized(error):
        """处理401错误"""
        return error_response(message="未授权访问", status_code=401)

    @app.errorhandler(403)
    def forbidden(error):
        """处理403错误"""
        return error_response(message="禁止访问", status_code=403)

    @app.errorhandler(500)
    def internal_error(error):
        """处理500错误"""
        logger.error(f"内部服务器错误: {str(error)}")
        return error_response(message="内部服务器错误", status_code=500)

    @app.errorhandler(Exception)
    def handle_exception(error):
        """处理未捕获的异常"""
        logger.error(f"未捕获的异常: {str(error)}", exc_info=True)
        return error_response(message="服务器内部错误", status_code=500)


def register_request_hooks(app):
    """
    注册请求钩子

    Args:
        app: Flask应用实例
    """

    @app.before_request
    def before_request():
        """每次请求前的处理"""
        # 这里可以添加请求日志、认证检查等
        pass

    @app.after_request
    def after_request(response):
        """每次请求后的处理"""
        # 添加响应头
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"

        return response


def init_database(app):
    """
    初始化数据库

    Args:
        app: Flask应用实例
    """
    with app.app_context():
        try:
            # 创建所有表
            db.create_all()
            logger.info("数据库表创建完成")

            # 初始化基础数据
            init_base_data()

        except Exception as e:
            logger.error(f"数据库初始化失败: {str(e)}")
            raise


def init_base_data():
    """
    初始化基础数据
    """
    try:
        from models import NodeType

        # 检查是否已有节点类型数据
        if NodeType.query.count() == 0:
            # 创建基础节点类型
            base_node_types = [
                {
                    "name": "data_import",
                    "category": "数据导入",
                    "input_schema": {},
                    "output_schema": {
                        "data": {"type": "dataframe", "description": "导入的数据"}
                    },
                    "parameter_schema": {
                        "file_path": {
                            "type": "string",
                            "required": True,
                            "description": "文件路径",
                        },
                        "file_type": {
                            "type": "string",
                            "enum": ["csv", "excel", "json"],
                            "description": "文件类型",
                        },
                    },
                    "icon": "upload",
                    "description": "从文件导入数据",
                },
                {
                    "name": "data_processing",
                    "category": "数据处理",
                    "input_schema": {
                        "data": {
                            "type": "dataframe",
                            "required": True,
                            "description": "输入数据",
                        }
                    },
                    "output_schema": {
                        "data": {"type": "dataframe", "description": "处理后的数据"}
                    },
                    "parameter_schema": {
                        "operation": {
                            "type": "string",
                            "enum": ["filter", "sort", "group"],
                            "description": "处理操作",
                        }
                    },
                    "icon": "settings",
                    "description": "数据处理和转换",
                },
                {
                    "name": "machine_learning",
                    "category": "机器学习",
                    "input_schema": {
                        "train_data": {
                            "type": "dataframe",
                            "required": True,
                            "description": "训练数据",
                        }
                    },
                    "output_schema": {
                        "model": {"type": "model", "description": "训练好的模型"}
                    },
                    "parameter_schema": {
                        "algorithm": {
                            "type": "string",
                            "enum": ["linear_regression", "random_forest"],
                            "description": "算法类型",
                        }
                    },
                    "icon": "brain",
                    "description": "机器学习模型训练",
                },
                {
                    "name": "visualization",
                    "category": "数据可视化",
                    "input_schema": {
                        "data": {
                            "type": "dataframe",
                            "required": True,
                            "description": "可视化数据",
                        }
                    },
                    "output_schema": {
                        "chart": {"type": "chart", "description": "生成的图表"}
                    },
                    "parameter_schema": {
                        "chart_type": {
                            "type": "string",
                            "enum": ["bar", "line", "scatter"],
                            "description": "图表类型",
                        }
                    },
                    "icon": "bar-chart",
                    "description": "数据可视化",
                },
            ]

            for node_type_data in base_node_types:
                node_type = NodeType(**node_type_data)
                db.session.add(node_type)

            db.session.commit()
            logger.info("基础节点类型数据初始化完成")

    except Exception as e:
        logger.error(f"基础数据初始化失败: {str(e)}")
        db.session.rollback()
        raise


if __name__ == "__main__":
    import sys

    # 获取配置
    config_name = os.getenv("FLASK_ENV", "development")

    # 获取端口参数
    port = 5001  # 默认端口改为5001
    if "--port" in sys.argv:
        try:
            port_index = sys.argv.index("--port")
            if port_index + 1 < len(sys.argv):
                port = int(sys.argv[port_index + 1])
        except (ValueError, IndexError):
            logger.warning("端口参数无效，使用默认端口5001")

    # 创建应用
    app, socketio = create_socketio_app(config_name=config_name)

    # 初始化数据库
    init_database(app)

    logger.info(f"启动幻想机器学习低代码流程设计器后端服务...")
    logger.info(f"访问地址: http://localhost:{port}")
    # 启动应用
    if socketio:
        socketio.run(
            app, host="0.0.0.0", port=port, debug=app.config.get("DEBUG", False)
        )

    else:
        # 使用Flask运行
        app.run(host="0.0.0.0", port=port, debug=True)
        # app.run(host="0.0.0.0", port=port, debug=app.config.get("DEBUG", False))
