#!/bin/bash
# 企业微信群分析简报生成脚本

# 设置脚本目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ANALYZER_SCRIPT="$SCRIPT_DIR/analyze_wechat_groups.py"
REPORT_DIR="$HOME/.hermes/enterprise-wechat"

# 创建报告目录
mkdir -p "$REPORT_DIR"

echo "开始生成企业微信群分析简报..."
echo "执行时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo "====================================="

# 运行分析脚本
cd "$SCRIPT_DIR"
python3 "$ANALYZER_SCRIPT"

echo ""
echo "====================================="
echo "简报生成完成！"

# 显示最新的简报文件
LATEST_REPORT=$(ls -t "$REPORT_DIR"/summary_report_*.txt 2>/dev/null | head -1)
if [ -n "$LATEST_REPORT" ]; then
    echo ""
    echo "最新简报内容:"
    echo "====================================="
    cat "$LATEST_REPORT"
else
    echo "未找到简报文件，请检查分析脚本是否正常执行。"
fi