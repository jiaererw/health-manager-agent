"""
AI饮食规划师 — Diet Planner
"""
from flask import Blueprint, request, jsonify
from models import db, MealPlan
from utils.auth import token_required
from datetime import datetime
import random

diet_bp = Blueprint('diet', __name__)

# ============================================================
# 碳循环配置
# ============================================================
# 每周碳循环节奏（基于科学训练周期）
# 高碳日=训练日 低碳日=休息日 中碳日=轻训日
CARB_CYCLE_WEEK = {
    0: 'high',      # 周一 练腿/背 → 高碳
    1: 'low',       # 周二 休息/有氧 → 低碳
    2: 'high',      # 周三 练胸/肩 → 高碳
    3: 'low',       # 周四 休息/有氧 → 低碳
    4: 'moderate',  # 周五 练臂/核心 → 中碳
    5: 'high',      # 周六 全身训练 → 高碳
    6: 'low',       # 周日 休息 → 低碳
}

# 碳循环三大营养素配比: (protein, fat, carbs)
CARB_MACROS = {
    'high':     (0.25, 0.30, 0.45),  # 高碳日: 碳水为主供能
    'low':      (0.40, 0.45, 0.15),  # 低碳日: 脂肪+蛋白供能
    'moderate': (0.35, 0.35, 0.30),  # 中碳日: 均衡
}

CARB_DAY_LABELS = {
    'high': '高碳日 · 训练日',
    'low': '低碳日 · 休息日',
    'moderate': '中碳日 · 轻训日',
}

def get_today_carb_day():
    """根据星期几返回今日碳循环类型"""
    weekday = datetime.utcnow().weekday()  # 0=Mon, 6=Sun
    return CARB_CYCLE_WEEK.get(weekday, 'moderate')

