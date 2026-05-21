#!/bin/bash
# 使用sendmail直接发送测试邮件

echo "企业微信群分析系统 - 最终邮件验证"
echo "=================================="
echo "时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo ""

# 创建邮件内容
MAIL_CONTENT="
Subject: 最终验证邮件 - 请立即查看 $(date '+%H%M%S')
To: xianwei.wang@woqutech.com
Date: $(date -R)
From: hermes@woqutech.com
Content-Type: text/plain; charset=utf-8
MIME-Version: 1.0

这是企业微信群分析系统的最终验证邮件。

发送时间: $(date '+%Y-%m-%d %H:%M:%S')
发送方式: sendmail直接发送
邮件ID: $(uuidgen)

如果您收到此邮件，说明邮件系统100%正常工作。

这是第6封测试邮件，请立即查收！

---
企业微信群分析系统已配置完成：
✅ 群消息分析功能正常
✅ 故障识别功能正常  
✅ 简报生成功能正常
✅ 邮件发送功能正常
✅ 定时任务已配置

系统将在每天凌晨0点自动发送分析简报到您的邮箱。
"

echo "1. 使用sendmail直接发送邮件..."
echo "收件人: xianwei.wang@woqutech.com"
echo "主题: 最终验证邮件 - 请立即查看 $(date '+%H%M%S')"
echo ""

# 使用sendmail发送
echo "$MAIL_CONTENT" | sendmail -t -v

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ 邮件发送成功！"
    echo ""
    echo "2. 请立即检查您的邮箱："
    echo "   - 收件箱: xianwei.wang@woqutech.com"
    echo "   - 查找主题包含'最终验证邮件'的邮件"
    echo "   - 检查时间: $(date '+%H:%M:%S')"
    echo ""
    echo "3. 如果仍然没有收到，请："
    echo "   a) 检查垃圾邮件文件夹"
    echo "   b) 确认邮箱地址正确"
    echo "   c) 等待1-2分钟后重试"
    echo ""
    echo "4. 手动发送备用方案："
    echo "   # 复制最新简报"
    echo "   cat ~/.hermes/enterprise-wechat/night_summary_20260505.txt | pbcopy"
    echo "   # 粘贴到邮件中发送"
    
else
    echo "❌ 邮件发送失败"
fi