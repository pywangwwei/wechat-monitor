#!/bin/bash
# 企业微信群简报生成脚本

# 设置路径
REPORT_DIR="$HOME/.hermes/enterprise-wechat"
ANALYZER_SCRIPT="$HOME/.hermes/skills/productivity/enterprise-wechat-group-management/scripts/analyze_wechat_groups.py"
SUMMARY_SCRIPT="$REPORT_DIR/run_summary_analysis.sh"

# 创建报告目录
mkdir -p "$REPORT_DIR"

echo "企业微信群管理简报系统"
echo "========================"
echo "执行时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo ""

# 选项菜单
echo "请选择操作:"
echo "1. 生成当前简报（使用模拟数据）"
echo "2. 查看最新简报"
echo "3. 查看所有简报"
echo "4. 手动执行自动化分析（需要企业微信客户端）"
echo "5. 配置群列表"
echo "6. 查看定时任务状态"
echo "0. 退出"
echo ""

read -p "请输入选项 (0-6): " choice

case $choice in
    1)
        echo "正在生成简报..."
        python3 "$ANALYZER_SCRIPT"
        
        # 显示最新简报
        LATEST_REPORT=$(ls -t "$REPORT_DIR"/summary_report_*.txt 2>/dev/null | head -1)
        if [ -n "$LATEST_REPORT" ]; then
            echo ""
            echo "最新简报内容:"
            echo "========================"
            cat "$LATEST_REPORT"
        fi
        ;;
        
    2)
        LATEST_REPORT=$(ls -t "$REPORT_DIR"/summary_report_*.txt 2>/dev/null | head -1)
        if [ -n "$LATEST_REPORT" ]; then
            echo "最新简报 ($LATEST_REPORT):"
            echo "========================"
            cat "$LATEST_REPORT"
        else
            echo "未找到简报文件，请先生成简报。"
        fi
        ;;
        
    3)
        echo "所有简报列表:"
        echo "========================"
        ls -lt "$REPORT_DIR"/summary_report_*.txt 2>/dev/null | head -10
        ;;
        
    4)
        echo "注意：此功能需要企业微信客户端已安装并运行"
        echo "将运行自动化分析脚本..."
        python3 "$HOME/.hermes/skills/productivity/enterprise-wechat-group-management/scripts/automate_wechat.py"
        ;;
        
    5)
        echo "当前配置文件内容:"
        echo "========================"
        cat "$REPORT_DIR/config.json"
        echo ""
        echo "如需修改配置，请编辑文件: $REPORT_DIR/config.json"
        ;;
        
    6)
        echo "定时任务状态:"
        echo "========================"
        hermes cron list | grep "企业微信群"
        ;;
        
    0)
        echo "退出系统"
        exit 0
        ;;
        
    *)
        echo "无效选项，请重新选择"
        ;;
esac

echo ""
echo "========================"
echo "操作完成"