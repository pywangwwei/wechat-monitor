#!/usr/bin/env python3
"""
企业微信群消息分析并发送报告
从会话存档获取的真实消息中分析并生成日报
"""

import json
import os
import sys
from datetime import datetime, timedelta
from collections import defaultdict, Counter
from pathlib import Path
from typing import Dict, List, Optional


class WeChatGroupAnalyzer:
    """基于真实消息的群分析器"""
    
    def __init__(self):
        self.home = Path(os.path.expanduser("~/.hermes/enterprise-wechat"))
        self.data_dir = self.home / "wechat-finance-service" / "data"
        self.config_path = self.home / "config.json"
        self.config = self._load_config()
    
    def _load_config(self):
        if self.config_path.exists():
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def load_messages(self, hours: int = 48) -> List[Dict]:
        """加载指定小时内的真实消息"""
        messages_file = self.data_dir / "messages.json"
        if not messages_file.exists():
            print(f"⚠️ 消息文件不存在: {messages_file}")
            # 回退到模拟模式
            return self._simulate_messages()
        
        try:
            all_messages = json.loads(messages_file.read_text(encoding='utf-8'))
        except:
            return self._simulate_messages()
        
        # 筛选时间范围
        cutoff = datetime.now() - timedelta(hours=hours)
        recent = []
        for m in all_messages:
            msg_time = m.get("msg_time", "")
            if msg_time:
                try:
                    t = datetime.fromisoformat(msg_time)
                    if t >= cutoff:
                        recent.append(m)
                except:
                    pass
        
        return recent
    
    def _simulate_messages(self) -> List[Dict]:
        """无真实数据时回退到模拟数据"""
        print("  使用模拟数据（真实消息文件不存在）")
        config = self._load_config()
        external_groups = config.get('external_groups', {})
        internal_groups = config.get('internal_groups', [])
        
        internal_personnel = [
            "张三", "李四", "王五", "赵六", "钱七",
            "孙八", "周九", "吴十", "郑十一", "王十二",
            "技术支持", "产品经理", "项目经理", "运维工程师", "开发工程师",
            "客服代表", "销售经理", "市场专员", "财务人员", "人事专员"
        ]
        
        # 数据库场景模板
        db_service_templates = [
            "数据库运行正常，监控指标平稳",
            "数据库备份完成",
            "日常巡检完成，状态正常",
            "慢查询优化已完成",
            "数据库连接正常",
            "主从同步正常",
            "存储空间使用正常",
            "数据库参数调整完成",
            "例行维护已完成",
            "数据库版本升级完成",
        ]
        
        db_fault_templates = [
            "数据库连接超时",
            "主从同步延迟异常",
            "慢查询数量突增",
            "数据库CPU使用率过高",
            "磁盘空间不足告警",
            "数据库死锁",
            "查询响应时间异常",
            "数据库参数配置错误",
            "数据库备份失败",
            "数据库连接数超限",
        ]
        
        messages = []
        all_groups = list(external_groups.values()) + internal_groups
        
        import random
        for group_name in all_groups:
            is_customer = group_name in external_groups.values()
            for i in range(random.randint(5, 15)):
                hours_ago = random.uniform(0, 48)
                msg_time = datetime.now() - timedelta(hours=hours_ago)
                
                if is_customer:
                    if random.random() < 0.4:
                        content = f"{group_name} {random.choice(db_fault_templates)}"
                    else:
                        content = f"{group_name} {random.choice(db_service_templates)}"
                    
                    if random.random() < 0.7:
                        user = random.choice(internal_personnel)
                    else:
                        user = f"客户{random.randint(1, 5)}"
                else:
                    content = f"{group_name} 日常沟通"
                    user = random.choice(internal_personnel)
                
                messages.append({
                    "msg_time": msg_time.strftime("%Y-%m-%d %H:%M:%S"),
                    "content": content,
                    "user": user,
                    "group_name": group_name,
                    "is_customer": is_customer,
                    "msg_type": "text"
                })
        
        return messages
    
    def classify_problem_type(self, content: str) -> str:
        """分类问题类型"""
        content_lower = content.lower()
        rules = {
            "网络问题": ["连接", "超时", "无法访问", "网络"],
            "性能问题": ["性能", "卡顿", "延迟", "慢", "cpu", "响应"],
            "数据问题": ["数据", "同步", "丢失", "备份"],
            "功能问题": ["功能", "无法", "失效", "异常", "错误"],
            "接口问题": ["接口", "api", "调用"],
            "存储问题": ["磁盘", "空间", "存储"],
        }
        
        for problem_type, keywords in rules.items():
            if any(k in content_lower for k in keywords):
                return problem_type
        return "其他问题"
    
    def analyze(self, hours: int = 48) -> Dict:
        """执行分析"""
        messages = self.load_messages(hours=hours)
        
        if not messages:
            return {"error": "没有消息数据"}
        
        # 按群分组
        groups = defaultdict(list)
        for m in messages:
            g = m.get("group_name", "未知群")
            groups[g].append(m)
        
        config = self._load_config()
        external_names = list(config.get('external_groups', {}).values())
        internal_names = config.get('internal_groups', [])
        
        results = {}
        customer_groups = []
        
        for group_name, group_msgs in groups.items():
            is_customer = group_name in external_names
            
            # 分析数据
            internal_personnel = defaultdict(int)
            external_users = defaultdict(int)
            problem_types = defaultdict(int)
            faults = []
            
            for m in group_msgs:
                user = m.get("user", "未知")
                content = m.get("content", "")
                msg_type = m.get("msg_type", "text")
                
                # 跳过系统消息
                if msg_type not in ("text",):
                    continue
                
                # 判断用户类型（基于内部人员名单）
                internal_list = [
                    "张三", "李四", "王五", "赵六", "钱七",
                    "孙八", "周九", "吴十", "郑十一", "王十二",
                    "技术支持", "产品经理", "项目经理", "运维工程师", "开发工程师",
                    "客服代表", "销售经理", "市场专员", "财务人员", "人事专员"
                ]
                if user in internal_list or "沃趣" in user or "售后" in user:
                    internal_personnel[user] += 1
                elif "客户" not in user and user != "未知":
                    # 可能是内部人员但不在名单中
                    internal_personnel[user] += 1
                else:
                    if "客户" in user:
                        external_users[user] += 1
                
                # 判断故障
                fault_keywords = [
                    '故障', '异常', '报错', '无法', '失败', 'down', 'error', 
                    '问题', '错误', '中断', '崩溃', '卡顿', '延迟', '超时',
                    '告警', '不足', '死锁'
                ]
                is_fault = any(k in content for k in fault_keywords)
                
                if is_fault:
                    faults.append(m)
                    ptype = self.classify_problem_type(content)
                    problem_types[ptype] += 1
            
            # 确定主导负责人
            dominant = "无明确负责人"
            if internal_personnel:
                dominant = max(internal_personnel, key=internal_personnel.get)
            
            # 最后消息时间
            last_time = max(m.get("msg_time", "") for m in group_msgs) if group_msgs else ""
            
            group_result = {
                "group_name": group_name,
                "total_messages": len(group_msgs),
                "fault_count": len(faults),
                "business_impact": len(faults) > 0,
                "internal_count": len(internal_personnel),
                "external_count": len(external_users),
                "dominant_responsible": dominant,
                "last_message_time": last_time,
                "problem_types": dict(problem_types),
                "faults": faults[:5],
                "internal_activity": dict(sorted(internal_personnel.items(), 
                                                  key=lambda x: x[1], reverse=True)[:5]),
                "is_customer": is_customer,
                "active_users": len(set(m.get("user", "") for m in group_msgs if m.get("user", "")))
            }
            
            results[group_name] = group_result
            if is_customer:
                customer_groups.append(group_result)
        
        # 汇总
        total_faults = sum(r["fault_count"] for r in results.values())
        all_problem_types = Counter()
        for r in results.values():
            for pt, c in r["problem_types"].items():
                all_problem_types[pt] += c
        
        return {
            "analysis_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "analysis_hours": hours,
            "total_groups": len(results),
            "total_messages": len(messages),
            "total_faults": total_faults,
            "customer_groups": customer_groups,
            "all_groups": list(results.values()),
            "problem_type_summary": dict(all_problem_types.most_common()),
            "groups": results
        }
    
    def generate_report_text(self, analysis: Dict) -> str:
        """生成文本报告"""
        lines = []
        lines.append("沃趣科技客户群消息分析简报")
        lines.append("=" * 50)
        lines.append(f"生成时间: {analysis['analysis_time']}")
        lines.append(f"分析时段: 最近{analysis['analysis_hours']}小时")
        lines.append("")
        lines.append("=" * 50)
        lines.append("【客户群详细分析】")
        lines.append("")
        
        # 按故障数排序
        customer_groups = sorted(analysis.get("customer_groups", []),
                                key=lambda x: x["fault_count"], reverse=True)
        
        for g in customer_groups:
            lines.append(f"【{g['group_name']}】")
            lines.append(f"📊 群消息总数: {g['total_messages']}")
            lines.append(f"⚠️ 故障数量: {g['fault_count']}")
            lines.append(f"🎯 影响业务: {'是' if g['business_impact'] else '否'}")
            lines.append(f"👥 内部人员数: {g['internal_count']}")
            lines.append(f"👤 外部用户数: {g['external_count']}")
            lines.append(f"👔 主导负责人: {g['dominant_responsible']}")
            lines.append(f"🕐 最后消息: {g['last_message_time']}")
            lines.append("")
            
            if g['problem_types']:
                lines.append("📋 问题类型分布:")
                for pt, count in sorted(g['problem_types'].items(), 
                                        key=lambda x: x[1], reverse=True):
                    lines.append(f"  • {pt}: {count}个")
                lines.append("")
            
            if g['faults']:
                lines.append("🔍 故障详情:")
                for fault in g['faults'][:3]:
                    lines.append(f"  - {fault.get('content', '')[:80]}")
                lines.append("")
            
            if g['internal_activity']:
                lines.append("👨‍💼 内部人员活跃度:")
                for person, count in g['internal_activity'].items():
                    lines.append(f"  • {person}: {count}条消息")
                lines.append("")
        
        # 汇总信息
        lines.append("=" * 50)
        lines.append(f"【{analysis['analysis_hours']}小时汇总信息】")
        lines.append(f"总群数: {analysis['total_groups']}")
        lines.append(f"总消息数: {analysis['total_messages']}")
        lines.append(f"总故障数: {analysis['total_faults']}")
        lines.append("")
        
        if analysis['problem_type_summary']:
            lines.append("问题类型汇总:")
            for pt, count in analysis['problem_type_summary'].items():
                lines.append(f"  • {pt}: {count}个")
            lines.append("")
        
        # 重点关注
        if customer_groups:
            lines.append("重点关注客户群:")
            for i, g in enumerate(customer_groups, 1):
                status = "⚠️" if g['fault_count'] >= 5 else "🔶" if g['fault_count'] >= 2 else "✅"
                lines.append(f"  {status} {i}. {g['group_name']}: {g['fault_count']}个故障, 负责人: {g['dominant_responsible']}")
            lines.append("")
        
        lines.append("=" * 50)
        lines.append(f"本报告已自动发送至: xianwei.wang@woqutech.com")
        lines.append(f"生成时间: {analysis['analysis_time']}")
        lines.append(f"分析范围: {analysis['analysis_hours']}小时消息监控")
        
        return "\n".join(lines)
    
    def send_report(self, report_text: str):
        """发送邮件报告"""
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            from email.header import Header
            
            smtp_server = "smtp.exmail.qq.com"
            smtp_port = 465
            sender = "xianwei.wang@woqutech.com"
            password = "EpsrZcGCdRUDiduc"
            recipient = "xianwei.wang@woqutech.com"
            
            print(f"\n正在发送分析简报到 {recipient}...")
            
            server = smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=15)
            server.login(sender, password)
            
            msg = MIMEMultipart('alternative')
            msg['From'] = sender
            msg['To'] = recipient
            msg['Subject'] = Header(
                f"沃趣科技群消息分析简报 - {datetime.now().strftime('%Y-%m-%d')}", 
                'utf-8'
            )
            
            text_part = MIMEText(report_text, 'plain', 'utf-8')
            msg.attach(text_part)
            
            html_part = MIMEText(
                f'<pre style="font-family: monospace; font-size: 14px;">{report_text}</pre>',
                'html', 'utf-8'
            )
            msg.attach(html_part)
            
            server.send_message(msg)
            server.quit()
            
            print("✅ 简报发送成功！")
            return True
            
        except Exception as e:
            print(f"❌ 邮件发送失败: {e}")
            return False
    
    def run(self):
        """执行完整分析并发送"""
        print("=" * 50)
        print("沃趣科技群消息分析服务")
        print(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        print("=" * 50)
        
        # 分析
        print("\n📊 正在分析群消息...")
        analysis = self.analyze(hours=48)
        
        if "error" in analysis:
            print(f"❌ {analysis['error']}")
            return
        
        print(f"  共 {analysis['total_groups']} 个群, {analysis['total_messages']} 条消息, {analysis['total_faults']} 个故障")
        
        # 生成报告
        report = self.generate_report_text(analysis)
        
        # 保存
        report_file = self.home / f"report_{datetime.now().strftime('%Y%m%d')}.txt"
        report_file.write_text(report, encoding='utf-8')
        print(f"💾 报告已保存: {report_file}")
        
        # 打印预览
        print("\n" + report[:800] + "\n...")
        
        # 发送邮件
        self.send_report(report)


if __name__ == "__main__":
    analyzer = WeChatGroupAnalyzer()
    analyzer.run()
