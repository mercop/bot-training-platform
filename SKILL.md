---
name: bot-training-platform
description: Bot职业技能培训平台，按机器人用途分类打包技能，支持一键安装培训30类典型Bot的技能包。使用场景：(1) 搭建Bot技能培训平台，(2) 一键给Bot安装特定职业技能包，(3) 自定义组合技能包打造专属Bot，(4) 管理Bot技能版本和更新
---
# Bot职业技能培训平台
## 快速开始
### 1. 平台初始化
```bash
# 安装依赖
pip install -r requirements.txt
# 启动平台服务
python scripts/server.py
```
### 2. 核心功能使用
#### 查看可用Bot分类和技能包
```python
from training_platform import BotTrainingPlatform
platform = BotTrainingPlatform()
# 列出所有30类Bot分类
categories = platform.list_categories()
# 查看指定分类的技能包详情
skills = platform.get_category_skills("电商运营类/选品分析Bot")
```
#### 一键培训Bot安装技能包
```python
# 给指定Bot安装选品分析Bot技能包
platform.train_bot(bot_id="your_bot_id", category="电商运营类/选品分析Bot")
# 自定义组合技能包
platform.train_bot(bot_id="your_bot_id", skills=["1688选品监控", "利润计算器", "小红书运营"])
```
#### 查看Bot技能掌握情况
```python
# 获取Bot技能评估报告
report = platform.get_bot_skill_report(bot_id="your_bot_id")
```
### 3. 目录结构
```
bot-training-platform/
├── SKILL.md
├── BOT_CATEGORIES.md # 30类Bot分类和技能聚合详情
├── requirements.txt # 依赖包
├── scripts/
│   ├── server.py # 平台服务端
│   ├── train_bot.py # 技能安装脚本
│   ├── update_skills.py # 技能包更新脚本
│   └── evaluate_skills.py # 技能评估脚本
├── references/
│   ├── skill_docs/ # 每个技能包的使用文档
│   └── api_docs.md # 平台API文档
└── assets/
    ├── templates/ # 技能包模板
    └── ui/ # 前端页面资源
```
### 4. 技能包更新
```bash
# 同步最新技能包版本
python scripts/update_skills.py
```
