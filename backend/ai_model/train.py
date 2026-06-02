"""
健康风险评估模型训练脚本
使用决策树算法训练模型并保存
"""

import pandas as pd
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import joblib
import os
import random

def generate_training_data(n_samples=5000):
    """生成模拟训练数据集"""
    np.random.seed(42)
    random.seed(42)

    data = []
    for _ in range(n_samples):
        age = random.randint(18, 70)
        bmi = round(random.uniform(16, 35), 1)
        systolic_bp = random.randint(90, 180)
        blood_sugar = round(random.uniform(3.5, 10.0), 1)
        heart_rate = random.randint(50, 120)
        medical_history = random.choices([0, 1], weights=[0.7, 0.3])[0]

        # 基于指标计算健康等级
        risk = 0
        if bmi >= 28:
            risk += 2
        elif bmi >= 24:
            risk += 1

        if systolic_bp >= 140:
            risk += 2
        elif systolic_bp >= 130:
            risk += 1

        if blood_sugar >= 7.0:
            risk += 2
        elif blood_sugar >= 6.1:
            risk += 1

        if heart_rate > 100 or heart_rate < 60:
            risk += 1

        if medical_history == 1:
            risk += 1

        if risk >= 5:
            level = 3  # 高危
        elif risk >= 3:
            level = 2  # 风险
        elif risk >= 1:
            level = 1  # 一般
        else:
            level = 0  # 健康

        data.append([age, bmi, systolic_bp, blood_sugar, heart_rate, medical_history, level])

    df = pd.DataFrame(data, columns=['age', 'bmi', 'systolic_bp', 'blood_sugar', 'heart_rate', 'medical_history', 'health_level'])
    return df


def train_model():
    print("=== 开始训练健康风险评估模型 ===")
    print("生成模拟训练数据...")
    df = generate_training_data(5000)

    print(f"数据集大小: {len(df)} 条")
    print(f"类别分布:\n{df['health_level'].value_counts().sort_index()}")

    X = df[['age', 'bmi', 'systolic_bp', 'blood_sugar', 'heart_rate', 'medical_history']].values
    y = df['health_level'].values

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    model = DecisionTreeClassifier(
        max_depth=8,
        min_samples_split=20,
        min_samples_leaf=10,
        random_state=42
    )
    model.fit(X_train, y_train)

    train_score = model.score(X_train_scaled, y_train)
    test_score = model.score(X_test_scaled, y_test)

    print(f"训练集准确率: {train_score:.4f}")
    print(f"测试集准确率: {test_score:.4f}")

    # 用原始数据（未缩放）重新训练，因为实际使用时直接用原始值
    model_raw = DecisionTreeClassifier(
        max_depth=8,
        min_samples_split=20,
        min_samples_leaf=10,
        random_state=42
    )
    model_raw.fit(X_train, y_train)
    final_score = model_raw.score(X_test, y_test)
    print(f"最终模型准确率: {final_score:.4f}")

    model_dir = os.path.dirname(__file__)
    model_path = os.path.join(model_dir, 'health_model.pkl')
    joblib.dump(model_raw, model_path)
    print(f"模型已保存至: {model_path}")
    print("=== 模型训练完成 ===")


if __name__ == '__main__':
    train_model()
