from flask import Flask
from flask_cors import CORS
import os
import logging
from datetime import datetime

# 导入路由模块
from routes.data_routes import data_bp
from routes.model_routes import model_bp
from routes.optimize_routes import optimize_bp
from routes.flow_routes import flow_bp
from routes.visualization_routes import visualization_bp

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)

def create_app():
    """创建Flask应用实例"""
    app = Flask(__name__)
    
    # 配置
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size
    app.config['UPLOAD_FOLDER'] = os.path.join(os.getcwd(), 'uploads')
    app.config['MODELS_FOLDER'] = os.path.join(os.getcwd(), 'models')
    app.config['FLOWS_FOLDER'] = os.path.join(os.getcwd(), 'flows')
    
    # 确保必要的目录存在
    for folder in [app.config['UPLOAD_FOLDER'], app.config['MODELS_FOLDER'], app.config['FLOWS_FOLDER']]:
        os.makedirs(folder, exist_ok=True)
    
    # 启用CORS
    CORS(app, resources={
        r"/api/*": {
            "origins": ["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3001", "http://127.0.0.1:3001"],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    # 注册蓝图
    app.register_blueprint(data_bp, url_prefix='/api/data')
    app.register_blueprint(model_bp, url_prefix='/api/models')
    app.register_blueprint(optimize_bp, url_prefix='/api/optimize')
    app.register_blueprint(flow_bp, url_prefix='/api/flows')
    app.register_blueprint(visualization_bp, url_prefix='/api/visualization')
    
    # 健康检查端点
    @app.route('/api/health')
    def health_check():
        return {
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'version': '1.0.0'
        }
    
    # 根路径
    @app.route('/')
    def index():
        return {
            'message': 'AI机器学习低代码设计器 API',
            'version': '1.0.0',
            'endpoints': {
                'health': '/api/health',
                'data': '/api/data',
                'models': '/api/models',
                'optimize': '/api/optimize',
                'flows': '/api/flows',
                'visualization': '/api/visualization'
            }
        }
    
    # 错误处理
    @app.errorhandler(400)
    def bad_request(error):
        return {'error': '请求参数错误', 'message': str(error)}, 400
    
    @app.errorhandler(404)
    def not_found(error):
        return {'error': '资源未找到', 'message': str(error)}, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f'服务器内部错误: {error}')
        return {'error': '服务器内部错误', 'message': '请稍后重试'}, 500
    
    # 请求日志
    @app.before_request
    def log_request_info():
        from flask import request
        app.logger.info(f'{request.method} {request.url} - {request.remote_addr}')
    
    return app

if __name__ == '__main__':
    app = create_app()
    
    import sys
    
    # 开发环境配置
    debug_mode = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    port = int(os.environ.get('PORT', 5001))  # 默认端口改为5001
    
    # 检查命令行参数
    if '--port' in sys.argv:
        try:
            port_index = sys.argv.index('--port')
            if port_index + 1 < len(sys.argv):
                port = int(sys.argv[port_index + 1])
        except (ValueError, IndexError):
            print("端口参数无效，使用默认端口5001")
    
    print(f"启动AI机器学习低代码设计器后端服务...")
    print(f"访问地址: http://localhost:{port}")
    print(f"API文档: http://localhost:{port}/api/health")
    
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug_mode,
        threaded=True
    )