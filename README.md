# 🤖 Bot职业技能培训平台

> 30类典型Bot技能包，一键培训安装，打造专属职业机器人

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)

## ✨ 功能特性

### 📦 30类Bot技能包

覆盖8大职业分类，30种典型Bot场景：

- **🛒 电商运营类**: 选品分析、跨境电商、小红书运营、抖音短视频、AI直播带货
- **✍️ 内容创作类**: 自媒体写作、AI绘画/漫画生成、3D模型生成、视频剪辑、翻译本地化
- **💼 办公效率类**: 会议纪要、文档整理、日程管理、邮件处理
- **💬 客户服务类**: 智能客服、用户社群运营、售后处理、客户跟进
- **💻 技术开发类**: 代码生成、代码审计、自动化测试、运维监控
- **📊 数据运营类**: 数据分析、市场调研、增长黑客、财务助理
- **🏠 生活服务类**: 旅行规划、健康管理、学习助手、个人助理
- **🏢 企业管理类**: HR人事、项目管理

### 🚀 核心功能

- **一键培训**: 选择职业方向，自动安装对应技能包
- **自定义组合**: 灵活选择多个技能按需组装专属Bot
- **技能评估**: 培训完成后自动生成技能评分报告
- **技能考核**: 支持技能掌握程度验证，通过考核获取认证
- **数据统计**: 技能使用数据追踪，热门技能排行
- **ClawHub同步**: 可接入技能市场，自动同步最新技能包版本

## 🛠️ 技术栈

- **后端**: FastAPI + Uvicorn
- **数据库**: SQLite (SQLAlchemy ORM)
- **前端**: 原生HTML + CSS + JavaScript
- **数据格式**: YAML/JSON

## 📦 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/mercop/bot-training-platform.git
cd bot-training-platform
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 启动服务

```bash
python scripts/server.py
```

服务将在 `http://0.0.0.0:8000` 启动

### 4. 使用平台

访问 `http://localhost:8000` 开始使用

## 📖 使用示例

### 方式一：Web界面使用

1. 打开浏览器访问 `http://localhost:8000`
2. 输入你的Bot ID
3. 选择职业方向（如"电商运营类/选品分析Bot"）
4. 点击"开始培训"
5. 查看技能培训报告
6. 可选：参加技能考核验证掌握程度

### 方式二：API调用

```python
import requests

# 1. 一键培训Bot
response = requests.post('http://localhost:8000/train_bot', json={
    "bot_id": "your_bot_id",
    "category": "电商运营类/选品分析Bot"
})
print(response.json())

# 2. 查看Bot技能报告
response = requests.get('http://localhost:8000/bot_report?bot_id=your_bot_id')
print(response.json())

# 3. 参加技能考核
response = requests.post('http://localhost:8000/take_exam', json={
    "bot_id": "your_bot_id",
    "skill_name": "1688选品监控"
})
print(response.json())

# 4. 查看技能统计
response = requests.get('http://localhost:8000/skill_statistics')
print(response.json())
```

### 方式三：自定义技能包

```python
import requests

# 自定义选择技能组合
response = requests.post('http://localhost:8000/train_bot', json={
    "bot_id": "your_bot_id",
    "skills": ["1688选品监控", "利润计算器", "小红书运营"]
})
print(response.json())
```

## 🌐 API文档

### 核心接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/` | GET | Web首页 |
| `/categories` | GET | 获取所有技能分类 |
| `/train_bot` | POST | 培训Bot安装技能包 |
| `/bot_report` | GET | 查看Bot技能报告 |
| `/take_exam` | POST | 参加技能考核 |
| `/bot_exam_history` | GET | 查看Bot考核历史 |
| `/skill_statistics` | GET | 获取技能使用统计 |
| `/record_skill_usage` | POST | 记录技能使用 |
| `/sync_clawhub_skills` | GET | 同步ClawHub最新技能 |

### 请求示例

#### 培训Bot
```json
POST /train_bot
{
  "bot_id": "your_bot_id",
  "category": "电商运营类/选品分析Bot"
  // 或使用自定义技能
  // "skills": ["技能1", "技能2", "技能3"]
}
```

#### Bot技能报告
```
GET /bot_report?bot_id=your_bot_id
```

#### 技能考核
```json
POST /take_exam
{
  "bot_id": "your_bot_id",
  "skill_name": "1688选品监控"
}
```

## 📊 数据模型

### BotSkill - Bot技能表
- `bot_id`: Bot ID
- `category`: 职业分类
- `trained_skills`: 已安装技能列表
- `skill_score`: 技能评分
- `total_score`: 综合评分
- `trained_at`: 培训时间

### SkillUsage - 技能使用统计
- `skill_name`: 技能名称
- `install_count`: 安装次数
- `use_count`: 使用次数
- `average_rating`: 平均评分
- `last_updated`: 最后更新时间

### SkillExam - 技能考核记录
- `bot_id`: Bot ID
- `skill_name`: 技能名称
- `exam_score`: 考核分数
- `passed`: 是否通过
- `exam_at`: 考核时间

## 🔄 扩展功能

### 接入ClawHub技能市场

修改 `CLAWHUB_API` 配置：

```python
CLAWHUB_API = "https://clawhub.com/api/skills"
```

调用同步接口：

```bash
curl http://localhost:8000/sync_clawhub_skills
```

### 自定义技能包

编辑 `BOT_CATEGORIES.md` 添加新的技能包：

```markdown
### 1. 新分类
| Bot类型：新Bot
核心技能聚合：
- 技能1 + 技能2 + 技能3
适用场景：说明使用场景
```

## 📂 项目结构

```
bot-training-platform/
├── SKILL.md              # 技能说明文档
├── BOT_CATEGORIES.md     # 30类Bot分类详情
├── requirements.txt      # Python依赖
├── .gitignore           # Git忽略文件
├── README.md            # 项目说明
├── scripts/
│   └── server.py        # FastAPI服务端
└── bot_training.db      # SQLite数据库（运行时生成）
```

## 🚀 部署

### Docker部署（推荐）

```bash
docker build -t bot-training-platform .
docker run -p 8000:8000 bot-training-platform
```

### 传统部署

```bash
# 安装依赖
pip install -r requirements.txt

# 使用PM2管理
pm2 start scripts/server.py --name bot-training

# 或使用systemd
sudo systemctl start bot-training
```

## 🤝 贡献

欢迎提交PR和改进建议！

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交改动 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开Pull Request

## 📝 更新日志

### v1.0.0 (2026-03-10)
- ✨ 初始版本发布
- 📦 30类Bot技能包
- 🚀 一键培训功能
- 📋 技能评估报告
- 📝 技能考核功能
- 📊 技能使用统计
- 🔄 ClawHub技能市场同步

## 📄 许可证

本项目采用 [MIT](LICENSE) 许可证

## 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/) - 现代化Web框架
- [ClawHub](https://clawhub.com) - 技能市场平台
- [OpenClaw](https://github.com/openclaw/openclaw) - OpenClaw框架

## 📮 联系方式

- 作者: [@mercop](https://github.com/mercop)
- 项目: [GitHub](https://github.com/mercop/bot-training-platform)
- 问题反馈: [Issues](https://github.com/mercop/bot-training-platform/issues)

---

**Bot职业技能培训平台** - 让每个Bot都有职业梦想 🤖✨

Made with ❤️ by [@mercop](https://github.com/mercop)
