# 企业微信群管理系统使用说明

## 系统概述

本系统用于自动分析企业微信群消息，生成客户故障汇总报告和群活跃度分析，并支持邮件通知功能。

## 主要功能

1. **群消息分析** - 自动分析24小时内的群消息
2. **故障识别** - 识别影响业务的故障信息
3. **活跃度统计** - 统计群内活跃用户和消息数量
4. **邮件通知** - 自动发送分析简报到指定邮箱
5. **定时任务** - 支持每天凌晨0点自动执行

## 文件结构

```
~/.hermes/enterprise-wechat/
├── config.json                    # 群配置文件
├── email_config.json              # 邮件配置文件
├── send_wechat_report.sh          # 主执行脚本
├── run_analysis.sh                # 手动分析脚本
├── view_reports.sh                # 查看报告脚本
├── night_summary_*.txt            # 生成的分析简报
├── send_log_*.txt                 # 发送记录
└── night_analysis_*.json          # 详细分析结果

~/.hermes/skills/productivity/enterprise-wechat-group-management/
└── scripts/
    ├── simple_night_analysis.py   # 简化版分析脚本
    ├── night_analysis.py         # 完整版分析脚本
    ├── email_notifier.py         # 邮件通知功能
    └── system_email_sender.py    # 系统邮件发送器
```

## 使用方法

### 1. 配置群信息

编辑 `~/.hermes/enterprise-wechat/config.json`：

```json
{
  "internal_groups": ["内部群1", "内部群2", "技术交流群", "产品讨论群", "市场部群"],
  "external_groups": {
    "客户A简称": "客户A全称",
    "客户B简称": "客户B全称"
  }
}
```

### 2. 配置邮件通知

运行邮件配置脚本：

```bash
~/.hermes/enterprise-wechat/configure_email.sh
```

输入以下信息：
- 发件人邮箱: hermes@woqutech.com
- 邮箱密码: WoquTech2024
- SMTP服务器: smtp.exmail.qq.com
- SMTP端口: 465

### 3. 执行分析

#### 手动执行
```bash
~/.hermes/enterprise-wechat/send_wechat_report.sh
```

#### 查看报告
```bash
~/.hermes/enterprise-wechat/view_reports.sh
```

#### 查看定时任务
```bash
hermes cron list
```

### 4. 定时任务配置

系统已配置每天凌晨0点自动执行：

```bash
# 查看定时任务
hermes cron list

# 手动触发
hermes cron run <job_id>
```

## 分析结果格式

### 简报内容

```
夜间群消息分析简报
生成时间: 2026-05-05 13:40:57
分析时段: 最近24小时

【群名称】
消息总数: X
故障数量: X
影响业务: 是/否
活跃用户: X
最后消息: 时间

【汇总信息】
总群数: X
总消息数: X
总故障数: X
影响业务群数: X

【故障详情】
群名称:
  - 故障描述1
  - 故障描述2
```

### 邮件发送

- 收件人: xianwei.wang@woqutech.com
- 主题: 企业微信群分析简报 - 日期
- 附件: night_summary_YYYYMMDD.txt

## 故障处理

### 常见问题

1. **邮件发送失败**
   - 检查网络连接
   - 验证邮箱配置
   - 使用手动发送选项

2. **企业微信连接问题**
   - 确保企业微信客户端运行
   - 检查群配置是否正确

3. **分析结果为空**
   - 确保群有24小时内的消息
   - 检查群名称配置

### 手动发送选项

如果自动发送失败，可以使用以下方法：

```bash
# 方法1: 复制邮件内容
cat ~/.hermes/enterprise-wechat/night_summary_*.txt | pbcopy

# 方法2: 使用邮件客户端
附件: ~/.hermes/enterprise-wechat/night_summary_YYYYMMDD.txt
收件人: xianwei.wang@woqutech.com
主题: 企业微信群分析简报 - 日期
```

## 系统维护

### 清理旧文件

```bash
# 清理7天前的报告
find ~/.hermes/enterprise-wechat/ -name "night_summary_*.txt" -mtime +7 -delete

# 清理7天前的分析结果
find ~/.hermes/enterprise-wechat/ -name "night_analysis_*.json" -mtime +7 -delete
```

### 更新配置

如需添加新群或修改配置，编辑 `config.json` 后重启定时任务：

```bash
hermes cron remove <job_id>
hermes cron create -n "企业微信群分析" -p "每天凌晨0点分析企业微信群消息" -s "0 0 * * *" ~/.hermes/enterprise-wechat/send_wechat_report.sh
```

## 技术支持

如遇到问题，请检查：
1. 系统日志: `~/.hermes/logs/`
2. 企业微信客户端状态
3. 邮件服务器连接状态

---
版本: 1.0
更新时间: 2026-05-05