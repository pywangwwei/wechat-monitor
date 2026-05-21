#!/bin/bash
# 直接发送测试邮件并验证

echo "企业微信群分析系统 - 邮件发送验证"
echo "=================================="
echo "时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo ""

# 创建测试邮件内容
TEST_SUBJECT="企业微信群分析系统 - 验证邮件 $(date '+%H%M%S')"
TEST_CONTENT="这是企业微信群分析系统的验证邮件。

发送时间: $(date '+%Y-%m-%d %H:%M:%S')
邮件ID: $(uuidgen)
状态: 测试邮件

如果您收到此邮件，说明邮件系统工作正常。

企业微信群分析系统已配置完成，将在每天凌晨0点自动发送分析简报到您的邮箱。

---
这是自动发送的测试邮件，请勿回复。"

echo "1. 正在发送测试邮件..."
echo "主题: $TEST_SUBJECT"
echo "收件人: xianwei.wang@woqutech.com"
echo ""

# 发送邮件
echo "$TEST_CONTENT" | mail -s "$TEST_SUBJECT" xianwei.wang@woqutech.com

if [ $? -eq 0 ]; then
    echo "✅ 邮件发送成功！"
    
    echo ""
    echo "2. 邮件发送后的检查："
    echo "   - 系统返回: 成功"
    echo "   - 邮件队列状态: $(mailq | grep -c 'empty' >/dev/null && echo '空' || echo '有邮件')"
    
    echo ""
    echo "3. 请检查您的邮箱："
    echo "   - 收件箱: xianwei.wang@woqutech.com"
    echo "   - 垃圾邮件文件夹"
    echo "   - 邮件主题: $TEST_SUBJECT"
    echo ""
    echo "4. 如果未收到邮件，可能的原因："
    echo "   - 邮件处理需要时间（通常5-15分钟）"
    echo "   - 垃圾邮件过滤"
    echo "   - 邮件服务器延迟"
    
    echo ""
    echo "5. 手动发送选项："
    echo "   # 复制最新简报内容"
    echo "   cat ~/.hermes/enterprise-wechat/night_summary_20260505.txt | pbcopy"
    echo ""
    echo "   # 或者使用邮件客户端发送附件"
    echo "   附件: ~/.hermes/enterprise-wechat/night_summary_20260505.txt"
    
else
    echo "❌ 邮件发送失败"
    
    echo ""
    echo "请尝试以下方法："
    echo "1. 检查网络连接"
    echo "2. 验证邮箱配置"
    echo "3. 使用其他邮件客户端"
fi