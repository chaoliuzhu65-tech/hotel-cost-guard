#!/bin/bash
# GitHub 推送脚本 - Hotel Cost Guard

echo "🚀 开始推送 Hotel Cost Guard 到 GitHub..."

# 配置信息
GITHUB_USER="chaoliuzhu65-tech"
REPO_NAME="hotel-cost-guard"
REMOTE_URL="https://github.com/${GITHUB_USER}/${REPO_NAME}.git"

# 检查 Git 配置
echo "1️⃣ 检查 Git 配置..."
git config user.name || git config user.name "晁留柱"
git config user.email || git config user.email "chaoliuzhu65-tech@github.com"

# 添加远程仓库
echo "2️⃣ 配置远程仓库..."
git remote remove origin 2>/dev/null
git remote add origin $REMOTE_URL

# 查看提交历史
echo "3️⃣ 查看提交历史..."
git log --oneline

# 推送前确认
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📦 准备推送到 GitHub"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "仓库：${REMOTE_URL}"
echo "分支：master"
echo ""
echo "提交记录:"
git log --oneline -5
echo ""
echo "文件清单:"
git ls-files | head -20
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# 询问确认
read -p "确认推送？(y/n): " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "4️⃣ 推送到 GitHub..."
    git push -u origin master
    
    if [ $? -eq 0 ]; then
        echo ""
        echo "✅ 推送成功！"
        echo ""
        echo "📄 项目主页:"
        echo "   https://github.com/${GITHUB_USER}/${REPO_NAME}"
        echo ""
        echo "📋 下一步操作:"
        echo "   1. 访问 GitHub 仓库页面"
        echo "   2. 完善 README（已包含）"
        echo "   3. 添加 Topics: hotel, cost-control, ai, feishu"
        echo "   4. 设置 GitHub Pages（可选）"
        echo "   5. 通知所有 AI 伙伴部署"
        echo ""
    else
        echo ""
        echo "❌ 推送失败！"
        echo ""
        echo "可能原因:"
        echo "   1. GitHub 账号未配置 SSH key"
        echo "   2. 仓库不存在（需先在 GitHub 创建）"
        echo "   3. 网络连接问题"
        echo ""
        echo "解决方案:"
        echo "   方式 1: 使用 HTTPS + Token"
        echo "   git remote set-url origin https://<TOKEN>@github.com/${GITHUB_USER}/${REPO_NAME}.git"
        echo ""
        echo "   方式 2: 配置 SSH key"
        echo "   ssh-keygen -t ed25519 -C \"your_email@example.com\""
        echo "   然后将 ~/.ssh/id_ed25519.pub 添加到 GitHub SSH Keys"
        echo ""
    fi
else
    echo "❌ 推送已取消"
    echo ""
    echo "手动推送命令:"
    echo "   git push -u origin master"
    echo ""
fi
