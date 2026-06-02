# 🏥 健康管家 Agent — 校园/社区健康管理小程序

基于 **微信小程序 + Flask + MySQL + AI 决策树** 的轻量化健康管理平台，面向校园和社区用户，提供健康数据录入、AI 智能评估、健康报告生成、趋势分析、用药助手、饮食规划和提醒设置等功能。
欢迎补充纠正(๑•̀ㅂ•́)و✧

---

## 📁 项目结构

```
health-manager-agent/
├── backend/                    # Flask 后端
│   ├── app.py                  # 应用入口（启动时自动建库建表）
│   ├── config.py               # 配置（数据库、JWT、模型路径）
│   ├── requirements.txt        # Python 依赖
│   ├── models/
│   │   └── __init__.py         # 数据模型（7 张表）
│   ├── routes/
│   │   ├── auth.py             # 认证（注册/登录/个人信息/头像上传）
│   │   ├── health.py           # 健康数据 CRUD + 趋势
│   │   ├── ai.py               # AI 评估
│   │   ├── report.py           # 健康报告
│   │   ├── reminder.py         # 提醒设置
│   │   ├── medication.py       # 用药助手
│   │   ├── diet.py             # 饮食规划
│   │   └── food.py             # 食物识别
│   ├── utils/
│   │   ├── auth.py             # JWT Token 工具
│   │   └── logger.py           # 日志配置（文件 + 控制台，按大小滚动）
│   └── ai_model/
│       └── train.py            # 决策树模型训练脚本
├── database/
│   └── init.sql                # 测试数据导入（可重复执行）
└── miniapp/                    # 微信小程序前端
    ├── app.js / app.json / app.wxss
    ├── pages/                  # 15 个页面
    │   ├── splash/             # 启动页
    │   ├── intro/              # 引导页（协议确认）
    │   ├── login/              # 登录页
    │   ├── register/           # 注册页
    │   ├── home/               # 首页（健康指数环 / AI 管家入口）
    │   ├── health-form/        # 健康数据录入
    │   ├── ai-assess/          # AI 评估
    │   ├── report/             # 健康报告
    │   ├── history/            # 历史记录
    │   ├── trends/             # 趋势图表
    │   ├── profile/            # 个人中心
    │   ├── reminder/           # 健康提醒
    │   ├── medication/         # AI 用药助手
    │   ├── diet/               # AI 饮食规划师
    │   └── food-scan/          # AI 食物识别
    └── utils/
        └── api.js              # API 请求封装
```

---

## 🛠 技术栈

| 层 | 技术 |
|------|------|
| 前端 | 微信小程序原生（WXML + WXSS + JavaScript） |
| 后端 | Python Flask 3.0 + Flask-CORS + SQLAlchemy |
| 数据库 | MySQL 8.0（PyMySQL 驱动） |
| AI | scikit-learn 1.3 决策树 + 规则兜底 |
| 认证 | JWT Token（PyJWT） |
| 日志 | Python logging + RotatingFileHandler |

---

## ✨ 功能特性

### 1. 用户认证
- 手机号 + 密码注册/登录
- JWT Token 鉴权，Token 本地持久化
- 启动页自动检测已保存 Token 实现自动登录
- 游客模式（未登录可浏览，操作时提示登录）

### 2. 健康数据管理
- BMI（身高/体重自动计算）、血压、血糖、心率、病史录入
- 数据分页查询，支持按日期范围筛选
- 最新数据快照、趋势统计（近 30 天折线数据）

### 3. AI 智能评估
- 基于 scikit-learn 决策树模型的健康评级
- 四级分类：**健康 / 一般 / 风险 / 高危**
- 无模型时自动降级为规则评估（加权评分）

### 4. 健康报告
- 基于最新健康数据自动生成综合报告
- 逐项评估 BMI、血压、血糖、心率状态
- 汇总评级 + 个性化建议指导

### 5. 健康提醒
- 喝水提醒（可设间隔分钟数）
- 运动提醒（可设每日时间）
- 体检提醒（可设每年日期）

### 6. 头像自定义
- 相册/相机选择上传，支持 png/jpg/jpeg/gif/webp
- UUID 命名 + 缓存版本号，即时刷新
- 自动清理旧头像文件

### 7. AI 智能服务
- **AI 用药助手** — 药品查询、安全用药指导
- **AI 饮食规划师** — 营养定制、一周菜单生成
- **AI 食物识别** — 拍照分析、热量计算