# ============================================================
# 食物数据库 (每100g/份)
# ============================================================
FOOD_DB = {
    'breakfast': [
        {'name': '鸡蛋（煮）', 'calories': 144, 'protein': 13.3, 'fat': 8.8, 'carbs': 2.8, 'portion': '1个'},
        {'name': '鸡蛋（蒸）', 'calories': 72, 'protein': 6.5, 'fat': 4.4, 'carbs': 1.4, 'portion': '1个'},
        {'name': '燕麦粥', 'calories': 168, 'protein': 7.0, 'fat': 3.6, 'carbs': 30.0, 'portion': '250ml'},
        {'name': '全麦面包', 'calories': 128, 'protein': 6.2, 'fat': 1.5, 'carbs': 24.0, 'portion': '2片'},
        {'name': '小米粥', 'calories': 92, 'protein': 2.8, 'fat': 1.0, 'carbs': 18.0, 'portion': '300ml'},
        {'name': '豆浆', 'calories': 80, 'protein': 7.2, 'fat': 3.0, 'carbs': 4.0, 'portion': '300ml'},
        {'name': '牛奶', 'calories': 135, 'protein': 6.0, 'fat': 7.2, 'carbs': 10.0, 'portion': '250ml'},
        {'name': '玉米', 'calories': 112, 'protein': 4.0, 'fat': 1.2, 'carbs': 22.8, 'portion': '1根'},
        {'name': '红薯', 'calories': 130, 'protein': 1.6, 'fat': 0.2, 'carbs': 29.5, 'portion': '1个(中)'},
        {'name': '酸奶（低脂）', 'calories': 96, 'protein': 5.6, 'fat': 2.0, 'carbs': 14.0, 'portion': '200ml'},
        {'name': '蔬菜沙拉', 'calories': 45, 'protein': 2.0, 'fat': 0.8, 'carbs': 7.0, 'portion': '1份'},
        {'name': '豆腐脑', 'calories': 60, 'protein': 5.0, 'fat': 2.5, 'carbs': 5.0, 'portion': '1碗'},
    ],
    'lunch': [
        {'name': '鸡胸肉', 'calories': 133, 'protein': 31.0, 'fat': 1.2, 'carbs': 0, 'portion': '150g'},
        {'name': '清蒸鱼', 'calories': 140, 'protein': 24.0, 'fat': 5.0, 'carbs': 1.0, 'portion': '150g'},
        {'name': '糙米饭', 'calories': 175, 'protein': 5.0, 'fat': 1.6, 'carbs': 36.0, 'portion': '150g'},
        {'name': '白米饭', 'calories': 195, 'protein': 4.0, 'fat': 0.5, 'carbs': 43.0, 'portion': '150g'},
        {'name': '西兰花', 'calories': 36, 'protein': 4.1, 'fat': 0.6, 'carbs': 4.3, 'portion': '100g'},
        {'name': '番茄炒蛋', 'calories': 128, 'protein': 8.0, 'fat': 8.0, 'carbs': 6.0, 'portion': '1份'},
        {'name': '豆腐', 'calories': 82, 'protein': 8.1, 'fat': 3.7, 'carbs': 4.2, 'portion': '100g'},
        {'name': '青椒肉丝', 'calories': 185, 'protein': 16.0, 'fat': 12.0, 'carbs': 4.0, 'portion': '1份'},
        {'name': '牛肉（瘦）', 'calories': 160, 'protein': 28.0, 'fat': 4.5, 'carbs': 2.0, 'portion': '120g'},
        {'name': '炒青菜', 'calories': 50, 'protein': 2.5, 'fat': 3.0, 'carbs': 3.5, 'portion': '1份'},
        {'name': '紫菜蛋花汤', 'calories': 45, 'protein': 4.0, 'fat': 2.0, 'carbs': 3.0, 'portion': '1碗'},
        {'name': '虾仁', 'calories': 110, 'protein': 22.0, 'fat': 1.2, 'carbs': 2.0, 'portion': '100g'},
    ],
    'dinner': [
        {'name': '沙拉（油醋汁）', 'calories': 90, 'protein': 3.0, 'fat': 5.0, 'carbs': 8.0, 'portion': '1大份'},
        {'name': '清蒸鱼', 'calories': 130, 'protein': 22.0, 'fat': 4.5, 'carbs': 1.0, 'portion': '130g'},
        {'name': '杂粮粥', 'calories': 120, 'protein': 4.0, 'fat': 1.0, 'carbs': 25.0, 'portion': '300ml'},
        {'name': '凉拌黄瓜', 'calories': 30, 'protein': 1.2, 'fat': 1.0, 'carbs': 4.0, 'portion': '1份'},
        {'name': '鸡胸肉沙拉', 'calories': 185, 'protein': 28.0, 'fat': 5.0, 'carbs': 6.0, 'portion': '1份'},
        {'name': '蒸蛋羹', 'calories': 90, 'protein': 8.0, 'fat': 5.5, 'carbs': 2.0, 'portion': '1碗'},
        {'name': '煮玉米', 'calories': 112, 'protein': 4.0, 'fat': 1.2, 'carbs': 22.8, 'portion': '1根'},
        {'name': '冬瓜汤', 'calories': 35, 'protein': 1.0, 'fat': 0.5, 'carbs': 6.0, 'portion': '1碗'},
        {'name': '菌菇汤', 'calories': 55, 'protein': 3.0, 'fat': 1.5, 'carbs': 7.0, 'portion': '1碗'},
        {'name': '豆腐沙拉', 'calories': 110, 'protein': 8.0, 'fat': 5.0, 'carbs': 8.0, 'portion': '1份'},
        {'name': '蒸南瓜', 'calories': 44, 'protein': 1.4, 'fat': 0.2, 'carbs': 10.0, 'portion': '150g'},
        {'name': '西芹炒木耳', 'calories': 68, 'protein': 3.2, 'fat': 3.5, 'carbs': 7.0, 'portion': '1份'},
    ],
    'snack': [
        {'name': '苹果', 'calories': 80, 'protein': 0.3, 'fat': 0.2, 'carbs': 20.0, 'portion': '1个(中)'},
        {'name': '香蕉', 'calories': 105, 'protein': 1.4, 'fat': 0.4, 'carbs': 27.0, 'portion': '1根'},
        {'name': '坚果（混合）', 'calories': 170, 'protein': 5.0, 'fat': 15.0, 'carbs': 6.0, 'portion': '30g'},
        {'name': '酸奶', 'calories': 110, 'protein': 5.0, 'fat': 2.5, 'carbs': 16.0, 'portion': '200ml'},
        {'name': '黄瓜', 'calories': 16, 'protein': 0.8, 'fat': 0.2, 'carbs': 2.9, 'portion': '1根'},
        {'name': '圣女果', 'calories': 25, 'protein': 1.0, 'fat': 0.2, 'carbs': 5.0, 'portion': '10颗'},
    ]
}


