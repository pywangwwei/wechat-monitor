# 企业微信 消息采集与分析平台

企业微信会话存档消息采集、分析、监控展示平台

## 项目结构

```
enterprise-wechat/
├── config.json                       # 配置文件（群列表、邮箱设置、分析参数）
├── fixed_customer_analysis.py        # 主分析脚本
├── enhanced_48hour_analysis.py       # 48小时深度分析（问题分类/群活跃/满意度）
├── 48hour_analysis.py                # 基础48小时分析
├── demo_analysis.py                  # 演示模式分析
├── run_analysis.sh                   # 一键执行分析
├── scripts/
│   ├── wechat_screen_capture_v3.py   # 截图+OCR采集器（推荐）
│   ├── wechat_screen_capture_v2.py   # V2采集器
│   └── wechat_active_collector.py    # 主动截图采集器
├── wechat-finance-service/           # Docker版会话存档服务
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── src/
│       ├── fetch_messages.py         # HTTP API拉取消息
│       ├── WeWorkFinanceSDK_fixed.py # C SDK Python封装（正确版）
│       ├── analyze_and_report.py     # 容器内分析报告
│       ├── monitor_ver7.py           # ver=7新密钥监控脚本
│       └── ...
├── 客服沟通模板.md                   # 客服沟通文档
└── 工单内容.md                       # 工单模板
```

## 核心功能

1. **会话存档消息采集**：通过企业微信HTTP API `cgi-bin/message/getchatdata` 拉取群聊加密消息
2. **C SDK解密**：使用官方C SDK（WeWorkFinanceSdk_C）解密会话存档内容
3. **多版本密钥管理**：支持RSA publickey_ver版本切换，自动适配企微后台密钥轮换
4. **群消息分析引擎**：自动分类问题类型（性能/网络/数据/功能/接口）、统计群活跃度、识别故障
5. **客户满意度分析**：负面情绪检测、不满意反馈识别、问题持续时间追踪
6. **邮件报告**：通过SMTP（腾讯企业邮箱）发送分析报告
7. **截图+OCR方案**：macOS屏幕截图 + tesseract OCR作为会话存档替代方案
8. **Docker容器化**：wechat-finance-service作为长期运行服务，15分钟自动拉取

## 采集方案对比

| 方案 | 状态 | 说明 |
|------|------|------|
| HTTP API + C SDK解密 | 🟢 主力方案 | 拉取成功、解密需要匹配公钥版本 |
| macOS截图 + OCR | 🟡 备用方案 | tesseract中文OCR可行，需屏幕权限 |

## 快速开始

```bash
# 一键执行分析
bash run_analysis.sh

# Docker服务
cd wechat-finance-service && docker-compose up -d

# 拉取最新消息
docker exec wechat-finance python3 /app/src/fetch_messages.py

# 监控ver=7新消息
docker exec wechat-finance python3 /app/src/monitor_ver7.py
```

## 技术栈

- **Python 3.9+**: requests, cryptography, ctypes
- **企业微信C SDK**: WeWorkFinanceSdk_C
- **容器**: Docker, Docker Compose
- **分析**: 规则引擎（关键词+正则匹配）
- **通知**: SMTP（腾讯企业邮箱）
- **OCR**: tesseract (macOS备用方案)

## 仓库

https://github.com/pywangwwei/wechat-monitor