---

## 🗄 数据库

数据库名：`health_monitor`（utf8mb4）

| 表名 | 说明 | 关键字段 |
|------|------|------|
| `users` | 用户表 | id, phone, password, age, gender, avatar |
| `health_records` | 健康记录 | height, weight, bmi, blood_pressure, blood_sugar, heart_rate, medical_history |
| `ai_assessments` | AI 评估记录 | health_level, score, suggestion, risk_analysis |
| `health_reports` | 健康报告 | bmi_status, bp_status, sugar_status, hr_status, overall_level, summary |
| `reminder_settings` | 提醒设置 | water_reminder, exercise_reminder, checkup_reminder |
| `medications` | 药品数据库 | name, category, efficacy, precautions, dosage |
| `meal_plans` | 饮食计划 | plan_type, plan_data, params, carb_day |

---

## 🔌 API 接口

> 需认证的接口在 Header 中携带 `Authorization: Bearer <token>`

### 认证
| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | `/api/auth/register` | 用户注册 | ❌ |
| POST | `/api/auth/login` | 手机号+密码登录 | ❌ |
| GET | `/api/user/profile` | 获取个人信息 | ✅ |
| PUT | `/api/user/profile` | 修改个人信息 | ✅ |
| POST | `/api/user/avatar` | 上传头像 | ✅ |

### 健康数据
| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | `/api/health/records` | 添加健康数据 | ✅ |
| GET | `/api/health/records` | 查询记录（分页+日期筛选） | ✅ |
| DELETE | `/api/health/records/:id` | 删除记录 | ✅ |
| GET | `/api/health/latest` | 最新健康数据 | ✅ |
| GET | `/api/health/trends` | 趋势统计（30天） | ✅ |

### AI 评估
| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | `/api/ai/predict` | AI 健康评估 | ✅ |
| GET | `/api/ai/history` | 评估历史 | ✅ |

### 健康报告
| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | `/api/report/generate` | 生成报告 | ✅ |
| GET | `/api/report/latest` | 最新报告 | ✅ |
| GET | `/api/report/history` | 报告历史 | ✅ |

### AI 用药助手
| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | `/api/medication/search?keyword=` | 药品搜索 | ✅ |
| GET | `/api/medication/detail/:id` | 药品详情 | ✅ |
| GET | `/api/medication/hot` | 常用药品 | ✅ |

### AI 饮食规划师
| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | `/api/diet/plan` | 生成饮食计划 | ✅ |
| POST | `/api/diet/weekly-menu` | 一周菜单 | ✅ |
| GET | `/api/diet/meal-plan` | 当前计划 | ✅ |

### AI 食物识别
| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | `/api/food/scan` | 上传食物图片识别 | ✅ |

### 系统
| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | `/api/health-check` | 服务健康检查 | ❌ |

---

## 🚀 快速开始

### 环境要求

- Python 3.12+
- MySQL 8.0（root 密码 123456）
- 微信开发者工具

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 启动后端

```bash
cd backend
python app.py
# 服务运行在 http://localhost:5000
# 启动时自动建库建表
```

验证：
```bash
curl http://localhost:5000/api/health-check
# → {"code": 200, "message": "服务运行正常"}
```

### 3. 导入测试数据（可选）

```bash
mysql -u root -p123456 < database/init.sql
```

> 使用 `INSERT IGNORE`，可安全重复执行。

### 4. 训练 AI 模型（可选）

```bash
cd backend
python ai_model/train.py
```

### 5. 启动小程序前端

1. 下载 [微信开发者工具](https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html)
2. 导入项目 → 选择 `miniapp` 目录
3. 详情 → 本地设置 → 勾选「不校验合法域名」
4. 即可在模拟器中预览运行

---

## 🧪 测试账号

| 用户名 | 手机号 | 密码 |
|------|------|------|
| 张三 | 13800001001 | 123456 |
| 李四 | 13800001002 | 123456 |

---

## 📝 注意事项

- 生产环境请修改 `config.py` 中的 `SECRET_KEY` 和数据库密码
- 密码以明文存储，生产环境应使用 bcrypt 等加密方式
- 后端启动时自动检测并创建数据库，无需手动建库
- TabBar 图标为占位图，需替换为实际 81×81 PNG 图标
- AI 模型可通过 `ai_model/train.py` 重新训练

---

## 📄 License

MIT
