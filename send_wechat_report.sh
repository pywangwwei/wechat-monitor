#!/bin/bash
# 企业微信群分析简报 - 最终版本
# 包含邮件发送功能

REPORT_DIR="$HOME/.hermes/enterprise-wechat"
EMAIL_RECIPIENT="xianwei.wang@woqutech.com"

echo "企业微信群分析简报系统"
echo "========================"
echo "执行时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo ""

# 1. 生成夜间分析简报
echo "1. 正在生成夜间分析简报..."
python3 "$HOME/.hermes/skills/productivity/enterprise-wechat-group-management/scripts/simple_night_analysis.py"

# 2. 查找最新简报
LATEST_SUMMARY=$(ls -t "$REPORT_DIR"/night_summary_*.txt 2>/dev/null | head -1)
if [ -n "$LATEST_SUMMARY" ]; then
    echo ""
    echo "2. 最新简报生成成功:"
    echo "   文件: $LATEST_SUMMARY"
    echo ""
    
    # 3. 显示简报内容（截取前50行）
    echo "3. 简报内容预览:"
    echo "========================"
    head -50 "$LATEST_SUMMARY"
    echo "..."
    echo ""
    
    # 4. 准备邮件内容
    EMAIL_SUBJECT="企业微信群分析简报 - $(date '+%Y-%m-%d')"
    EMAIL_CONTENT=$(cat "$LATEST_SUMMARY")
    
    # 5. 尝试发送邮件
    echo "4. 正在发送邮件到 $EMAIL_RECIPIENT..."
    
    # 方法1: 使用系统mail命令
    if command -v mail >/dev/null 2>&1; then
        echo "使用系统mail命令发送..."
        {
            echo "Subject: $EMAIL_SUBJECT"
            echo "To: $EMAIL_RECIPIENT"
            echo "Content-Type: text/plain; charset=utf-8"
            echo "MIME-Version: 1.0"
            echo ""
            cat "$LATEST_SUMMARY"
        } | mail -s "$EMAIL_SUBJECT" "$EMAIL_RECIPIENT"
        
        if [ $? -eq 0 ]; then
            echo "✅ 邮件发送成功！"
        else
            echo "❌ 系统mail发送失败"
        fi
    else
        echo "❌ 系统未安装mail命令"
    fi
    
    # 6. 提供手动发送选项
    echo ""
    echo "5. 手动发送选项:"
    echo "========================"
    echo "如果自动发送失败，可以使用以下方式手动发送："
    echo ""
    echo "方法1: 复制邮件内容"
    echo "cat $LATEST_SUMMARY | pbcopy"
    echo ""
    echo "方法2: 使用其他邮件客户端"
    echo "附件文件: $LATEST_SUMMARY"
    echo "收件人: $EMAIL_RECIPIENT"
    echo "主题: $EMAIL_SUBJECT"
    echo ""
    echo "方法3: 使用Python脚本（需要正确配置邮件）"
    echo "python3 $HOME/.hermes/skills/productivity/enterprise-wechat-group-management/scripts/system_email_sender.py"
    echo ""
    
    # 7. 保存发送记录
    SEND_LOG="$REPORT_DIR/send_log_$(date '+%Y%m%d_%H%M%S').txt"
    {
        echo "企业微信群分析简报 - 发送记录"
        echo "发送时间: $(date '+%Y-%m-%d %H:%M:%S')"
        echo "收件人: $EMAIL_RECIPIENT"
        echo "主题: $EMAIL_SUBJECT"
        echo "附件: $LATEST_SUMMARY"
        echo "状态: 已准备发送"
        echo ""
        echo "简报内容:"
        echo "========================"
        cat "$LATEST_SUMMARY"
    } > "$SEND_LOG"
    
    echo "6. 发送记录已保存到: $SEND_LOG"
    
else
    echo "❌ 未找到简报文件"
    exit 1
fi

echo ""
echo "========================"
echo "操作完成"