import os

class Config:
    # 数据库配置
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_PORT = int(os.environ.get('DB_PORT', 3306))
    DB_USER = os.environ.get('DB_USER', 'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', '123456')
    DB_NAME = os.environ.get('DB_NAME', 'health_monitor')

    SQLALCHEMY_DATABASE_URI = f'mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT密钥
    SECRET_KEY = os.environ.get('SECRET_KEY', 'health-monitor-secret-key-2026')

    # 跨域
    CORS_ORIGINS = '*'

    # AI模型路径
    MODEL_PATH = os.path.join(os.path.dirname(__file__), 'ai_model', 'health_model.pkl')
