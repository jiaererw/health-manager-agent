-- ============================================
-- 健康管理小程序 - 测试数据导入脚本
-- WARNING: 仅首次部署或手动重置测试环境时使用！
-- 日常重启不需要运行此脚本，后端会自动创建数据库和表。
-- ============================================

CREATE DATABASE IF NOT EXISTS health_monitor
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE health_monitor;

-- ============================================
-- 表结构（IF NOT EXISTS，与 SQLAlchemy 模型一致）
-- ============================================
CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50) NOT NULL UNIQUE,
  phone VARCHAR(20) NOT NULL UNIQUE,
  password VARCHAR(255) NOT NULL,
  age INT,
  gender ENUM('男', '女', '保密') DEFAULT '保密',
  avatar VARCHAR(255) DEFAULT '',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS health_records (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  height DECIMAL(5,2) COMMENT '身高(cm)',
  weight DECIMAL(5,2) COMMENT '体重(kg)',
  bmi DECIMAL(5,2) COMMENT 'BMI指数',
  systolic_bp INT COMMENT '收缩压(mmHg)',
  diastolic_bp INT COMMENT '舒张压(mmHg)',
  blood_sugar DECIMAL(5,2) COMMENT '血糖(mmol/L)',
  heart_rate INT COMMENT '心率(bpm)',
  medical_history VARCHAR(500) COMMENT '病史',
  record_date DATE NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS ai_assessments (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  health_record_id INT,
  health_level ENUM('健康', '一般', '风险', '高危') NOT NULL,
  score DECIMAL(5,2) COMMENT '风险评分',
  suggestion TEXT COMMENT '健康建议',
  risk_analysis TEXT COMMENT '风险分析',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (health_record_id) REFERENCES health_records(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS health_reports (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  report_date DATE NOT NULL,
  bmi_score DECIMAL(5,2),
  bmi_status VARCHAR(20),
  blood_pressure_status VARCHAR(20),
  blood_sugar_status VARCHAR(20),
  heart_rate_status VARCHAR(20),
  overall_level VARCHAR(20),
  summary TEXT,
  suggestions TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS reminder_settings (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL UNIQUE,
  water_reminder TINYINT(1) DEFAULT 1,
  water_interval INT DEFAULT 60 COMMENT '喝水间隔(分钟)',
  exercise_reminder TINYINT(1) DEFAULT 1,
  exercise_time VARCHAR(10) DEFAULT '08:00',
  checkup_reminder TINYINT(1) DEFAULT 1,
  checkup_date VARCHAR(10) DEFAULT '01-15',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS medications (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  category VARCHAR(50) COMMENT '药品类别',
  efficacy TEXT COMMENT '功效',
  indications TEXT COMMENT '适用症',
  precautions TEXT COMMENT '注意事项',
  side_effects TEXT COMMENT '常见副作用',
  dosage TEXT COMMENT '用法用量',
  is_common TINYINT(1) DEFAULT 0 COMMENT '是否为常用药品',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS meal_plans (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  plan_type ENUM('today', 'weekly') NOT NULL DEFAULT 'today' COMMENT '计划类型',
  plan_data JSON NOT NULL COMMENT '饮食计划数据',
  params JSON COMMENT '用户参数',
  carb_day VARCHAR(20) COMMENT '碳循环日类型',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY unique_user_plan (user_id, plan_type),
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- 测试数据（INSERT IGNORE 可安全重复执行）
-- ============================================
INSERT IGNORE INTO users (id, username, phone, password, age, gender) VALUES
(1, '张三', '13800001001', '123456', 25, '男'),
(2, '李四', '13800001002', '123456', 30, '女'),
(3, '王五', '13800001003', '123456', 22, '男'),
(4, '赵六', '13800001004', '123456', 28, '女'),
(5, '孙七', '13800001005', '123456', 35, '男'),
(6, '周八', '13800001006', '123456', 27, '女'),
(7, '吴九', '13800001007', '123456', 32, '男'),
(8, '郑十', '13800001008', '123456', 24, '女'),
(9, '陈一', '13800001009', '123456', 29, '男'),
(10, '林二', '13800001010', '123456', 26, '女');

INSERT IGNORE INTO health_records (id, user_id, height, weight, bmi, systolic_bp, diastolic_bp, blood_sugar, heart_rate, medical_history, record_date) VALUES
(1, 1, 175.0, 70.0, 22.9, 120, 80, 5.2, 72, '无', '2026-05-01'),
(2, 1, 175.0, 71.0, 23.2, 122, 82, 5.4, 74, '无', '2026-05-08'),
(3, 1, 175.0, 69.5, 22.7, 118, 78, 5.1, 70, '无', '2026-05-15'),
(4, 2, 162.0, 55.0, 21.0, 115, 75, 5.0, 68, '无', '2026-05-02'),
(5, 2, 162.0, 54.0, 20.6, 116, 74, 5.1, 69, '无', '2026-05-10'),
(6, 3, 180.0, 85.0, 26.2, 130, 88, 5.8, 78, '轻度高血压', '2026-05-03'),
(7, 3, 180.0, 84.0, 25.9, 128, 86, 5.6, 76, '轻度高血压', '2026-05-12'),
(8, 4, 165.0, 52.0, 19.1, 110, 70, 4.8, 65, '无', '2026-05-04'),
(9, 5, 178.0, 90.0, 28.4, 140, 95, 6.5, 82, '高血压、高血糖', '2026-05-05'),
(10, 6, 168.0, 58.0, 20.6, 118, 76, 5.2, 70, '无', '2026-05-06'),
(11, 7, 172.0, 78.0, 26.4, 132, 85, 5.9, 75, '轻度高血压', '2026-05-07'),
(12, 8, 160.0, 50.0, 19.5, 108, 68, 4.9, 66, '无', '2026-05-09'),
(13, 9, 176.0, 82.0, 26.5, 135, 90, 6.0, 80, '高血糖', '2026-05-11'),
(14, 10, 163.0, 56.0, 21.1, 114, 73, 5.1, 67, '无', '2026-05-13');

INSERT IGNORE INTO ai_assessments (id, user_id, health_record_id, health_level, score, suggestion, risk_analysis) VALUES
(1, 1, 1, '健康', 22.5, '身体状况良好，请继续保持健康的生活方式', '各项指标均在正常范围内，无明显健康风险'),
(2, 2, 4, '健康', 18.0, '体重偏轻，建议适当增加营养摄入', 'BMI略低于正常范围，其他指标正常'),
(3, 3, 6, '一般', 45.0, 'BMI偏高，建议控制饮食并增加运动', 'BMI处于超重范围，血压略高，需注意'),
(4, 4, 8, '一般', 35.0, '体重偏低，建议加强营养', '体重偏低可能影响免疫力'),
(5, 5, 9, '高危', 82.0, '血压血糖偏高，请及时就医检查', '多项指标异常，存在高血压和糖尿病风险'),
(6, 6, 10, '健康', 20.0, '各项指标正常，保持良好习惯', '身体健康状况良好'),
(7, 7, 11, '风险', 55.0, '血压偏高，建议低盐饮食并定期监测', '血压处于临界值，需注意心血管健康'),
(8, 8, 12, '健康', 15.0, '指标正常，继续保持', '身体健康'),
(9, 9, 13, '风险', 60.0, '血糖和血压偏高，建议控制饮食', '存在代谢综合征风险'),
(10, 10, 14, '健康', 21.0, '身体状况良好', '各项指标正常');

INSERT IGNORE INTO reminder_settings (id, user_id, water_reminder, water_interval, exercise_reminder, exercise_time, checkup_reminder, checkup_date) VALUES
(1, 1, 1, 60, 1, '08:00', 1, '01-15'),
(2, 2, 1, 45, 1, '07:30', 0, '06-01'),
(3, 3, 1, 90, 0, '09:00', 1, '03-20'),
(4, 4, 1, 60, 1, '08:00', 1, '12-01'),
(5, 5, 1, 30, 1, '07:00', 1, '01-15'),
(6, 6, 1, 60, 1, '08:30', 0, '05-10'),
(7, 7, 1, 45, 1, '08:00', 1, '01-15'),
(8, 8, 1, 60, 0, '09:00', 1, '11-01'),
(9, 9, 1, 60, 1, '07:00', 1, '01-15'),
(10, 10, 1, 45, 1, '08:00', 1, '06-15');

INSERT IGNORE INTO health_reports (id, user_id, report_date, bmi_score, bmi_status, blood_pressure_status, blood_sugar_status, heart_rate_status, overall_level, summary, suggestions) VALUES
(1, 1, '2026-05-15', 22.9, '正常', '正常', '正常', '正常', '健康', '各项健康指标均处于正常范围，整体健康状况良好。', '建议保持当前的生活作息和饮食习惯，每周坚持3-5次运动。'),
(2, 2, '2026-05-10', 21.0, '正常', '正常', '正常', '正常', '健康', '身体健康状况良好，BMI在正常范围内。', '可适当增加蛋白质摄入，保持运动习惯。'),
(3, 3, '2026-05-12', 26.2, '偏重', '偏高', '偏高', '正常', '一般', 'BMI超重，血压血糖略高，需引起注意。', '建议减少高盐高糖食物摄入，每天运动30分钟以上。'),
(4, 5, '2026-05-05', 28.4, '肥胖', '高血压', '高血糖', '偏快', '高危', '多项指标异常，存在心血管疾病和糖尿病风险。', '强烈建议尽快就医，在医生指导下调整生活方式。');

INSERT IGNORE INTO medications (id, name, category, efficacy, indications, precautions, side_effects, dosage, is_common) VALUES
(1, '布洛芬', '解热镇痛抗炎药', '本品为非甾体抗炎药，具有镇痛、抗炎、解热作用。通过抑制环氧化酶，减少前列腺素的合成，从而减轻疼痛和炎症反应。', '1. 缓解轻至中度疼痛，如头痛、牙痛、神经痛、肌肉痛、关节痛、痛经。\n2. 用于普通感冒或流行性感冒引起的发热。\n3. 类风湿关节炎、骨关节炎等炎症性疾病的对症治疗。', '1. 对阿司匹林或其他非甾体抗炎药过敏者禁用。\n2. 孕妇及哺乳期妇女慎用。\n3. 有消化道溃疡史、肝肾功能不全者应在医师指导下使用。\n4. 不宜长期或大量使用，止痛不超过5天，解热不超过3天。\n5. 服用期间避免饮酒。', '1. 胃肠道反应：恶心、呕吐、胃痛、消化不良（最常见）。\n2. 少数出现头晕、头痛、嗜睡。\n3. 罕见：皮疹、肝功能异常、肾功能损害。\n4. 长期大量使用可能增加心血管事件风险。', '成人：一次0.2-0.4g，每4-6小时一次，24小时不超过2.4g。饭后服用可减少胃部不适。', 1),
(2, '阿莫西林', '抗生素（青霉素类）', '广谱半合成青霉素类抗生素，通过抑制细菌细胞壁的合成而发挥杀菌作用。对革兰阳性菌和部分革兰阴性菌有效。', '1. 呼吸道感染：咽炎、扁桃体炎、支气管炎、肺炎。\n2. 泌尿道感染。\n3. 皮肤和软组织感染。\n4. 幽门螺杆菌感染（联合用药）。', '1. 青霉素过敏者绝对禁用。\n2. 使用前必须做青霉素皮试，皮试阳性者禁用。\n3. 肾功能不全者需调整剂量。\n4. 传染性单核细胞增多症患者禁用（易发皮疹）。\n5. 妊娠期仅在确有必要时使用。', '1. 过敏反应：皮疹、荨麻疹、发热，严重者可致过敏性休克。\n2. 胃肠道反应：恶心、腹泻。\n3. 偶见肝功能异常、白细胞减少。\n4. 长期使用可致二重感染（如念珠菌感染）。', '成人：一次0.5g，每6-8小时一次。疗程一般为7-10天。需遵医嘱完成全程治疗，不可擅自停药。', 1),
(3, '头孢克肟', '抗生素（头孢菌素类）', '第三代口服头孢菌素，通过抑制细菌细胞壁合成发挥杀菌作用。对革兰阴性菌有较强的抗菌活性。', '1. 呼吸道感染：社区获得性肺炎、慢性支气管炎急性发作。\n2. 中耳炎、鼻窦炎。\n3. 泌尿道感染。\n4. 淋病。', '1. 对头孢菌素类过敏者禁用。\n2. 青霉素过敏者慎用（存在交叉过敏可能）。\n3. 严重肾功能不全需减量。\n4. 服药期间及停药后一周内避免饮酒（双硫仑样反应）。', '1. 胃肠道反应：腹泻、腹痛、恶心（较常见）。\n2. 过敏反应：皮疹、瘙痒。\n3. 偶见肝功能异常、血小板减少。\n4. 伪膜性肠炎（罕见但严重）。', '成人：一次100-200mg，一日2次。疗程一般7-14天。具体剂量依感染严重程度遵医嘱。', 1),
(4, '对乙酰氨基酚', '解热镇痛药', '通过抑制中枢神经系统的环氧化酶，选择性抑制下丘脑体温调节中枢的前列腺素合成，发挥解热镇痛作用。外周作用较弱，抗炎作用轻微。', '1. 普通感冒或流感引起的发热。\n2. 轻至中度疼痛：头痛、偏头痛、牙痛、肌肉痛、痛经、关节痛。\n3. 适用于不能使用布洛芬的患者（如有胃病史）。', '1. 严重肝肾功能不全者禁用。\n2. 成人24小时内不超过2g（常规）或遵医嘱。\n3. 服药期间禁止饮酒（增加肝毒性风险）。\n4. 不可与其他含对乙酰氨基酚的药物同时服用。\n5. 营养不良、长期饮酒者慎用。', '1. 常规剂量下不良反应较少，对胃肠道刺激性小。\n2. 过量可致严重肝损伤（不可逆），需立即就医。\n3. 少数出现皮疹、粒细胞减少。', '成人：一次0.3-0.5g，每4-6小时一次，24小时不超过2g。饭后服用。', 1),
(5, '奥美拉唑', '质子泵抑制剂（消化系统用药）', '特异性抑制胃壁细胞H+/K+-ATP酶（质子泵），强力抑制胃酸分泌。作用持续时间长，可达24小时以上。', '1. 胃溃疡、十二指肠溃疡。\n2. 胃食管反流病（GERD）。\n3. 卓-艾综合征。\n4. 根除幽门螺杆菌（联合抗生素方案）。\n5. 预防非甾体抗炎药引起的胃黏膜损伤。', '1. 对本品过敏者禁用。\n2. 长期使用（>1年）可能增加骨折风险，需补充钙和维生素D。\n3. 可能掩盖胃癌症状，用药前应排除恶性病变。\n4. 肝功能不全者需减量。\n5. 孕妇及哺乳期慎用。', '1. 常见：头痛、腹痛、便秘或腹泻、恶心。\n2. 偶见：头晕、皮疹、肝功能异常。\n3. 长期使用：低镁血症、维生素B12缺乏。', '成人：一次20mg，一日1-2次。晨起空腹或睡前服用。疗程：十二指肠溃疡4-6周，胃溃疡6-8周。', 1),
(6, '氯雷他定', '抗过敏药（抗组胺药）', '第二代H1受体拮抗剂，选择性阻断外周H1受体，抑制过敏反应。不易透过血脑屏障，嗜睡作用较第一代明显减少。', '1. 过敏性鼻炎：季节性及常年性。\n2. 慢性荨麻疹及其他过敏性皮肤病。\n3. 过敏性结膜炎。', '1. 对本品过敏者禁用。\n2. 严重肝功能不全者需减量。\n3. 妊娠期前3个月慎用。\n4. 服药期间若需进行皮试，应提前停药。\n5. 2岁以下儿童安全性尚未确定。', '1. 偶见：头痛、乏力、口干。\n2. 罕见：嗜睡（较第一代明显减少）、心动过速。\n3. 极少数出现过敏反应。', '成人和12岁以上儿童：一次10mg，一日1次。空腹或饭后服用均可。', 1),
(7, '蒙脱石散', '止泻药（消化道黏膜保护剂）', '具有层纹状结构及非均匀性电荷分布，对消化道内的病毒、细菌及其毒素有极强的固定、抑制作用。覆盖消化道黏膜，与黏液糖蛋白结合，增强黏膜屏障。', '1. 成人及儿童急、慢性腹泻。\n2. 食管、胃、十二指肠疾病引起的相关疼痛症状的辅助治疗。', '1. 对本品过敏者禁用。\n2. 治疗急性腹泻时，应注意纠正脱水。\n3. 如需服用其他药物，应与本品间隔2小时以上。\n4. 便秘患者慎用。', '偶见便秘，减量后可继续服用。安全性较高，不良反应少见。', '成人：一次1袋（3g），一日3次。将本品倒入半杯温水（约50ml）中，搅匀后服用。急性腹泻首剂可加倍。', 1),
(8, '氨氯地平', '降压药（钙通道阻滞剂）', '二氢吡啶类钙通道阻滞剂，选择性抑制钙离子跨膜进入血管平滑肌和心肌细胞，扩张外周血管，降低外周阻力，从而降低血压。', '1. 原发性高血压（可单独或与其他降压药联用）。\n2. 慢性稳定性心绞痛及变异型心绞痛。', '1. 对二氢吡啶类药物过敏者禁用。\n2. 严重低血压患者慎用。\n3. 肝功能不全者需从小剂量开始。\n4. 主动脉瓣狭窄者慎用。\n5. 孕妇及哺乳期妇女慎用。', '1. 较常见：踝部水肿、头晕、面部潮红、头痛。\n2. 偶见：心悸、乏力、恶心。\n3. 罕见：牙龈增生（长期服用）。', '成人：起始剂量5mg，一日1次。根据血压控制情况可增至10mg，一日1次。固定时间服药。', 1),
(9, '盐酸二甲双胍', '降糖药（双胍类）', '改善胰岛素敏感性，减少肝糖原异生，增加外周组织对葡萄糖的摄取和利用。不刺激胰岛素分泌，单独使用不引起低血糖。', '1. 2型糖尿病的一线治疗药物，尤其适用于超重/肥胖患者。\n2. 可与磺脲类或胰岛素联合使用。\n3. 多囊卵巢综合征（PCOS）的辅助治疗。', '1. 严重肾功能不全（eGFR<30）禁用。\n2. 肝功能不全、心力衰竭、严重感染者禁用。\n3. 造影检查前48小时需暂停用药。\n4. 酗酒者禁用（增加乳酸酸中毒风险）。\n5. 老年患者需根据肾功能调整剂量。', '1. 常见：胃肠道反应（恶心、腹泻、食欲减退、金属味），通常从低剂量开始可减轻。\n2. 罕见但严重：乳酸酸中毒（死亡率高，但极为罕见）。\n3. 长期使用可能影响维生素B12吸收。', '成人：起始剂量0.5g，一日2次，随餐服用。根据血糖逐渐调整，最大剂量每日2.55g。', 1),
(10, '阿司匹林', '解热镇痛抗血小板药', '低剂量（75-100mg）通过不可逆抑制血小板环氧化酶，减少血栓素A2生成，抑制血小板聚集。高剂量（300mg以上）具有解热镇痛抗炎作用。', '1. 抗血小板：预防心肌梗死、缺血性脑卒中、不稳定型心绞痛。\n2. 解热镇痛（较高剂量）：发热、轻中度疼痛。\n3. 风湿性疾病的对症治疗。', '1. 活动性消化道溃疡、出血性疾病患者禁用。\n2. 严重肝肾功能不全者禁用。\n3. 孕妇（尤其是后3个月）禁用。\n4. 手术前应停药5-7天。\n5. 不可与布洛芬同时服用（可能拮抗抗血小板作用）。\n6. 水痘或流感患儿慎用（Reye综合征风险）。', '1. 胃肠道反应：恶心、胃痛、消化道出血风险增加。\n2. 出血风险：牙龈出血、皮下瘀斑。\n3. 过敏反应：哮喘、荨麻疹。\n4. 长期大量使用可致耳鸣、听力下降（水杨酸反应）。', '抗血小板：一日75-100mg，肠溶片空腹服用。解热镇痛：一次0.3-0.6g，必要时每4-6小时一次。', 1),
(11, '黄连素（盐酸小檗碱）', '中成药/抗菌药', '从黄连、黄柏等植物中提取的异喹啉类生物碱。对痢疾杆菌、大肠杆菌等肠道致病菌有抑制作用。具有抗炎、抗分泌作用。', '1. 细菌性肠炎、细菌性痢疾引起的腹痛、腹泻。\n2. 旅游性腹泻。\n3. 轻度食物中毒引起的消化道症状。', '1. 溶血性贫血（G6PD缺乏症）患者禁用。\n2. 孕妇前3个月慎用。\n3. 服用3天症状未缓解，应就医。\n4. 不宜长时间服用（可能引起肠道菌群失衡）。', '1. 偶见恶心、呕吐。\n2. 皮疹。\n3. 长期或大量服用可能导致肠道菌群失调。', '成人：一次0.1-0.3g，一日3次。饭后服用效果更佳。', 1),
(12, '复方氨酚烷胺', '复方感冒药', '含对乙酰氨基酚（解热镇痛）、金刚烷胺（抗病毒）、咖啡因（提神）、氯苯那敏（抗过敏）。用于缓解感冒多种症状。', '普通感冒及流行性感冒引起的发热、头痛、鼻塞、流涕、打喷嚏、咽喉痛等症状。', '1. 严重肝肾功能不全者禁用。\n2. 服药期间不得驾驶机动车、操作精密仪器（含抗过敏成分）。\n3. 孕妇及哺乳期妇女禁用。\n4. 不可与其他含对乙酰氨基酚的药物同时服用。\n5. 服药期间禁止饮酒。', '1. 嗜睡、口干、乏力。\n2. 偶见胃肠道不适。\n3. 罕见：皮疹、肝损伤（过量）。', '成人：一次1粒，一日2次。早晚各一次，疗程不超过3-5天。', 1),
(13, '硝苯地平', '降压药（钙通道阻滞剂）', '二氢吡啶类钙通道阻滞剂，扩张冠状动脉和外周血管，降低血压，减轻心脏后负荷。', '1. 高血压。\n2. 冠心病：慢性稳定性心绞痛。\n3. 变异型心绞痛。', '1. 心源性休克患者禁用。\n2. 严重主动脉瓣狭窄患者禁用。\n3. 不稳定型心绞痛患者禁用（短效制剂）。\n4. 肝功能不全者需减量。\n5. 不可与葡萄柚汁同服（增加血药浓度）。', '1. 较常见：头痛、面部潮红、踝部水肿、心悸。\n2. 偶见：眩晕、恶心、便秘。\n3. 长期使用可能出现牙龈增生。', '控释片：一次30mg，一日1次，整片吞服，不可嚼碎。短效片：一次10mg，一日3次。', 1);