def calc_bmr(height, weight, age, gender):
    """Mifflin-St Jeor 公式计算基础代谢率"""
    if gender in ('女', '女性'):
        return 10 * weight + 6.25 * height - 5 * age - 161
    else:
        return 10 * weight + 6.25 * height - 5 * age + 5


def calc_tdee(bmr, activity_level='moderate'):
    """根据活动量计算每日总消耗"""
    multipliers = {
        'sedentary': 1.2,      # 久坐不动
        'light': 1.375,        # 轻度活动（每周1-3次）
        'moderate': 1.55,      # 中度活动（每周3-5次）
        'active': 1.725,       # 活跃（每周6-7次）
        'very_active': 1.9     # 高强度
    }
    return bmr * multipliers.get(activity_level, 1.55)


@diet_bp.route('/api/diet/plan', methods=['POST'])
@token_required
def generate_plan():
    """
    生成饮食计划
    输入: height(cm), weight(kg), age, gender, goal('减肥'/'增肌'/'保持'), target_kg, target_months
    """
    data = request.get_json()
    if not data:
        return jsonify({'code': 400, 'message': '请提供身体数据'}), 400

    height = float(data.get('height', 170))
    weight = float(data.get('weight', 65))
    age = int(data.get('age', 30))
    gender = data.get('gender', '男')
    goal = data.get('goal', '保持')          # 减肥 / 增肌 / 保持
    target_kg = float(data.get('target_kg', 0))  # 目标减/增重 kg
    target_months = int(data.get('target_months', 3))  # 目标时间(月)
    activity = data.get('activity', 'moderate')

    bmr = calc_bmr(height, weight, age, gender)
    tdee = calc_tdee(bmr, activity)
    bmi = weight / ((height / 100) ** 2)

    # 判断碳循环日类型
    carb_day = get_today_carb_day()
    carb_day_label = CARB_DAY_LABELS[carb_day]

    # 根据目标调整每日摄入
    if goal == '减肥':
        daily_deficit = (target_kg * 7700) / (target_months * 30)
        daily_cal_target = max(tdee - daily_deficit, 1200)
        daily_cal_target = min(daily_cal_target, tdee - 300)
    elif goal == '增肌':
        daily_cal_target = tdee + 300
    elif goal == '碳循环':
        # 碳循环: 高碳日多摄入(维持TDEE)，低碳日少摄入(略低于TDEE)
        if carb_day == 'high':
            daily_cal_target = tdee  # 训练日维持能量
        elif carb_day == 'low':
            daily_cal_target = max(tdee - 200, 1200)  # 休息日轻微热量缺口
        else:
            daily_cal_target = max(tdee - 100, 1300)  # 中碳日略低
    else:
        daily_cal_target = tdee

    daily_cal_target = round(daily_cal_target)

    # 三大营养素分配
    if goal == '减肥':
        protein_ratio, fat_ratio, carb_ratio = 0.35, 0.25, 0.40
    elif goal == '增肌':
        protein_ratio, fat_ratio, carb_ratio = 0.30, 0.25, 0.45
    elif goal == '碳循环':
        protein_ratio, fat_ratio, carb_ratio = CARB_MACROS[carb_day]
    else:
        protein_ratio, fat_ratio, carb_ratio = 0.25, 0.30, 0.45

    # 碳循环日最大碳水量约束
    max_carb_ratio = carb_ratio + 0.10 if goal == '碳循环' else None

    # 生成一日三餐
    def pick_meal(meal_type, cal_budget):
        candidates = FOOD_DB[meal_type]
        # 碳循环模式下过滤高碳食物
        if max_carb_ratio is not None:
            max_carb_cal = cal_budget * max_carb_ratio
            filtered = [f for f in candidates if f['carbs'] * 4 <= max_carb_cal * 1.2]
            if len(filtered) >= 3:
                candidates = filtered
        random.shuffle(candidates)
        selected = []
        total_cal = 0
        for food in candidates:
            if total_cal + food['calories'] <= cal_budget * 1.1:
                selected.append(food)
                total_cal += food['calories']
            if len(selected) >= 3:
                break
        if len(selected) < 2:
            selected = candidates[:2]
            total_cal = sum(f['calories'] for f in selected)
        return selected, round(total_cal)

    breakfast_cal = round(daily_cal_target * 0.30)
    lunch_cal = round(daily_cal_target * 0.40)
    dinner_cal = round(daily_cal_target * 0.25)
    snack_cal = round(daily_cal_target * 0.05)

    breakfast, bf_cal = pick_meal('breakfast', breakfast_cal)
    lunch, lu_cal = pick_meal('lunch', lunch_cal)
    dinner, dn_cal = pick_meal('dinner', dinner_cal)

    # 加餐
    snack = random.sample(FOOD_DB['snack'], min(2, len(FOOD_DB['snack'])))
    sn_cal = round(sum(f['calories'] for f in snack))

    plan_cal = bf_cal + lu_cal + dn_cal + sn_cal

    return jsonify({
        'code': 200,
        'data': {
            'user_info': {
                'bmi': round(bmi, 1),
                'bmi_status': '偏瘦' if bmi < 18.5 else '正常' if bmi < 24 else '偏重' if bmi < 28 else '肥胖',
                'bmr': round(bmr),
                'tdee': round(tdee),
                'daily_cal_target': daily_cal_target,
                'goal': goal,
                'carb_day': carb_day,
                'carb_day_label': carb_day_label,
                'protein_g': round(daily_cal_target * protein_ratio / 4),
                'fat_g': round(daily_cal_target * fat_ratio / 9),
                'carbs_g': round(daily_cal_target * carb_ratio / 4),
            },
            'today_plan': {
                'breakfast': {'items': breakfast, 'calories': bf_cal},
                'lunch': {'items': lunch, 'calories': lu_cal},
                'dinner': {'items': dinner, 'calories': dn_cal},
                'snack': {'items': snack, 'calories': sn_cal},
                'total_calories': plan_cal,
            }
        },
        'disclaimer': '本饮食计划由AI生成，仅供参考，不代替专业营养师建议。'
    })


