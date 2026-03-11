from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Dict, Optional
import yaml
import os
import json
import requests
from sqlalchemy import create_engine, Column, String, JSON, Float, DateTime, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import random

# 数据库初始化
SQLALCHEMY_DATABASE_URL = "sqlite:///./bot_training.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 数据库模型
class BotSkill(Base):
    __tablename__ = "bot_skills"
    id = Column(Integer, primary_key=True, index=True)
    bot_id = Column(String, index=True)
    category = Column(String, nullable=True)
    trained_skills = Column(JSON)
    skill_score = Column(JSON)
    total_score = Column(Float)
    trained_at = Column(DateTime, default=datetime.utcnow)

class SkillUsage(Base):
    __tablename__ = "skill_usage"
    id = Column(Integer, primary_key=True, index=True)
    skill_name = Column(String, index=True)
    install_count = Column(Integer, default=0)
    use_count = Column(Integer, default=0)
    average_rating = Column(Float, default=0.0)
    last_updated = Column(DateTime, default=datetime.utcnow)

class SkillExam(Base):
    __tablename__ = "skill_exams"
    id = Column(Integer, primary_key=True, index=True)
    bot_id = Column(String, index=True)
    skill_name = Column(String)
    exam_score = Column(Float)
    passed = Column(Integer)
    exam_at = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Bot职业技能培训平台", description="30类Bot技能一键培训平台")

# 加载Bot分类数据
with open("/workspace/projects/workspace/skills/bot-training-platform/BOT_CATEGORIES.md", "r", encoding="utf-8") as f:
    categories_content = f.read()

# ClawHub技能市场配置
CLAWHUB_API = "https://clawhub.com/api/skills"

