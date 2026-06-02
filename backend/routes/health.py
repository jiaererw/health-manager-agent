from flask import Blueprint, request, jsonify
from models import db, HealthRecord
from utils.auth import token_required
from datetime import datetime

health_bp = Blueprint('health', __name__)


def calc_bmi(height, weight):
    if height and weight:
        h = float(height) / 100
        return round(float(weight) / (h * h), 2)
    return None


@health_bp.route('/api/health/records', methods=['POST'])
@token_required
def add_record():
    data = request.get_json()
    if not data:
        return jsonify({'code': 400, 'message': '请提供健康数据'}), 400

    height = data.get('height')
    weight = data.get('weight')
    bmi = calc_bmi(height, weight)

    record = HealthRecord(
        user_id=request.user_id,
        height=height,
        weight=weight,
        bmi=bmi,
        systolic_bp=data.get('systolic_bp'),
        diastolic_bp=data.get('diastolic_bp'),
        blood_sugar=data.get('blood_sugar'),
        heart_rate=data.get('heart_rate'),
        medical_history=data.get('medical_history', ''),
        record_date=data.get('record_date', datetime.now().strftime('%Y-%m-%d'))
    )
    db.session.add(record)
    db.session.commit()

    return jsonify({'code': 200, 'message': '添加成功', 'data': record.to_dict()})


@health_bp.route('/api/health/records', methods=['GET'])
@token_required
def get_records():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    query = HealthRecord.query.filter_by(user_id=request.user_id)
    if start_date:
        query = query.filter(HealthRecord.record_date >= start_date)
    if end_date:
        query = query.filter(HealthRecord.record_date <= end_date)

    pagination = query.order_by(HealthRecord.record_date.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return jsonify({
        'code': 200,
        'data': {
            'records': [r.to_dict() for r in pagination.items],
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }
    })


@health_bp.route('/api/health/records/<int:record_id>', methods=['GET'])
@token_required
def get_record(record_id):
    record = HealthRecord.query.filter_by(id=record_id, user_id=request.user_id).first()
    if not record:
        return jsonify({'code': 404, 'message': '记录不存在'}), 404
    return jsonify({'code': 200, 'data': record.to_dict()})


@health_bp.route('/api/health/records/<int:record_id>', methods=['DELETE'])
@token_required
def delete_record(record_id):
    record = HealthRecord.query.filter_by(id=record_id, user_id=request.user_id).first()
    if not record:
        return jsonify({'code': 404, 'message': '记录不存在'}), 404
    db.session.delete(record)
    db.session.commit()
    return jsonify({'code': 200, 'message': '删除成功'})


@health_bp.route('/api/health/latest', methods=['GET'])
@token_required
def get_latest():
    record = HealthRecord.query.filter_by(user_id=request.user_id)\
        .order_by(HealthRecord.record_date.desc()).first()
    return jsonify({
        'code': 200,
        'data': record.to_dict() if record else None
    })


@health_bp.route('/api/health/trends', methods=['GET'])
@token_required
def get_trends():
    days = request.args.get('days', 30, type=int)
    records = HealthRecord.query.filter_by(user_id=request.user_id)\
        .order_by(HealthRecord.record_date.asc())\
        .limit(days).all()

    return jsonify({
        'code': 200,
        'data': {
            'bmi': [{'date': r.record_date.isoformat(), 'value': float(r.bmi)} for r in records if r.bmi],
            'blood_pressure': [{
                'date': r.record_date.isoformat(),
                'systolic': r.systolic_bp,
                'diastolic': r.diastolic_bp
            } for r in records if r.systolic_bp],
            'heart_rate': [{'date': r.record_date.isoformat(), 'value': r.heart_rate} for r in records if r.heart_rate]
        }
    })
