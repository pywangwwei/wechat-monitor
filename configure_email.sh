#!/bin/bash
# 配置企业微信群邮件通知

EMAIL_CONFIG="$HOME/.hermes/enterprise-wechat/email_config.json"

echo "企业微信群分析 - 邮件配置"
echo "============================"
echo "请配置腾讯企业邮箱信息"
echo ""

# 检查是否已有配置
if [ -f "$EMAIL_CONFIG" ]; then
    echo "当前配置:"
    cat "$EMAIL_CONFIG"
    echo ""
    read -p "是否要修改配置？(y/n): " modify
    if [ "$modify" != "y" ]; then
        echo "配置保持不变"
        exit 0
    fi
fi

# 输入配置信息
read -p "请输入发送邮箱地址 (例如: hermes@woqutech.com): " sender_email
read -p "请输入邮箱密码或专用密码: " sender_password
read -p "请输入SMTP服务器 (默认: smtp.exmail.qq.com): " smtp_server
read -p "请输入SMTP端口 (默认: 465): " smtp_port

# 设置默认值
smtp_server=${smtp_server:-"smtp.exmail.qq.com"}
smtp_port=${smtp_port:-"465"}

# 创建配置
cat > "$EMAIL_CONFIG" << EOF
{
  "smtp_server": "$smtp_server",
  "smtp_port": $smtp_port,
  "sender_email": "$sender_email",
  "sender_password": "$sender_password"
}
EOF

echo ""
echo "✅ 配置已保存到: $EMAIL_CONFIG"
echo ""
echo "测试邮件连接..."

# 测试邮件连接
cd "$HOME/.hermes/skills/productivity/enterprise-wechat-group-management/scripts"
python3 -c "
import sys
sys.path.append('.')
from email_notifier import test_email_connection
if test_email_connection():
    print('✅ 邮件连接测试成功')
else:
    print('❌ 邮件连接测试失败，请检查配置')
"

echo ""
echo "配置完成！现在可以执行夜间分析了。"