@diet_bp.route('/api/diet/weekly-menu', methods=['POST'])
@token_required
def weekly_menu():
    """
    生成一周菜单（7天三餐）
    参数同 /api/diet/plan
    """
    data = request.get_json()
    if not data:
        return jsonify({'code': 400, 'message': '请提供身体数据'}), 400

    height = float(data.get('height', 170))
    weight = float(data.get('weight', 65))
    age = int(data.get('age', 30))
    gender = data.get('gender', '男')
    goal = data.get('goal', '保持')
    target_kg = float(data.get('target_kg', 0))
    target_months = int(data.get('target_months', 3))
    activity = data.get('activity', 'moderate')

    bmr = calc_bmr(height, weight, age, gender)
    tdee = calc_tdee(bmr, activity)
    bmi = weight / ((height / 100) ** 2)

    # 周菜单基础热量
    if goal == '减肥':
        daily_deficit = (target_kg * 7700) / (target_months * 30)
        base_cal = max(tdee - daily_deficit, 1200)
        base_cal = min(base_cal, tdee - 300)
    elif goal == '增肌':
        base_cal = tdee + 300
    else:
        base_cal = tdee
    base_cal = round(base_cal)

    weekdays = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    menu = []

    used_bf = set()
    used_lu = set()
    used_dn = set()

    for i, day in enumerate(weekdays):
        # 碳循环日类型
        carb_day = CARB_CYCLE_WEEK.get(i, 'moderate')

        # 根据碳循环调整每日热量
        if goal == '碳循环':
            if carb_day == 'high':
                day_cal = tdee
            elif carb_day == 'low':
                day_cal = max(tdee - 200, 1200)
            else:
                day_cal = max(tdee - 100, 1300)
            day_cal = round(day_cal)
            protein_ratio, fat_ratio, carb_ratio = CARB_MACROS[carb_day]
            max_carb_r = carb_ratio + 0.10
        else:
            day_cal = base_cal
            max_carb_r = None

        breakfast_cal = round(day_cal * 0.30)
        lunch_cal = round(day_cal * 0.40)
        dinner_cal = round(day_cal * 0.25)

        def pick_unique(pool, cal_budget, used, max_carb_ratio=None):
            candidates = [f for f in pool if f['name'] not in used]
            if len(candidates) < 3:
                used.clear()
                candidates = pool
            if max_carb_ratio is not None:
                max_carb_cal = cal_budget * max_carb_ratio
                filtered = [f for f in candidates if f['carbs'] * 4 <= max_carb_cal * 1.2]
                if len(filtered) >= 3:
                    candidates = filtered
            random.shuffle(candidates)
            selected = []
            total = 0
            for food in candidates:
                if total + food['calories'] <= cal_budget * 1.1:
                    selected.append(food)
                    total += food['calories']
                    used.add(food['name'])
                if len(selected) >= 3:
                    break
            if len(selected) < 2:
                selected = candidates[:2]
                total = sum(f['calories'] for f in selected)
            return selected, round(total)

        bf, bf_cal = pick_unique(FOOD_DB['breakfast'], breakfast_cal, used_bf, max_carb_r)
        lu, lu_cal = pick_unique(FOOD_DB['lunch'], lunch_cal, used_lu, max_carb_r)
        dn, dn_cal = pick_unique(FOOD_DB['dinner'], dinner_cal, used_dn, max_carb_r)

        carb_label = CARB_DAY_LABELS.get(carb_day, '') if goal == '碳循环' else ''

        menu.append({
            'day': day,
            'carb_day': carb_day if goal == '碳循环' else '',
            'carb_day_label': carb_label,
            'breakfast': bf,
            'lunch': lu,
            'dinner': dn,
            'day_calories': bf_cal + lu_cal + dn_cal
        })

    return jsonify({
        'code': 200,
        'data': {
            'user_info': {
                'bmi': round(bmi, 1),
                'bmi_status': '偏瘦' if bmi < 18.5 else '正常' if bmi < 24 else '偏重' if bmi < 28 else '肥胖',
                'daily_cal_target': base_cal,
                'goal': goal,
            },
            'weekly_menu': menu,
        },
        'disclaimer': '本一周菜单由AI生成，仅供参考，不代替专业营养师建议。'
    })


