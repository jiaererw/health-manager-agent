from flask import Blueprint, request, jsonify, current_app
from models import db, HealthRecord, AIAssessment
from utils.auth import token_required
import joblib
import numpy as np
import os

ai_bp = Blueprint('ai', __name__)

# 健康建议模板
SUGGESTIONS = {
    '健康': '您的身体状况良好，各项指标均在正常范围内。建议保持当前健康的饮食和运动习惯，定期进行体检。',
    '一般': '您的部分健康指标处于临界值，建议注意饮食均衡，适量增加运动量，定期监测健康指标变化。',
    '风险': '您的健康指标出现异常，建议控制饮食、加强运动，尽快到医院进行详细检查，遵医嘱调整生活方式。',
    '高危': '您的多项健康指标严重异常，强烈建议立即就医，在专业医生指导下进行全面检查和治疗。'
}

RISK_ANALYSIS_TEMPLATES = {
    '健康': '综合分析：体重正常，心血管指标良好，代谢功能正常。继续保持健康生活方式即可。',
    '一般': '综合分析：存在轻度指标异常，可能由于作息不规律或饮食结构不合理导致。建议调整生活习惯。',
    '风险': '综合分析：多项指标超出正常范围，存在心血管疾病或代谢性疾病风险。建议尽快进行专项检查。',
    '高危': '综合分析：健康风险较高，可能存在高血压、糖尿病、肥胖等多种健康问题。请务必重视并就医。'
}


def load_model():
    model_path = current_app.config['MODEL_PATH']
    if os.path.exists(model_path):
        return joblib.load(model_path)
    return None


@ai_bp.route('/api/ai/predict', methods=['POST'])
@token_required
def predict():
    data = request.get_json()
    if not data:
        return jsonify({'code': 400, 'message': '请提供健康数据'}), 400

    age = data.get('age', 30)
    bmi = data.get('bmi', 22)
    systolic_bp = data.get('systolic_bp', 120)
    blood_sugar = data.get('blood_sugar', 5.0)
    heart_rate = data.get('heart_rate', 72)
    medical_history = data.get('medical_history', 0)

    model = load_model()

    if model:
        features = np.array([[age, bmi, systolic_bp, blood_sugar, heart_rate, medical_history]])
        pred = model.predict(features)[0]
        proba = model.predict_proba(features)[0]
        score = round(float(max(proba)) * 100, 2)
        labels = ['健康', '一般', '风险', '高危']

        try:
            health_level = labels[int(pred)]
        except IndexError:
            health_level = labels[0]
    else:
        # 无模型时的规则评估
        risk_score = 0
        if bmi < 18.5 or bmi >= 28:
            risk_score += 25
        elif bmi >= 24:
            risk_score += 15

        if systolic_bp >= 140:
            risk_score += 30
        elif systolic_bp >= 130:
            risk_score += 20
        elif systolic_bp >= 120:
            risk_score += 5

        if blood_sugar >= 7.0:
            risk_score += 25
        elif blood_sugar >= 6.1:
            risk_score += 15

        if heart_rate > 100 or heart_rate < 60:
            risk_score += 10

        if medical_history and str(medical_history) not in ('0', '', '无'):
            risk_score += 10

        if risk_score >= 70:
            health_level = '高危'
        elif risk_score >= 45:
            health_level = '风险'
        elif risk_score >= 20:
            health_level = '一般'
        else:
            health_level = '健康'

        score = min(risk_score, 98)
        score = max(score, 5)

    # 保存评估记录
    health_record_id = data.get('health_record_id')
    assessment = AIAssessment(
        user_id=request.user_id,
        health_record_id=health_record_id,
        health_level=health_level,
        score=score,
        suggestion=SUGGESTIONS.get(health_level, ''),
        risk_analysis=RISK_ANALYSIS_TEMPLATES.get(health_level, '')
    )
    db.session.add(assessment)
    db.session.commit()

    return jsonify({
        'code': 200,
        'data': {
            'id': assessment.id,
            'health_level': health_level,
            'score': score,
            'suggestion': SUGGESTIONS.get(health_level, ''),
            'risk_analysis': RISK_ANALYSIS_TEMPLATES.get(health_level, '')
        }
    })


@ai_bp.route('/api/ai/history', methods=['GET'])
@token_required
def history():
    assessments = AIAssessment.query.filter_by(user_id=request.user_id)\
        .order_by(AIAssessment.created_at.desc()).limit(20).all()
    return jsonify({
        'code': 200,
        'data': [a.to_dict() for a in assessments]
    })
