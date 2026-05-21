#!/bin/bash
# 企业微信群消息分析 - 一键执行脚本
# 先尝试从Docker容器获取真实数据，没有则用模拟模式

echo "========================================"
echo "沃趣科技群消息分析服务"
date '+%Y-%m-%d %H:%M:%S'
echo "========================================"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# 检查是否有真实消息数据
MSG_FILE="$SCRIPT_DIR/wechat-finance-service/data/messages.json"
if [ -f "$MSG_FILE" ] && [ -s "$MSG_FILE" ]; then
    MSG_COUNT=$(python3 -c "import json; print(len(json.load(open('$MSG_FILE'))))" 2>/dev/null)
    if [ "$MSG_COUNT" -gt 0 ]; then
        echo "✅ 检测到 $MSG_COUNT 条真实消息数据"
        python3 "$SCRIPT_DIR/wechat-finance-service/src/analyze_and_report.py"
        exit $?
    fi
fi

# 使用本地分析脚本（模拟模式）
echo "ℹ️ 使用模拟数据模式（尚未获取到真实消息）"
python3 "$SCRIPT_DIR/wechat-finance-service/src/analyze_and_report.py"