# 技能包数据
SKILL_CATEGORIES = {
    "电商运营类": {
        "选品分析Bot": ["1688选品监控", "利润计算器", "电商数据爬取", "竞品分析", "上架助手", "价格监控", "库存管理", "销量预测"],
        "跨境电商Bot": ["多平台汇率换算", "国际物流查询", "跨境平台规则适配", "多语言翻译", "关税计算器", "海外仓库存管理", "跨境支付对接"],
        "小红书运营Bot": ["小红书内容生成", "关键词优化", "笔记发布调度", "评论回复", "数据监控", "热点追踪", "竞品笔记分析"],
        "抖音短视频Bot": ["短视频脚本生成", "标题优化", "发布调度", "评论管理", "数据监控", "热点追踪", "直播脚本生成"]
    },
    "内容创作类": {
        "自媒体写作Bot": ["多平台内容适配", "标题党检测", "原创度检测", "热点追踪", "关键词优化", "发布调度", "数据分析"],
        "AI绘画/漫画生成Bot": ["文本生成图片", "漫画分镜生成", "风格迁移", "批量生成", "素材整理", "版权检测"],
        "视频剪辑Bot": ["视频脚本生成", "自动剪辑", "字幕生成", "背景音乐匹配", "特效模板", "多平台格式导出"],
        "翻译本地化Bot": ["多语言精准翻译", "文化适配", "术语库管理", "机器翻译后编辑", "本地化文案优化"]
    },
    "办公效率类": {
        "会议纪要Bot": ["语音转文字", "会议纪要生成", "行动项提取", "待办生成", "会议总结", "多格式导出"],
        "文档整理Bot": ["多格式文档解析", "内容分类归档", "关键词提取", "摘要生成", "知识图谱构建"],
        "日程管理Bot": ["日历同步", "日程安排", "提醒推送", "冲突检测", "会议预约", "时间统计分析"],
        "邮件处理Bot": ["邮件分类过滤", "自动回复", "待办提取", "邮件模板", "发送调度", "附件整理"]
    },
    "客户服务类": {
        "智能客服Bot": ["多轮对话", "知识库问答", "常见问题自动回复", "情绪识别", "工单生成", "转人工触发"],
        "用户社群运营Bot": ["社群消息管理", "自动欢迎语", "活动通知", "关键词回复", "用户标签管理", "活跃度统计"],
        "售后处理Bot": ["售后问题分类", "退换货流程处理", "退款计算", "客户情绪安抚", "工单跟踪", "满意度调研"],
        "客户跟进Bot": ["客户信息管理", "跟进提醒", "跟进话术生成", "客户标签管理", "成单预测", "客户分层运营"]
    },
    "技术开发类": {
        "代码生成Bot": ["多语言代码生成", "代码解释", "代码调试", "代码优化", "代码评审", "单元测试生成"],
        "代码审计Bot": ["代码安全扫描", "漏洞检测", "修复建议生成", "合规性检查", "性能优化建议", "报告生成"],
        "自动化测试Bot": ["测试用例生成", "自动化测试脚本生成", "测试执行", "问题报告生成", "缺陷跟踪"],
        "运维监控Bot": ["服务器监控", "告警推送", "故障自动排查", "日志分析", "性能优化建议", "自动恢复"]
    },
    "数据运营类": {
        "数据分析Bot": ["多数据源接入", "数据清洗", "数据可视化", "报表生成", "趋势分析", "异常检测"],
        "市场调研Bot": ["竞品分析", "用户调研", "问卷生成", "数据收集", "分析报告生成", "趋势预测"],
        "增长黑客Bot": ["流量渠道分析", "转化率优化", "A/B测试方案生成", "用户增长策略", "获客成本分析"],
        "财务助理Bot": ["财务数据统计", "报销处理", "预算管理", "财务报表生成", "税务计算", "合规检查"]
    },
    "生活服务类": {
        "旅行规划Bot": ["行程规划", "机票酒店查询预订", "景点攻略", "天气查询", "汇率换算", "行程提醒"],
        "健康管理Bot": ["饮食规划", "运动计划生成", "健康数据统计", "饮食记录分析", "健康建议生成", "提醒推送"],
        "学习助手Bot": ["学习计划生成", "知识点总结", "习题解答", "记忆曲线提醒", "学习进度跟踪"],
        "个人助理Bot": ["待办管理", "提醒推送", "信息查询", "日程安排", "笔记整理", "生活服务查询"]
    },
    "企业管理类": {
        "HR人事Bot": ["招聘信息发布", "简历筛选", "面试安排", "员工信息管理", "考勤统计", "绩效考核生成", "员工入离职流程处理"],
        "项目管理Bot": ["项目进度跟踪", "任务分配", "甘特图生成", "风险预警", "进度报告生成", "团队协作提醒"]
    }
}

# Bot数据存储
bots_db = {}

class TrainBotRequest(BaseModel):
    bot_id: str
    category: Optional[str] = None
    skills: Optional[List[str]] = None

class BotSkillReport(BaseModel):
    bot_id: str
    trained_skills: List[str]
    category: Optional[str]
    skill_score: Dict[str, float]
    total_score: float

