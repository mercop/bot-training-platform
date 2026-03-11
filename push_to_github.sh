#!/bin/bash

# Bot职业技能培训平台 - GitHub 推送脚本
# 用法: ./push_to_github.sh

echo "🤖 Bot职业技能培训平台 - GitHub 推送脚本"
echo "============================================"
echo ""

# 检查是否已经在git仓库中
if [ ! -d ".git" ]; then
    echo "❌ 错误: 当前目录不是git仓库"
    echo "请先运行: git init"
    exit 1
fi

# 检查是否有提交
if [ -z "$(git log --oneline 2>/dev/null)" ]; then
    echo "⚠️  警告: 没有发现任何提交"
    echo "正在添加所有文件并创建初始提交..."
    git add .
    git commit -m "Initial commit: Bot职业技能培训平台 v1.0.0

- 30类Bot技能包，覆盖8大职业分类
- 一键培训功能，支持自定义技能组合
- 技能评估报告和考核系统
- 技能使用数据统计
- ClawHub技能市场同步接口
- 完整的Web界面和API文档"
fi

# 询问GitHub仓库地址
echo ""
read -p "请输入GitHub仓库地址 (例如: git@github.com:yourusername/bot-training-platform.git): " REPO_URL

if [ -z "$REPO_URL" ]; then
    echo "❌ 错误: 未提供仓库地址"
    exit 1
fi

# 添加远程仓库
echo ""
echo "📡 添加远程仓库..."
git remote add origin $REPO_URL 2>/dev/null || git remote set-url origin $REPO_URL

# 推送代码
echo "🚀 推送代码到GitHub..."
git branch -M main
git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ 成功！项目已推送到GitHub"
    echo "📦 项目地址: $REPO_URL"
else
    echo ""
    echo "❌ 推送失败"
    echo "请检查:"
    echo "  1. 仓库地址是否正确"
    echo "  2. 是否已在GitHub上创建了仓库"
    echo "  3. 是否有推送权限"
    echo ""
    echo "创建仓库步骤:"
    echo "  1. 访问 https://github.com/new"
    echo "  2. 仓库名称: bot-training-platform"
    echo "  3. 描述: Bot职业技能培训平台，30类Bot技能包一键培训"
    echo "  4. 选择 Public 或 Private"
    echo "  5. 点击 Create repository"
    echo "  6. 运行此脚本重新推送"
    exit 1
fi
