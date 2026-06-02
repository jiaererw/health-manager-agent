from flask import Blueprint, request, jsonify
from models import db, HealthRecord, HealthReport, AIAssessment
from utils.auth import token_required
from datetime import date

report_bp = Blueprint('report', __name__)


def evaluate_bmi(bmi):
    if bmi < 18.5:
        return '偏瘦'
    elif bmi < 24:
        return '正常'
    elif bmi < 28:
        return '偏重'
    else:
        return '肥胖'


def evaluate_bp(systolic, diastolic):
    if systolic < 120 and diastolic < 80:
        return '正常'
    elif systolic < 130 and diastolic < 85:
        return '正常高值'
    elif systolic < 140 or diastolic < 90:
        return '偏高'
    else:
        return '高血压'


def evaluate_blood_sugar(bs):
    if bs < 3.9:
        return '偏低'
    elif bs < 6.1:
        return '正常'
    elif bs < 7.0:
        return '偏高'
    else:
        return '高血糖'


def evaluate_heart_rate(hr):
    if 60 <= hr <= 100:
        return '正常'
    elif hr > 100:
        return '偏快'
    else:
        return '偏慢'


@report_bp.route('/api/report/generate', methods=['POST'])
@token_required
def generate():
    record = HealthRecord.query.filter_by(user_id=request.user_id)\
        .order_by(HealthRecord.record_date.desc()).first()

    if not record:
        return jsonify({'code': 400, 'message': '暂无健康数据，请先录入'}), 400

    bmi_status = evaluate_bmi(float(record.bmi)) if record.bmi else '未知'
    bp_status = evaluate_bp(record.systolic_bp or 0, record.diastolic_bp or 0) if record.systolic_bp else '未知'
    bs_status = evaluate_blood_sugar(float(record.blood_sugar)) if record.blood_sugar else '未知'
    hr_status = evaluate_heart_rate(record.heart_rate) if record.heart_rate else '未知'

    # 综合评级
    statuses = [bmi_status, bp_status, bs_status, hr_status]
    bad_count = sum(1 for s in statuses if s not in ('正常', '未知'))

    if bad_count == 0:
        overall = '健康'
        summary = '各项健康指标正常，身体状况良好。'
        suggestions = '保持当前的生活习惯，坚持每周3-5次运动，均衡饮食。'
    elif bad_count == 1:
        overall = '一般'
        summary = '有一项健康指标异常，需要引起注意。'
        suggestions = '针对异常指标进行调整，改善生活习惯，定期复查。'
    elif bad_count == 2:
        overall = '风险'
        summary = '多项健康指标异常，存在健康风险。'
        suggestions = '建议尽快就医检查，在医生指导下制定改善计划。'
    else:
        overall = '高危'
        summary = '多项指标严重异常，健康风险较高。'
        suggestions = '强烈建议立即就医，进行全面健康检查。'

    report = HealthReport(
        user_id=request.user_id,
        report_date=date.today(),
        bmi_score=record.bmi,
        bmi_status=bmi_status,
        blood_pressure_status=bp_status,
        blood_sugar_status=bs_status,
        heart_rate_status=hr_status,
        overall_level=overall,
        summary=summary,
        suggestions=suggestions
    )
    db.session.add(report)
    db.session.commit()

    return jsonify({
        'code': 200,
        'message': '报告生成成功',
        'data': report.to_dict()
    })


@report_bp.route('/api/report/latest', methods=['GET'])
@token_required
def latest():
    report = HealthReport.query.filter_by(user_id=request.user_id)\
        .order_by(HealthReport.created_at.desc()).first()
    return jsonify({
        'code': 200,
        'data': report.to_dict() if report else None
    })


@report_bp.route('/api/report/history', methods=['GET'])
@token_required
def history():
    reports = HealthReport.query.filter_by(user_id=request.user_id)\
        .order_by(HealthReport.created_at.desc()).limit(20).all()
    return jsonify({
        'code': 200,
        'data': [r.to_dict() for r in reports]
    })
