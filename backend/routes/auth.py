import os
import uuid
from flask import Blueprint, request, jsonify, current_app, send_from_directory
from werkzeug.utils import secure_filename
from models import db, User, ReminderSetting
from utils.auth import generate_token, token_required
import re

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_FILE_SIZE = 2 * 1024 * 1024  # 2MB

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data:
        return jsonify({'code': 400, 'message': '请提供注册信息'}), 400

    username = data.get('username', '').strip()
    phone = data.get('phone', '').strip()
    password = data.get('password', '')
    age = data.get('age')
    gender = data.get('gender', '保密')

    if not username or not phone or not password:
        return jsonify({'code': 400, 'message': '用户名、手机号和密码不能为空'}), 400

    if not re.match(r'^1[3-9]\d{9}$', phone):
        return jsonify({'code': 400, 'message': '手机号格式不正确'}), 400

    if len(password) < 6:
        return jsonify({'code': 400, 'message': '密码长度不能少于6位'}), 400

    existing_phone = User.query.filter_by(phone=phone).first()
    if existing_phone:
        return jsonify({'code': 400, 'message': '该手机号已注册'}), 400

    existing_name = User.query.filter_by(username=username).first()
    if existing_name:
        return jsonify({'code': 400, 'message': '该用户名已被使用'}), 400

    user = User(username=username, phone=phone, password=password, age=age, gender=gender)
    db.session.add(user)
    db.session.flush()

    # 创建默认提醒设置
    reminder = ReminderSetting(user_id=user.id)
    db.session.add(reminder)
    db.session.commit()

    token = generate_token(user.id)
    return jsonify({
        'code': 200,
        'message': '注册成功',
        'data': {'token': token, 'user': user.to_dict()}
    })


@auth_bp.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data:
        return jsonify({'code': 400, 'message': '请提供登录信息'}), 400

    account = data.get('account', '').strip()
    password = data.get('password', '')

    if not account or not password:
        return jsonify({'code': 400, 'message': '用户名/手机号和密码不能为空'}), 400

    # 判断输入是手机号还是用户名
    if re.match(r'^1[3-9]\d{9}$', account):
        user = User.query.filter_by(phone=account).first()
    else:
        user = User.query.filter_by(username=account).first()

    if not user or user.password != password:
        return jsonify({'code': 400, 'message': '用户名/手机号或密码错误'}), 400

    token = generate_token(user.id)
    return jsonify({
        'code': 200,
        'message': '登录成功',
        'data': {'token': token, 'user': user.to_dict()}
    })


@auth_bp.route('/api/user/profile', methods=['GET'])
@token_required
def get_profile():
    user = User.query.get(request.user_id)
    if not user:
        return jsonify({'code': 404, 'message': '用户不存在'}), 404
    return jsonify({'code': 200, 'data': user.to_dict()})


@auth_bp.route('/api/user/profile', methods=['PUT'])
@token_required
def update_profile():
    user = User.query.get(request.user_id)
    if not user:
        return jsonify({'code': 404, 'message': '用户不存在'}), 404

    data = request.get_json()
    if not data:
        return jsonify({'code': 400, 'message': '请提供修改信息'}), 400

    if 'username' in data:
        user.username = data['username']
    if 'age' in data:
        user.age = data['age']
    if 'gender' in data:
        user.gender = data['gender']
    if 'avatar' in data:
        user.avatar = data['avatar']

    db.session.commit()
    return jsonify({'code': 200, 'message': '更新成功', 'data': user.to_dict()})


@auth_bp.route('/api/user/avatar', methods=['POST'])
@token_required
def upload_avatar():
    if 'file' not in request.files:
        return jsonify({'code': 400, 'message': '请选择图片文件'}), 400

    file = request.files['file']
    if not file.filename:
        return jsonify({'code': 400, 'message': '请选择图片文件'}), 400

    if not allowed_file(file.filename):
        return jsonify({'code': 400, 'message': '仅支持 png/jpg/jpeg/gif/webp 格式'}), 400

    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)
    if size > MAX_FILE_SIZE:
        return jsonify({'code': 400, 'message': '图片大小不能超过2MB'}), 400

    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"

    upload_dir = os.path.join(current_app.root_path, 'uploads', 'avatars')
    os.makedirs(upload_dir, exist_ok=True)
    file.save(os.path.join(upload_dir, filename))

    user = User.query.get(request.user_id)
    # 删除旧头像文件
    if user.avatar:
        old_path = os.path.join(upload_dir, os.path.basename(user.avatar))
        if os.path.exists(old_path):
            os.remove(old_path)

    user.avatar = f"/uploads/avatars/{filename}"
    db.session.commit()

    return jsonify({
        'code': 200,
        'message': '头像上传成功',
        'data': {'avatar': user.avatar}
    })


@auth_bp.route('/uploads/avatars/<filename>')
def serve_avatar(filename):
    upload_dir = os.path.join(current_app.root_path, 'uploads', 'avatars')
    return send_from_directory(upload_dir, filename)