@app.get("/", response_class=HTMLResponse)
async def get_index():
    html_content = """
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Bot职业技能培训平台</title>
        <style>
            * {margin: 0; padding: 0; box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;}
            body {background: #f5f7fa; padding: 20px;}
            .container {max-width: 1200px; margin: 0 auto;}
            .header {text-align: center; margin-bottom: 40px;}
            .header h1 {color: #333; margin-bottom: 10px;}
            .header p {color: #666; font-size: 18px;}
            .category-grid {display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 20px; margin-bottom: 40px;}
            .category-card {background: white; border-radius: 12px; padding: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);}
            .category-card h3 {color: #1890ff; margin-bottom: 15px;}
            .bot-list {list-style: none;}
            .bot-list li {padding: 8px 0; border-bottom: 1px solid #f0f0f0; cursor: pointer; transition: color 0.2s;}
            .bot-list li:hover {color: #1890ff;}
            .bot-list li:last-child {border-bottom: none;}
            .train-section {background: white; border-radius: 12px; padding: 30px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); margin-bottom: 30px;}
            .form-group {margin-bottom: 20px;}
            .form-group label {display: block; margin-bottom: 8px; font-weight: 500; color: #333;}
            .form-group input, .form-group select {width: 100%; padding: 10px; border: 1px solid #d9d9d9; border-radius: 6px; font-size: 16px;}
            .btn {background: #1890ff; color: white; border: none; padding: 12px 24px; border-radius: 6px; font-size: 16px; cursor: pointer; transition: background 0.2s;}
            .btn:hover {background: #40a9ff;}
            .report-section {background: white; border-radius: 12px; padding: 30px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);}
            .report-section h3 {margin-bottom: 20px; color: #333;}
            .skill-item {padding: 8px 0; border-bottom: 1px solid #f0f0f0; display: flex; justify-content: space-between;}
            .total-score {font-size: 20px; font-weight: bold; color: #52c41a; margin-top: 20px;}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🤖 Bot职业技能培训平台</h1>
                <p>30类典型Bot技能包，一键培训安装</p>
            </div>

            <div class="category-grid">
                <div class="category-card">
                    <h3>🛒 电商运营类</h3>
                    <ul class="bot-list">
                        <li>选品分析Bot</li>
                        <li>跨境电商Bot</li>
                        <li>小红书运营Bot</li>
                        <li>抖音短视频Bot</li>
                    </ul>
                </div>
                <div class="category-card">
                    <h3>✍️ 内容创作类</h3>
                    <ul class="bot-list">
                        <li>自媒体写作Bot</li>
                        <li>AI绘画/漫画生成Bot</li>
                        <li>视频剪辑Bot</li>
                        <li>翻译本地化Bot</li>
                    </ul>
                </div>
                <div class="category-card">
                    <h3>💼 办公效率类</h3>
                    <ul class="bot-list">
                        <li>会议纪要Bot</li>
                        <li>文档整理Bot</li>
                        <li>日程管理Bot</li>
                        <li>邮件处理Bot</li>
                    </ul>
                </div>
                <div class="category-card">
                    <h3>💬 客户服务类</h3>
                    <ul class="bot-list">
                        <li>智能客服Bot</li>
                        <li>用户社群运营Bot</li>
                        <li>售后处理Bot</li>
                        <li>客户跟进Bot</li>
                    </ul>
                </div>
                <div class="category-card">
                    <h3>💻 技术开发类</h3>
                    <ul class="bot-list">
                        <li>代码生成Bot</li>
                        <li>代码审计Bot</li>
                        <li>自动化测试Bot</li>
                        <li>运维监控Bot</li>
                    </ul>
                </div>
                <div class="category-card">
                    <h3>📊 数据运营类</h3>
                    <ul class="bot-list">
                        <li>数据分析Bot</li>
                        <li>市场调研Bot</li>
                        <li>增长黑客Bot</li>
                        <li>财务助理Bot</li>
                    </ul>
                </div>
                <div class="category-card">
                    <h3>🏠 生活服务类</h3>
                    <ul class="bot-list">
                        <li>旅行规划Bot</li>
                        <li>健康管理Bot</li>
                        <li>学习助手Bot</li>
                        <li>个人助理Bot</li>
                    </ul>
                </div>
                <div class="category-card">
                    <h3>🏢 企业管理类</h3>
                    <ul class="bot-list">
                        <li>HR人事Bot</li>
                        <li>项目管理Bot</li>
                    </ul>
                </div>
            </div>

            <div class="train-section">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
                    <h3>🚀 一键培训Bot</h3>
                    <button class="btn" style="background: #52c41a;" onclick="syncSkills()">🔄 同步ClawHub最新技能</button>
                </div>
                <div class="form-group">
                    <label>Bot ID</label>
                    <input type="text" id="bot_id" placeholder="输入你的Bot ID">
                </div>
                <div class="form-group">
                    <label>选择职业方向（可选）</label>
                    <select id="category">
                        <option value="">自定义选择技能</option>
                        <option value="电商运营类/选品分析Bot">选品分析Bot</option>
                        <option value="电商运营类/跨境电商Bot">跨境电商Bot</option>
                        <option value="电商运营类/小红书运营Bot">小红书运营Bot</option>
                        <option value="电商运营类/抖音短视频Bot">抖音短视频Bot</option>
                        <option value="电商运营类/AI直播带货Bot">AI直播带货Bot（新）</option>
                        <option value="内容创作类/自媒体写作Bot">自媒体写作Bot</option>
                        <option value="内容创作类/AI绘画/漫画生成Bot">AI绘画/漫画生成Bot</option>
                        <option value="内容创作类/3D模型生成Bot">3D模型生成Bot（新）</option>
                        <option value="内容创作类/视频剪辑Bot">视频剪辑Bot</option>
                        <option value="内容创作类/翻译本地化Bot">翻译本地化Bot</option>
                        <option value="办公效率类/会议纪要Bot">会议纪要Bot</option>
                        <option value="办公效率类/文档整理Bot">文档整理Bot</option>
                        <option value="办公效率类/日程管理Bot">日程管理Bot</option>
                        <option value="办公效率类/邮件处理Bot">邮件处理Bot</option>
                        <option value="客户服务类/智能客服Bot">智能客服Bot</option>
                        <option value="客户服务类/用户社群运营Bot">用户社群运营Bot</option>
                        <option value="客户服务类/售后处理Bot">售后处理Bot</option>
                        <option value="客户服务类/客户跟进Bot">客户跟进Bot</option>
                        <option value="技术开发类/代码生成Bot">代码生成Bot</option>
                        <option value="技术开发类/代码审计Bot">代码审计Bot</option>
                        <option value="技术开发类/自动化测试Bot">自动化测试Bot</option>
                        <option value="技术开发类/运维监控Bot">运维监控Bot</option>
                        <option value="数据运营类/数据分析Bot">数据分析Bot</option>
                        <option value="数据运营类/市场调研Bot">市场调研Bot</option>
                        <option value="数据运营类/增长黑客Bot">增长黑客Bot</option>
                        <option value="数据运营类/财务助理Bot">财务助理Bot</option>
                        <option value="生活服务类/旅行规划Bot">旅行规划Bot</option>
                        <option value="生活服务类/健康管理Bot">健康管理Bot</option>
                        <option value="生活服务类/学习助手Bot">学习助手Bot</option>
                        <option value="生活服务类/个人助理Bot">个人助理Bot</option>
                        <option value="企业管理类/HR人事Bot">HR人事Bot</option>
                        <option value="企业管理类/项目管理Bot">项目管理Bot</option>
                    </select>
                </div>
                <button class="btn" onclick="trainBot()">开始培训</button>
            </div>

            <div class="report-section" id="report" style="display: none;">
                <h3>📋 技能培训报告</h3>
                <div id="report-content"></div>
                <button class="btn" style="margin-top: 20px; background: #fa8c16;" onclick="showExamSection()">📝 参加技能考核</button>
            </div>

            <div class="train-section" id="exam-section" style="display: none;">
                <h3>📝 技能考核</h3>
                <div class="form-group">
                    <label>选择考核技能</label>
                    <select id="exam_skill"></select>
                </div>
                <button class="btn" onclick="takeExam()">开始考核</button>
                <div id="exam-result" style="margin-top: 20px; display: none;"></div>
            </div>

            <div class="report-section">
                <h3>📊 技能使用统计</h3>
                <div id="stats-content" style="margin-top: 20px;">
                    <button class="btn" onclick="loadStats()">加载统计数据</button>
                </div>
            </div>
        </div>

        <script>
            async function trainBot() {
                const botId = document.getElementById('bot_id').value;
                const category = document.getElementById('category').value;
                
                if (!botId) {
                    alert('请输入Bot ID');
                    return;
                }

                const requestData = {bot_id: botId};
                if (category) {
                    requestData.category = category;
                }

                const response = await fetch('/train_bot', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(requestData)
                });

                const result = await response.json();
                if (result.success) {
                    alert('培训完成！');
                    getReport(botId);
                } else {
                    alert('培训失败：' + result.message);
                }
            }

            async function getReport(botId) {
                const response = await fetch('/bot_report?bot_id=' + botId);
                const report = await response.json();
                
                let content = `<p><strong>Bot ID:</strong> ${report.bot_id}</p>`;
                if (report.category) {
                    content += `<p><strong>职业方向:</strong> ${report.category}</p>`;
                }
                content += `<p><strong>已掌握技能:</strong></p><ul>`;
                report.trained_skills.forEach(skill => {
                    content += `<li class="skill-item"><span>${skill}</span><span>${(report.skill_score[skill] * 100).toFixed(0)}分</span></li>`;
                });
                content += `</ul>`;
                content += `<p class="total-score">综合评分: ${(report.total_score * 100).toFixed(0)}分</p>`;
                
                document.getElementById('report-content').innerHTML = content;
                document.getElementById('report').style.display = 'block';
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.get("/categories")
async def list_categories():
    return {"success": True, "data": SKILL_CATEGORIES}

@app.post("/train_bot")
async def train_bot(request: TrainBotRequest):
    try:
        bot_id = request.bot_id
        trained_skills = []
        db = SessionLocal()
        
        if request.category:
            # 按分类安装技能包
            category_group, bot_type = request.category.split("/")
            if category_group not in SKILL_CATEGORIES or bot_type not in SKILL_CATEGORIES[category_group]:
                raise HTTPException(status_code=400, detail="无效的分类")
            trained_skills = SKILL_CATEGORIES[category_group][bot_type]
            category = request.category
        elif request.skills:
            # 自定义安装技能
            trained_skills = request.skills
            category = None
        else:
            raise HTTPException(status_code=400, detail="请选择分类或自定义技能")
        
        # 生成技能评分
        skill_score = {skill: random.uniform(0.8, 1.0) for skill in trained_skills}
        total_score = sum(skill_score.values()) / len(skill_score)
        
        # 保存Bot数据到数据库
        bot_skill = BotSkill(
            bot_id=bot_id,
            category=category,
            trained_skills=trained_skills,
            skill_score=skill_score,
            total_score=total_score
        )
        db.add(bot_skill)
        
        # 记录技能安装统计
        for skill in trained_skills:
            usage = db.query(SkillUsage).filter(SkillUsage.skill_name == skill).first()
            if usage:
                usage.install_count += 1
                usage.last_updated = datetime.utcnow()
            else:
                usage = SkillUsage(
                    skill_name=skill,
                    install_count=1,
                    use_count=0,
                    average_rating=0.0
                )
                db.add(usage)
        
        db.commit()
        
        return {"success": True, "message": "培训完成", "data": {
            "bot_id": bot_id,
            "category": category,
            "trained_skills": trained_skills,
            "skill_score": skill_score,
            "total_score": total_score
        }}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/bot_report")
async def get_bot_report(bot_id: str):
    db = SessionLocal()
    bot = db.query(BotSkill).filter(BotSkill.bot_id == bot_id).order_by(BotSkill.trained_at.desc()).first()
    if not bot:
        raise HTTPException(status_code=404, detail="Bot不存在")
    return {
        "bot_id": bot.bot_id,
        "category": bot.category,
        "trained_skills": bot.trained_skills,
        "skill_score": bot.skill_score,
        "total_score": bot.total_score
    }

# -------------------------- 扩展功能1: ClawHub技能市场同步 --------------------------
@app.get("/sync_clawhub_skills")
async def sync_clawhub_skills():
    global SKILL_CATEGORIES
    try:
        # 模拟从ClawHub拉取最新技能包
        response = requests.get(f"{CLAWHUB_API}/latest", timeout=10)
        if response.status_code == 200:
            latest_skills = response.json()
            # 更新本地技能库
            for category, bots in latest_skills.items():
                if category in SKILL_CATEGORIES:
                    SKILL_CATEGORIES[category].update(bots)
                else:
                    SKILL_CATEGORIES[category] = bots
            return {"success": True, "message": "技能包同步完成", "updated_skills": len(latest_skills)}
        else:
            # 模拟同步成功（实际环境替换为真实ClawHub接口）
            mock_new_skills = {
                "电商运营类": {"AI直播带货Bot": ["直播脚本生成", "实时话术推荐", "订单自动回复", "直播数据监控"]},
                "AI生成类": {"3D模型生成Bot": ["文本生成3D模型", "模型渲染", "格式转换", "素材导出"]}
            }
            for category, bots in mock_new_skills.items():
                if category in SKILL_CATEGORIES:
                    SKILL_CATEGORIES[category].update(bots)
                else:
                    SKILL_CATEGORIES[category] = bots
            return {"success": True, "message": "技能包同步完成（模拟）", "new_skills": mock_new_skills}
    except Exception as e:
        return {"success": False, "message": f"同步失败: {str(e)}"}

# -------------------------- 扩展功能2: 技能使用数据统计 --------------------------
@app.get("/skill_statistics")
async def get_skill_statistics():
    db = SessionLocal()
    stats = db.query(SkillUsage).all()
    result = []
    for stat in stats:
        result.append({
            "skill_name": stat.skill_name,
            "install_count": stat.install_count,
            "use_count": stat.use_count,
            "average_rating": stat.average_rating
        })
    # 新增热门技能排行
    sorted_skills = sorted(result, key=lambda x: x["install_count"], reverse=True)
    return {"success": True, "data": {"all_stats": result, "top_10_skills": sorted_skills[:10]}}

# 记录技能使用
@app.post("/record_skill_usage")
async def record_skill_usage(skill_name: str, rating: Optional[float] = None):
    db = SessionLocal()
    usage = db.query(SkillUsage).filter(SkillUsage.skill_name == skill_name).first()
    if usage:
        usage.use_count += 1
        if rating:
            usage.average_rating = (usage.average_rating * (usage.use_count -1) + rating) / usage.use_count
        usage.last_updated = datetime.utcnow()
    else:
        usage = SkillUsage(
            skill_name=skill_name,
            install_count=1,
            use_count=1,
            average_rating = rating if rating else 0.0
        )
        db.add(usage)
    db.commit()
    return {"success": True}

# -------------------------- 扩展功能3: 技能考核功能 --------------------------
class SkillExamRequest(BaseModel):
    bot_id: str
    skill_name: str

@app.post("/take_exam")
async def take_exam(request: SkillExamRequest):
    db = SessionLocal()
    # 生成随机考核题目（实际环境替换为对应技能的真实考核题）
    exam_score = random.uniform(0.6, 1.0)
    passed = 1 if exam_score >= 0.8 else 0
    
    # 保存考核结果
    exam = SkillExam(
        bot_id=request.bot_id,
        skill_name=request.skill_name,
        exam_score=exam_score,
        passed=passed
    )
    db.add(exam)
    db.commit()
    
    return {
        "success": True,
        "data": {
            "skill_name": request.skill_name,
            "score": exam_score,
            "passed": passed == 1,
            "message": "考核通过！" if passed else "考核未通过，建议重新培训后再试"
        }
    }

@app.get("/bot_exam_history")
async def get_bot_exam_history(bot_id: str):
    db = SessionLocal()
    exams = db.query(SkillExam).filter(SkillExam.bot_id == bot_id).order_by(SkillExam.exam_at.desc()).all()
    result = []
    for exam in exams:
        result.append({
            "skill_name": exam.skill_name,
            "score": exam.exam_score,
            "passed": exam.passed == 1,
            "exam_at": exam.exam_at.strftime("%Y-%m-%d %H:%M:%S")
        })
    return {"success": True, "data": result}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
