"""
健康管理小程序 - Flask 后端入口
"""
import sys
import io

# 修复 Windows 控制台 GBK 编码问题
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from models import db
from routes.auth import auth_bp
from routes.health import health_bp
from routes.ai import ai_bp
from routes.report import report_bp
from routes.reminder import reminder_bp
from routes.medication import med_bp
from routes.diet import diet_bp
from routes.food import food_bp
from utils.logger import setup_logger
import logging


def ensure_database():
    """确保数据库存在，不存在则自动创建"""
    from sqlalchemy import create_engine, text
    uri = f"mysql+pymysql://{Config.DB_USER}:{Config.DB_PASSWORD}@{Config.DB_HOST}:{Config.DB_PORT}"
    engine = create_engine(uri)
    with engine.connect() as conn:
        conn.execute(text(
            f"CREATE DATABASE IF NOT EXISTS `{Config.DB_NAME}` "
            "DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        ))
    engine.dispose()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app, supports_credentials=True)
    db.init_app(app)
    setup_logger(app)

    with app.app_context():
        try:
            ensure_database()
            db.create_all()
            print("✓ 数据库表就绪")
        except Exception as e:
            print(f"✗ 数据库连接失败: {e}")
            print("请确保MySQL服务已启动 (root密码: 123456)")
            raise

    app.register_blueprint(auth_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(ai_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(reminder_bp)
    app.register_blueprint(med_bp)
    app.register_blueprint(diet_bp)
    app.register_blueprint(food_bp)

    @app.route('/api/health-check', methods=['GET'])
    def health_check():
        return jsonify({'code': 200, 'message': '服务运行正常'})

    # 全局异常处理
    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({'code': 400, 'message': str(e.description) if e.description else '请求参数错误'}), 400

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({'code': 404, 'message': '接口不存在'}), 404

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({'code': 500, 'message': '服务器内部错误'}), 500

    return app


if __name__ == '__main__':
    app = create_app()
    print("\n========================================")
    print("  健康管理小程序 API 服务")
    print(f"  地址: http://localhost:5000")
    print("========================================")
    app.run(host='0.0.0.0', port=5000, debug=True)
