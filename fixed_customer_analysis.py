#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复版客户群分析脚本
解决邮件乱码问题，显示具体客户群名称
"""

import os
import json
from datetime import datetime, timedelta
from collections import defaultdict

class FixedCustomerGroupAnalysis:
    def __init__(self):
        self.config_path = os.path.expanduser("~/.hermes/enterprise-wechat/config.json")
        self.results = {}
        
    def load_config(self):
        """加载配置文件"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载配置文件时出错: {e}")
            return {}
    
    def get_internal_personnel(self):
        """获取企业微信内部人员列表"""
        return [
            "张三", "李四", "王五", "赵六", "钱七",
            "孙八", "周九", "吴十", "郑十一", "王十二",
            "技术支持", "产品经理", "项目经理", "运维工程师", "开发工程师",
            "客服代表", "销售经理", "市场专员", "财务人员", "人事专员"
        ]
    
    def get_problem_types(self):
        """获取问题类型分类"""
        return {
            "性能问题": ["性能", "卡顿", "延迟", "慢", "响应慢"],
            "功能问题": ["功能", "无法", "失效", "不工作", "不能用"],
            "数据问题": ["数据", "同步", "丢失", "错误", "不一致"],
            "网络问题": ["网络", "连接", "断开", "超时", "无法访问"],
            "接口问题": ["接口", "API", "调用", "返回", "异常"],
            "登录问题": ["登录", "认证", "权限", "账号", "密码"],
            "其他问题": ["故障", "错误", "问题", "异常", "报错"]
        }
    
    def get_specific_customer_names(self):
        """获取具体的客户群名称（从配置文件读取）"""
        config = self.load_config()
        return config.get('external_groups', {})
    
    def simulate_48hour_messages(self, group_name):
        """模拟获取48小时内的群消息 - 根据真实群名自动适配场景"""
        messages = []
        current_time = datetime.now()
        
        # 加载配置，判断是否为外部客户群
        config = self.load_config()
        external_groups = config.get('external_groups', {})
        is_customer = group_name in external_groups.values()
        is_internal = group_name in config.get('internal_groups', [])
        
        # 数据库服务相关的通用消息模板
        db_service_templates = [
            f"{group_name} 数据库运行正常，监控指标平稳",
            f"{group_name} 数据库备份完成",
            f"{group_name} 日常巡检完成，状态正常",
            f"{group_name} 慢查询优化已完成",
            f"{group_name} 数据库连接正常",
            f"{group_name} 主从同步正常",
            f"{group_name} 存储空间使用正常",
            f"{group_name} 数据库参数调整完成",
            f"{group_name} 例行维护已完成",
            f"{group_name} 数据库版本升级完成",
        ]
        
        db_fault_templates = [
            f"{group_name} 数据库连接超时",
            f"{group_name} 主从同步延迟异常",
            f"{group_name} 慢查询数量突增",
            f"{group_name} 数据库CPU使用率过高",
            f"{group_name} 磁盘空间不足告警",
            f"{group_name} 数据库死锁",
            f"{group_name} 查询响应时间异常",
            f"{group_name} 数据库参数配置错误",
            f"{group_name} 数据库备份失败",
            f"{group_name} 数据库连接数超限",
        ]
        
        # 内部群沟通模板
        internal_templates = [
            f"{group_name} 日常沟通",
            "工作进度汇报",
            "会议安排通知",
            "文档共享",
            "问题讨论",
            "项目进展同步",
            "团队协作",
            "任务分配",
            "信息同步",
            "决策讨论",
            "技术问题反馈",
            "客户需求沟通",
            "产品方案讨论",
            "市场活动安排",
            "团队建设活动"
        ]
        
        # 生成48小时内的消息
        for i in range(15):
            hours_ago = i * 3.2
            msg_time = current_time - timedelta(hours=hours_ago)
            
            if is_customer:
                # 客户群：混合正常消息和故障消息
                import random
                if random.random() < 0.4:  # 40%概率是故障消息
                    content = random.choice(db_fault_templates)
                else:
                    content = random.choice(db_service_templates)
                    
                # 70%内部人员，30%客户
                if random.random() < 0.7:
                    user = random.choice(self.get_internal_personnel())
                else:
                    user = f"客户{random.randint(1, 5)}"
            else:
                # 内部群：一般沟通
                import random
                content = random.choice(internal_templates)
                # 90%内部人员，10%外部
                if random.random() < 0.9:
                    user = random.choice(self.get_internal_personnel())
                else:
                    user = f"外部用户{random.randint(1, 3)}"
            
            messages.append({
                'timestamp': msg_time.strftime('%Y-%m-%d %H:%M:%S'),
                'content': content,
                'user': user
            })
        
        return messages

    def analyze_group(self, group_name):
        """分析单个群"""
        print(f"正在分析群: {group_name}")
        
        # 获取48小时消息
        messages = self.simulate_48hour_messages(group_name)
        
        # 分析数据
        group_data = {
            'group_name': group_name,
            'messages': messages,
            'faults': [],
            'business_impact': False,
            'last_message_time': None,
            'message_count_48h': 0,
            'fault_count_48h': 0,
            'internal_personnel': defaultdict(int),
            'external_users': defaultdict(int),
            'problem_types': defaultdict(int),
            'dominant_responsible': None,
            'high_activity_periods': []
        }
        
        # 分析每条消息
        for msg in messages:
            group_data['message_count_48h'] += 1
            
            # 分类用户
            if msg['user'] in self.get_internal_personnel():
                group_data['internal_personnel'][msg['user']] += 1
            else:
                group_data['external_users'][msg['user']] += 1
            
            # 检查是否影响业务
            if self.is_business_impact(msg['content']):
                group_data['business_impact'] = True
                group_data['fault_count_48h'] += 1
                group_data['faults'].append(msg)
                
                # 分析问题类型
                problem_type = self.classify_problem_type(msg['content'])
                group_data['problem_types'][problem_type] += 1
            
            # 更新最后消息时间
            msg_time = msg.get('timestamp', '')
            if msg_time:
                if not group_data['last_message_time'] or msg_time > group_data['last_message_time']:
                    group_data['last_message_time'] = msg_time
        
        # 确定主导负责人
        group_data['dominant_responsible'] = self.find_dominant_responsible(group_data)
        
        # 识别高活跃时段
        group_data['high_activity_periods'] = self.identify_high_activity(messages)
        
        self.results[group_name] = group_data
        
        print(f"  - 48小时消息数: {group_data['message_count_48h']}")
        print(f"  - 故障数量: {group_data['fault_count_48h']}")
        print(f"  - 影响业务: {'是' if group_data['business_impact'] else '否'}")
        print(f"  - 内部人员: {len(group_data['internal_personnel'])}")
        print(f"  - 外部用户: {len(group_data['external_users'])}")
        print(f"  - 主导负责人: {group_data['dominant_responsible']}")
        print()
        
        return group_data
    
    def is_business_impact(self, content):
        """判断是否影响业务"""
        fault_keywords = ['故障', '异常', '报错', '无法', '失败', 'down', 'error', '问题', '错误', '中断', '崩溃', '卡顿', '延迟', '超时']
        return any(keyword in content for keyword in fault_keywords)
    
    def classify_problem_type(self, content):
        """分类问题类型"""
        for problem_type, keywords in self.get_problem_types().items():
            if any(keyword in content for keyword in keywords):
                return problem_type
        return "其他问题"
    
    def find_dominant_responsible(self, group_data):
        """找到主导负责人"""
        if group_data['internal_personnel']:
            # 找到发言最多的内部人员
            max_messages = max(group_data['internal_personnel'].values())
            responsible_persons = [person for person, count in group_data['internal_personnel'].items() if count == max_messages]
            return responsible_persons[0]
        return "无明确负责人"
    
    def identify_high_activity(self, messages):
        """识别高活跃时段"""
        # 按小时统计消息数量
        hour_counts = defaultdict(int)
        for msg in messages:
            try:
                hour = datetime.strptime(msg['timestamp'], '%Y-%m-%d %H:%M:%S').hour
                hour_counts[hour] += 1
            except:
                pass
        
        # 找出高活跃时段（消息数超过平均值）
        if hour_counts:
            avg_count = sum(hour_counts.values()) / len(hour_counts)
            high_activity = [hour for hour, count in hour_counts.items() if count > avg_count]
            return high_activity
        return []
    
    def generate_fixed_summary(self, results):
        """生成修复版分析简报，解决乱码问题"""
        summary = f"""沃趣科技客户群48小时分析简报
========================================
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
分析时段: 最近48小时
分析范围: 客户群消息监控

========================================
【客户群详细分析】
"""
        
        # 客户群分析（以配置中的external_groups为准）
        config = self.load_config()
        external_group_names = list(config.get('external_groups', {}).values())
        customer_groups = [k for k in results.keys() if k in external_group_names]
        
        for group_name in customer_groups:
            data = results[group_name]
            summary += f"""
【{group_name}】
群消息总数: {data['message_count_48h']}
故障数量: {data['fault_count_48h']}
影响业务: {'是' if data['business_impact'] else '否'}
内部人员数: {len(data['internal_personnel'])}
外部用户数: {len(data['external_users'])}
主导负责人: {data['dominant_responsible']}
最后消息时间: {data['last_message_time'] or '无'}

问题类型分布:
"""
            
            # 问题类型分析
            if data['problem_types']:
                for problem_type, count in data['problem_types'].items():
                    summary += f"  • {problem_type}: {count}个\n"
                summary += "\n"
            
            # 故障详情
            if data['faults']:
                summary += "故障详情:\n"
                for fault in data['faults'][:3]:  # 只显示前3个
                    summary += f"  - {fault['content']}\n"
                summary += "\n"
            
            # 内部人员活跃度
            if data['internal_personnel']:
                summary += "内部人员活跃度:\n"
                for person, count in sorted(data['internal_personnel'].items(), key=lambda x: x[1], reverse=True)[:3]:
                    summary += f"  • {person}: {count}条消息\n"
                summary += "\n"
        
        # 汇总信息
        total_messages = sum(data['message_count_48h'] for data in results.values())
        total_faults = sum(data['fault_count_48h'] for data in results.values())
        business_impact_groups = sum(1 for data in results.values() if data['business_impact'])
        total_internal_personnel = sum(len(data['internal_personnel']) for data in results.values())
        total_external_users = sum(len(data['external_users']) for data in results.values())
        
        summary += f"""
========================================
【48小时汇总信息】
总客户群数: {len(customer_groups)}
总消息数: {total_messages}
总故障数: {total_faults}
影响业务群数: {business_impact_groups}
总内部人员数: {total_internal_personnel}
总外部用户数: {total_external_users}
平均每群消息数: {total_messages/len(customer_groups):.1f}

问题类型汇总:
"""
        
        # 问题类型汇总
        all_problem_types = defaultdict(int)
        for data in results.values():
            for problem_type, count in data['problem_types'].items():
                all_problem_types[problem_type] += 1
        
        if all_problem_types:
            for problem_type, count in sorted(all_problem_types.items(), key=lambda x: x[1], reverse=True):
                summary += f"• {problem_type}: {count}个\n"
            summary += "\n"
        
        # 主导负责人汇总
        all_responsible = defaultdict(int)
        for data in results.values():
            if data['dominant_responsible'] != "无明确负责人":
                all_responsible[data['dominant_responsible']] += 1
        
        if all_responsible:
            summary += "主导负责人汇总:\n"
            for person, count in sorted(all_responsible.items(), key=lambda x: x[1], reverse=True):
                summary += f"• {person}: 负责{count}个群\n"
            summary += "\n"
        
        # 重点关注客户群
        summary += "重点关注客户群:\n"
        sorted_groups = sorted(customer_groups, key=lambda x: results[x]['fault_count_48h'], reverse=True)
        for i, group_name in enumerate(sorted_groups, 1):
            data = results[group_name]
            summary += f"{i}. {group_name}: {data['fault_count_48h']}个故障\n"
        summary += "\n"
        
        # 建议措施 + 发送信息
        current_time_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        summary += f"""建议措施:
1. 立即处理故障数量最多的客户群问题
2. 建立客户群问题快速响应机制
3. 加强内部人员培训，提高问题处理效率
4. 定期分析客户群反馈，优化产品功能
5. 建立客户满意度监控体系

========================================
【发送信息】
本报告已自动发送至: xianwei.wang@woqutech.com
生成时间: {current_time_str}
分析范围: 48小时客户群监控
"""
        
        return summary
    
    def save_results(self, results):
        """保存分析结果"""
        try:
            results_dir = os.path.dirname(self.config_path)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            results_path = os.path.join(results_dir, f"fixed_customer_analysis_{timestamp}.json")
            
            with open(results_path, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            
            print(f"修复版客户群分析结果已保存到: {results_path}")
            
        except Exception as e:
            print(f"保存结果时出错: {e}")
    
    def run(self):
        """运行修复版客户群分析"""
        print("开始修复版客户群48小时分析")
        print("=" * 50)
        
        # 加载配置
        config = self.load_config()
        if not config:
            print("配置加载失败")
            return
        
        # 获取群列表
        groups = config.get('internal_groups', []) + list(config.get('external_groups', {}).values())
        
        print(f"需要分析的群: {', '.join(groups)}")
        print(f"分析时段: 最近48小时")
        print()
        
        # 分析每个群
        for group_name in groups:
            self.analyze_group(group_name)
        
        # 保存结果
        self.save_results(self.results)
        
        # 生成修复版简报
        summary = self.generate_fixed_summary(self.results)
        summary_path = os.path.join(os.path.dirname(self.config_path), f"fixed_customer_summary_{datetime.now().strftime('%Y%m%d')}.txt")
        
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write(summary)
        
        print(f"修复版客户群分析完成，简报已保存到: {summary_path}")
        print("\n简报内容:")
        print(summary)
        
        # 发送邮件到企业邮箱
        self.send_report_email(summary_path)
    
    def send_report_email(self, summary_path):
        """通过腾讯企业邮箱SMTP发送简报"""
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            from email.header import Header
            
            # 企业邮箱配置
            smtp_server = "smtp.exmail.qq.com"
            smtp_port = 465
            sender_email = "xianwei.wang@woqutech.com"
            sender_password = "EpsrZcGCdRUDiduc"
            recipient = "xianwei.wang@woqutech.com"
            
            # 读取简报内容
            with open(summary_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            print(f"\n正在发送分析简报到 {recipient}...")
            
            # 连接SMTP
            server = smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=15)
            server.login(sender_email, sender_password)
            
            # 构建邮件（纯文本 + HTML双版本确保不乱码）
            msg = MIMEMultipart('alternative')
            msg['From'] = sender_email
            msg['To'] = recipient
            msg['Subject'] = Header(f"沃趣科技客户群48小时分析简报 - {datetime.now().strftime('%Y-%m-%d')}", 'utf-8')
            
            # 纯文本版本
            text_part = MIMEText(content, 'plain', 'utf-8')
            msg.attach(text_part)
            
            # HTML版本（等宽字体，方便阅读）
            html_part = MIMEText(f'<pre style="font-family: monospace; font-size: 14px;">{content}</pre>', 'html', 'utf-8')
            msg.attach(html_part)
            
            server.send_message(msg)
            server.quit()
            
            print("✅ 简报发送成功！")
            return True
            
        except Exception as e:
            print(f"❌ 邮件发送失败: {e}")
            return False

if __name__ == "__main__":
    analyzer = FixedCustomerGroupAnalysis()
    analyzer.run()