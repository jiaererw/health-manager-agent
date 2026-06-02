from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    phone = db.Column(db.String(20), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    age = db.Column(db.Integer)
    gender = db.Column(db.Enum('男', '女', '保密'), default='保密')
    avatar = db.Column(db.String(255), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    health_records = db.relationship('HealthRecord', backref='user', lazy=True, cascade='all, delete-orphan')
    assessments = db.relationship('AIAssessment', backref='user', lazy=True, cascade='all, delete-orphan')
    reports = db.relationship('HealthReport', backref='user', lazy=True, cascade='all, delete-orphan')
    reminder = db.relationship('ReminderSetting', backref='user', uselist=False, lazy=True, cascade='all, delete-orphan')
    meal_plans = db.relationship('MealPlan', backref='user', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'phone': self.phone,
            'age': self.age,
            'gender': self.gender,
            'avatar': self.avatar,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class HealthRecord(db.Model):
    __tablename__ = 'health_records'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    height = db.Column(db.Numeric(5, 2))
    weight = db.Column(db.Numeric(5, 2))
    bmi = db.Column(db.Numeric(5, 2))
    systolic_bp = db.Column(db.Integer)
    diastolic_bp = db.Column(db.Integer)
    blood_sugar = db.Column(db.Numeric(5, 2))
    heart_rate = db.Column(db.Integer)
    medical_history = db.Column(db.String(500))
    record_date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'height': float(self.height) if self.height else None,
            'weight': float(self.weight) if self.weight else None,
            'bmi': float(self.bmi) if self.bmi else None,
            'systolic_bp': self.systolic_bp,
            'diastolic_bp': self.diastolic_bp,
            'blood_sugar': float(self.blood_sugar) if self.blood_sugar else None,
            'heart_rate': self.heart_rate,
            'medical_history': self.medical_history,
            'record_date': self.record_date.isoformat() if self.record_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class AIAssessment(db.Model):
    __tablename__ = 'ai_assessments'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    health_record_id = db.Column(db.Integer, db.ForeignKey('health_records.id', ondelete='SET NULL'))
    health_level = db.Column(db.Enum('健康', '一般', '风险', '高危'), nullable=False)
    score = db.Column(db.Numeric(5, 2))
    suggestion = db.Column(db.Text)
    risk_analysis = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'health_record_id': self.health_record_id,
            'health_level': self.health_level,
            'score': float(self.score) if self.score else None,
            'suggestion': self.suggestion,
            'risk_analysis': self.risk_analysis,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class HealthReport(db.Model):
    __tablename__ = 'health_reports'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    report_date = db.Column(db.Date, nullable=False)
    bmi_score = db.Column(db.Numeric(5, 2))
    bmi_status = db.Column(db.String(20))
    blood_pressure_status = db.Column(db.String(20))
    blood_sugar_status = db.Column(db.String(20))
    heart_rate_status = db.Column(db.String(20))
    overall_level = db.Column(db.String(20))
    summary = db.Column(db.Text)
    suggestions = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'report_date': self.report_date.isoformat() if self.report_date else None,
            'bmi_score': float(self.bmi_score) if self.bmi_score else None,
            'bmi_status': self.bmi_status,
            'blood_pressure_status': self.blood_pressure_status,
            'blood_sugar_status': self.blood_sugar_status,
            'heart_rate_status': self.heart_rate_status,
            'overall_level': self.overall_level,
            'summary': self.summary,
            'suggestions': self.suggestions,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Medication(db.Model):
    """药品数据库"""
    __tablename__ = 'medications'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    category = db.Column(db.String(50), comment='药品类别')
    efficacy = db.Column(db.Text, comment='功效')
    indications = db.Column(db.Text, comment='适用症')
    precautions = db.Column(db.Text, comment='注意事项')
    side_effects = db.Column(db.Text, comment='常见副作用')
    dosage = db.Column(db.Text, comment='用法用量')
    is_common = db.Column(db.Boolean, default=False, comment='是否为常用药品')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'efficacy': self.efficacy,
            'indications': self.indications,
            'precautions': self.precautions,
            'side_effects': self.side_effects,
            'dosage': self.dosage,
            'is_common': self.is_common,
        }


class MealPlan(db.Model):
    """用户饮食计划"""
    __tablename__ = 'meal_plans'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    plan_type = db.Column(db.Enum('today', 'weekly'), nullable=False, comment='计划类型')
    plan_data = db.Column(db.JSON, nullable=False, comment='饮食计划数据')
    params = db.Column(db.JSON, comment='用户参数(height/weight/age/gender/goal)')
    carb_day = db.Column(db.String(20), comment='碳循环日类型(high/low/moderate)')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('user_id', 'plan_type', name='unique_user_plan'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'plan_type': self.plan_type,
            'plan_data': self.plan_data,
            'params': self.params,
            'carb_day': self.carb_day,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }


class ReminderSetting(db.Model):
    __tablename__ = 'reminder_settings'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    water_reminder = db.Column(db.Boolean, default=True)
    water_interval = db.Column(db.Integer, default=60)
    exercise_reminder = db.Column(db.Boolean, default=True)
    exercise_time = db.Column(db.String(10), default='08:00')
    checkup_reminder = db.Column(db.Boolean, default=True)
    checkup_date = db.Column(db.String(10), default='01-15')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'water_reminder': self.water_reminder,
            'water_interval': self.water_interval,
            'exercise_reminder': self.exercise_reminder,
            'exercise_time': self.exercise_time,
            'checkup_reminder': self.checkup_reminder,
            'checkup_date': self.checkup_date
        }
