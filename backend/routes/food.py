"""
AI拍照识别食物 — Food Scanner
"""
import os
import uuid
from flask import Blueprint, request, jsonify, current_app
from utils.auth import token_required
from werkzeug.utils import secure_filename

food_bp = Blueprint('food', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

# ============================================================
# 模拟AI识别食物数据库
# 实际生产环境应接入多模态大模型API（GPT-4V / Claude Vision）
# ============================================================
FOOD_RECOGNITION_DB = {
    '汉堡': {'name': '汉堡', 'calories': 450, 'protein': 26, 'fat': 22, 'carbs': 38, 'category': '快餐'},
    '可乐': {'name': '可乐', 'calories': 140, 'protein': 0, 'fat': 0, 'carbs': 35, 'category': '饮料'},
    '薯条': {'name': '薯条', 'calories': 365, 'protein': 4, 'fat': 17, 'carbs': 48, 'category': '快餐'},
    '炸鸡': {'name': '炸鸡', 'calories': 420, 'protein': 28, 'fat': 24, 'carbs': 20, 'category': '快餐'},
    '披萨': {'name': '披萨', 'calories': 380, 'protein': 16, 'fat': 18, 'carbs': 40, 'category': '快餐'},
    '沙拉': {'name': '沙拉', 'calories': 120, 'protein': 5, 'fat': 6, 'carbs': 12, 'category': '健康'},
    '鸡胸肉': {'name': '鸡胸肉', 'calories': 200, 'protein': 40, 'fat': 2, 'carbs': 0, 'category': '高蛋白'},
    '米饭': {'name': '米饭', 'calories': 260, 'protein': 5, 'fat': 0.6, 'carbs': 58, 'category': '主食'},
    '面条': {'name': '面条', 'calories': 350, 'protein': 12, 'fat': 2, 'carbs': 70, 'category': '主食'},
    '饺子': {'name': '饺子', 'calories': 320, 'protein': 15, 'fat': 12, 'carbs': 40, 'category': '主食'},
    '蛋糕': {'name': '蛋糕', 'calories': 380, 'protein': 6, 'fat': 18, 'carbs': 50, 'category': '甜点'},
    '冰淇淋': {'name': '冰淇淋', 'calories': 220, 'protein': 4, 'fat': 12, 'carbs': 28, 'category': '甜点'},
    '奶茶': {'name': '奶茶', 'calories': 350, 'protein': 5, 'fat': 8, 'carbs': 65, 'category': '饮料'},
    '咖啡': {'name': '咖啡', 'calories': 5, 'protein': 0.3, 'fat': 0, 'carbs': 0.5, 'category': '饮料'},
    '三明治': {'name': '三明治', 'calories': 320, 'protein': 18, 'fat': 14, 'carbs': 32, 'category': '简餐'},
    '寿司': {'name': '寿司', 'calories': 280, 'protein': 14, 'fat': 2, 'carbs': 50, 'category': '日料'},
    '火锅': {'name': '火锅（单人份）', 'calories': 800, 'protein': 45, 'fat': 55, 'carbs': 30, 'category': '聚餐'},
    '烧烤': {'name': '烧烤（单人份）', 'calories': 650, 'protein': 40, 'fat': 45, 'carbs': 15, 'category': '聚餐'},
    '苹果': {'name': '苹果', 'calories': 80, 'protein': 0.3, 'fat': 0.2, 'carbs': 20, 'category': '水果'},
    '香蕉': {'name': '香蕉', 'calories': 105, 'protein': 1.4, 'fat': 0.4, 'carbs': 27, 'category': '水果'},
    '西兰花': {'name': '西兰花', 'calories': 36, 'protein': 4, 'fat': 0.6, 'carbs': 4, 'category': '蔬菜'},
    '鸡蛋': {'name': '鸡蛋', 'calories': 72, 'protein': 6.5, 'fat': 4.4, 'carbs': 1.4, 'category': '高蛋白'},
    '牛排': {'name': '牛排', 'calories': 350, 'protein': 35, 'fat': 22, 'carbs': 2, 'category': '高蛋白'},
    '牛奶': {'name': '牛奶', 'calories': 135, 'protein': 6, 'fat': 7.2, 'carbs': 10, 'category': '饮料'},
    '面包': {'name': '面包', 'calories': 265, 'protein': 9, 'fat': 3, 'carbs': 50, 'category': '主食'},
    '包子': {'name': '包子', 'calories': 200, 'protein': 8, 'fat': 6, 'carbs': 30, 'category': '主食'},
    '油条': {'name': '油条', 'calories': 386, 'protein': 6, 'fat': 19, 'carbs': 50, 'category': '油炸'},
    '麻辣烫': {'name': '麻辣烫', 'calories': 550, 'protein': 25, 'fat': 30, 'carbs': 40, 'category': '小吃'},
    '炒饭': {'name': '炒饭', 'calories': 480, 'protein': 12, 'fat': 18, 'carbs': 65, 'category': '主食'},
    '拉面': {'name': '拉面', 'calories': 420, 'protein': 15, 'fat': 10, 'carbs': 68, 'category': '主食'},
}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def simulate_recognize():
    """
    模拟AI图像识别 —— 从食物数据库中随机识别2-4种食物
    实际生产环境替换为: GPT-4V / Claude Vision / 百度AI / 腾讯AI 调用
    """
    import random
    all_foods = list(FOOD_RECOGNITION_DB.keys())
    count = random.randint(2, 4)
    recognized_names = random.sample(all_foods, min(count, len(all_foods)))
    return [FOOD_RECOGNITION_DB[name] for name in recognized_names]


@food_bp.route('/api/food/scan', methods=['POST'])
@token_required
def scan_food():
    """
    上传食物图片 → AI识别 → 返回营养成分分析
    """
    if 'file' not in request.files:
        return jsonify({'code': 400, 'message': '请上传食物照片'}), 400

    file = request.files['file']
    if not file.filename:
        return jsonify({'code': 400, 'message': '请选择图片文件'}), 400

    if not allowed_file(file.filename):
        return jsonify({'code': 400, 'message': '仅支持 png/jpg/jpeg/gif/webp 格式'}), 400

    # 保存图片
    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"food_{uuid.uuid4().hex}.{ext}"
    upload_dir = os.path.join(current_app.root_path, 'uploads', 'food')
    os.makedirs(upload_dir, exist_ok=True)
    file.save(os.path.join(upload_dir, filename))

    # 模拟AI识别（实际应调用多模态模型API）
    foods = simulate_recognize()

    # 计算营养总和
    total_calories = round(sum(f['calories'] for f in foods))
    total_protein = round(sum(f['protein'] for f in foods), 1)
    total_fat = round(sum(f['fat'] for f in foods), 1)
    total_carbs = round(sum(f['carbs'] for f in foods), 1)

    # 评估与建议（以2000kcal为参考日摄入）
    daily_ref = 2000
    cal_ratio = total_calories / daily_ref * 100
    meal_ratio = total_calories / (daily_ref / 3) * 100  # 三餐均分

    if cal_ratio > 50:
        level = '偏高'
        suggestion = f'本餐热量约占全天推荐的{cal_ratio:.0f}%，已超过一餐推荐量。建议下一餐减少主食和高脂食物摄入，多选择蔬菜和瘦肉。'
    elif cal_ratio > 35:
        level = '适中偏高'
        suggestion = '本餐热量略高，建议晚餐选择清淡食物，如沙拉、蒸鱼、杂粮粥等。'
    elif cal_ratio > 20:
        level = '适中'
        suggestion = '本餐热量适中，营养结构较为合理，请继续保持。'
    else:
        level = '偏低'
        suggestion = '本餐热量偏低，建议适当增加蛋白质和蔬菜摄入，保证营养均衡。'

    return jsonify({
        'code': 200,
        'data': {
            'image_url': f'/uploads/food/{filename}',
            'foods': foods,
            'nutrition': {
                'total_calories': total_calories,
                'total_protein': total_protein,
                'total_fat': total_fat,
                'total_carbs': total_carbs,
                'meal_ratio': round(meal_ratio),
                'level': level,
            },
            'suggestion': suggestion,
        },
        'disclaimer': '本识别结果由AI生成，食物识别可能存在误差，营养成分数据仅供参考。'
    })


@food_bp.route('/api/food/scan/detail', methods=['POST'])
@token_required
def scan_food_detail():
    """
    手动输入食物名称进行分析（备用方案，不需要上传图片）
    """
    data = request.get_json()
    if not data or 'foods' not in data:
        return jsonify({'code': 400, 'message': '请输入食物名称列表'}), 400

    food_names = data['foods']
    recognized = []
    not_found = []

    for name in food_names:
        matched = None
        for key, info in FOOD_RECOGNITION_DB.items():
            if name.strip() in key or key in name.strip():
                matched = info
                break
        if matched:
            recognized.append(matched)
        else:
            not_found.append(name)

    total_calories = round(sum(f['calories'] for f in recognized))
    total_protein = round(sum(f['protein'] for f in recognized), 1)
    total_fat = round(sum(f['fat'] for f in recognized), 1)
    total_carbs = round(sum(f['carbs'] for f in recognized), 1)

    meal_ratio = total_calories / (2000 / 3) * 100

    if meal_ratio > 150:
        suggestion = '本餐热量严重超标，建议下一餐减少碳水和脂肪摄入。'
    elif meal_ratio > 100:
        suggestion = '本餐热量超标，建议晚餐减少碳水摄入，多吃蔬菜。'
    else:
        suggestion = '本餐热量适中，营养结构较为合理。'

    return jsonify({
        'code': 200,
        'data': {
            'foods': recognized,
            'not_found': not_found,
            'nutrition': {
                'total_calories': total_calories,
                'total_protein': total_protein,
                'total_fat': total_fat,
                'total_carbs': total_carbs,
                'meal_ratio': round(meal_ratio),
            },
            'suggestion': suggestion,
        },
        'disclaimer': '本分析仅供参考，不代替专业营养师建议。'
    })
