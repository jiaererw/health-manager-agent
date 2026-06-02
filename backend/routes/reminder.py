from flask import Blueprint, request, jsonify
from models import db, ReminderSetting
from utils.auth import token_required

reminder_bp = Blueprint('reminder', __name__)


@reminder_bp.route('/api/reminder', methods=['GET'])
@token_required
def get_settings():
    settings = ReminderSetting.query.filter_by(user_id=request.user_id).first()
    if not settings:
        settings = ReminderSetting(user_id=request.user_id)
        db.session.add(settings)
        db.session.commit()
    return jsonify({'code': 200, 'data': settings.to_dict()})


@reminder_bp.route('/api/reminder', methods=['PUT'])
@token_required
def update_settings():
    settings = ReminderSetting.query.filter_by(user_id=request.user_id).first()
    if not settings:
        settings = ReminderSetting(user_id=request.user_id)
        db.session.add(settings)

    data = request.get_json()
    if not data:
        return jsonify({'code': 400, 'message': '请提供设置信息'}), 400

    if 'water_reminder' in data:
        settings.water_reminder = data['water_reminder']
    if 'water_interval' in data:
        settings.water_interval = data['water_interval']
    if 'exercise_reminder' in data:
        settings.exercise_reminder = data['exercise_reminder']
    if 'exercise_time' in data:
        settings.exercise_time = data['exercise_time']
    if 'checkup_reminder' in data:
        settings.checkup_reminder = data['checkup_reminder']
    if 'checkup_date' in data:
        settings.checkup_date = data['checkup_date']

    db.session.commit()
    return jsonify({'code': 200, 'message': '更新成功', 'data': settings.to_dict()})
