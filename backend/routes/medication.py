"""
AI用药助手 — Medication Assistant
"""
from flask import Blueprint, request, jsonify
from models import db, Medication
from utils.auth import token_required

med_bp = Blueprint('medication', __name__)


@med_bp.route('/api/medication/search', methods=['GET'])
@token_required
def search_medication():
    """搜索药品"""
    keyword = request.args.get('keyword', '').strip()
    if not keyword:
        return jsonify({'code': 400, 'message': '请输入药品名称'}), 400

    results = Medication.query.filter(
        Medication.name.contains(keyword)
    ).limit(10).all()

    if not results:
        return jsonify({
            'code': 200,
            'data': [],
            'message': '未找到相关药品，请尝试其他关键词。\n\n声明：本数据库仅供参考，不代替医生诊断。'
        })

    return jsonify({
        'code': 200,
        'data': [m.to_dict() for m in results]
    })


@med_bp.route('/api/medication/detail/<int:med_id>', methods=['GET'])
@token_required
def medication_detail(med_id):
    """药品详情"""
    med = Medication.query.get(med_id)
    if not med:
        return jsonify({'code': 404, 'message': '药品不存在'}), 404

    return jsonify({
        'code': 200,
        'data': med.to_dict(),
        'disclaimer': '本信息仅供参考，不代替医生诊断。用药前请仔细阅读说明书，并在医师指导下使用。'
    })


@med_bp.route('/api/medication/hot', methods=['GET'])
@token_required
def hot_medications():
    """热门/常用药品推荐"""
    common = Medication.query.filter_by(is_common=True).limit(8).all()
    return jsonify({
        'code': 200,
        'data': [m.to_dict() for m in common]
    })
