import os
import logging
from logging.handlers import RotatingFileHandler
from flask import request

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')

def setup_logger(app):
    os.makedirs(LOG_DIR, exist_ok=True)

    fmt = logging.Formatter(
        '[%(asctime)s] %(levelname)s [%(name)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # App log — INFO及以上 (10MB × 5)
    app_handler = RotatingFileHandler(
        os.path.join(LOG_DIR, 'app.log'),
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding='utf-8'
    )
    app_handler.setLevel(logging.INFO)
    app_handler.setFormatter(fmt)

    # Error log — WARNING及以上 (5MB × 3)
    err_handler = RotatingFileHandler(
        os.path.join(LOG_DIR, 'error.log'),
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding='utf-8'
    )
    err_handler.setLevel(logging.WARNING)
    err_handler.setFormatter(fmt)

    # Console handler (dev)
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(fmt)

    # Root logger
    root = logging.getLogger()
    root.setLevel(logging.INFO)

    # Remove Flask's default handler
    root.handlers.clear()

    root.addHandler(app_handler)
    root.addHandler(err_handler)
    root.addHandler(console)

    # Quiet down noisy libs
    logging.getLogger('sqlalchemy.engine').setLevel(logging.WARNING)

    # Request logging middleware
    @app.before_request
    def log_request():
        logging.getLogger('api').info(
            '%s %s | IP: %s | UA: %s',
            request.method,
            request.path,
            request.remote_addr,
            request.headers.get('User-Agent', '-')[:80]
        )

    @app.after_request
    def log_response(response):
        logging.getLogger('api').info(
            '%s %s → %s',
            request.method,
            request.path,
            response.status_code
        )
        return response

    @app.errorhandler(Exception)
    def log_exception(e):
        logging.getLogger('error').error(
            '%s %s — %s',
            request.method,
            request.path,
            str(e),
            exc_info=True
        )
        return e

    logging.getLogger('app').info('Logger initialized, logs dir: %s', LOG_DIR)