# ============================================================
# 饮食计划存储与同步
# ============================================================

@diet_bp.route('/api/diet/meal-plan', methods=['GET'])
@token_required
def get_meal_plan():
    """获取用户已保存的饮食计划"""
    user_id = request.user_id
    meal_plan = MealPlan.query.filter_by(
        user_id=user_id, plan_type='today'
    ).order_by(MealPlan.updated_at.desc()).first()

    if not meal_plan:
        return jsonify({
            'code': 200,
            'data': None,
            'message': '暂无保存的饮食计划'
        })

    return jsonify({
        'code': 200,
        'data': meal_plan.to_dict()
    })


@diet_bp.route('/api/diet/meal-plan/sync', methods=['POST'])
@token_required
def sync_meal_plan():
    """同步/保存饮食计划到数据库"""
    user_id = request.user_id
    data = request.get_json()
    if not data:
        return jsonify({'code': 400, 'message': '请提供饮食计划数据'}), 400

    plan_data = data.get('plan_data')
    params = data.get('params')
    carb_day = data.get('carb_day', '')
    plan_type = data.get('plan_type', 'today')

    if not plan_data:
        return jsonify({'code': 400, 'message': '缺少 plan_data'}), 400

    # 查询已存在的计划
    existing = MealPlan.query.filter_by(
        user_id=user_id, plan_type=plan_type
    ).first()

    if existing:
        existing.plan_data = plan_data
        existing.params = params
        existing.carb_day = carb_day
        existing.updated_at = datetime.utcnow()
    else:
        meal_plan = MealPlan(
            user_id=user_id,
            plan_type=plan_type,
            plan_data=plan_data,
            params=params,
            carb_day=carb_day
        )
        db.session.add(meal_plan)

    db.session.commit()

    return jsonify({
        'code': 200,
        'message': '饮食计划已同步至首页'
    })
