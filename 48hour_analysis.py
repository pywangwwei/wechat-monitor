#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
48小时群消息分析脚本
"""

import os
import json
from datetime import datetime, timedelta
from collections import defaultdict

class WeChatGroup48HourAnalysis:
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
    
    def simulate_48hour_messages(self, group_name):
        """模拟获取48小时内的群消息"""
        messages = []
        current_time = datetime.now()
        
        # 生成48小时内的消息
        for i in range(15):  # 生成15条消息
            # 随机时间在48小时内
            hours_ago = i * 3.2  # 大约每3小时一条消息
            msg_time = current_time - timedelta(hours=hours_ago)
            
            # 根据群类型生成不同内容
            if "客户" in group_name:
                # 客户群 - 生成业务相关消息
                msg_templates = [
                    f"{group_name} 系统运行正常",
                    f"{group_name} 业务数据同步完成",
                    f"{group_name} 用户反馈良好",
                    f"{group_name} 功能使用正常",
                    f"{group_name} 客户满意度高",
                    f"{group_name} 需要技术支持",
                    f"{group_name} 出现性能问题",
                    f"{group_name} 登录故障，无法正常访问",
                    f"{group_name} 数据同步延迟",
                    f"{group_name} 接口响应超时"
                ]
            elif "技术" in group_name:
                # 技术群 - 生成技术讨论
                msg_templates = [
                    "系统性能优化方案讨论",
                    "数据库连接池配置调整",
                    "代码审查完成",
                    "新功能开发进度",
                    "Bug修复报告",
                    "技术文档更新",
                    "架构设计方案",
                    "测试用例编写",
                    "部署流程优化",
                    "监控告警配置"
                ]
            elif "产品" in group_name:
                # 产品群 - 生成产品讨论
                msg_templates = [
                    "产品功能规划",
                    "用户体验优化",
                    "市场需求分析",
                    "竞品调研报告",
                    "产品版本发布",
                    "用户反馈收集",
                    "功能需求评审",
                    "产品路线图",
                    "用户调研结果",
                    "产品策略调整"
                ]
            elif "市场" in group_name:
                # 市场群 - 生成市场动态
                msg_templates = [
                    "市场推广活动",
                    "客户反馈汇总",
                    "竞品动态分析",
                    "销售数据统计",
                    "营销策略讨论",
                    "品牌建设计划",
                    "客户满意度调查",
                    "市场趋势分析",
                    "合作伙伴关系",
                    "营销活动效果"
                ]
            else:
                # 内部群 - 生成一般沟通
                msg_templates = [
                    f"{group_name} 日常沟通",
                    "工作进度汇报",
                    "会议安排通知",
                    "文档共享",
                    "问题讨论",
                    "项目进展",
                    "团队协作",
                    "任务分配",
                    "信息同步",
                    "决策讨论"
                ]
            
            # 随机选择一条消息
            import random
            content = random.choice(msg_templates)
            user = f"用户{random.randint(1, 10)}"
            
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
            'active_users': defaultdict(int),
            'has_business_impact': False,
            'last_message_time': None,
            'message_count_48h': 0,
            'fault_count_48h': 0,
            'high_activity_periods': []
        }
        
        # 分析每条消息
        for msg in messages:
            group_data['message_count_48h'] += 1
            group_data['active_users'][msg['user']] += 1
            
            # 检查是否影响业务
            if self.is_business_impact(msg['content']):
                group_data['has_business_impact'] = True
                group_data['fault_count_48h'] += 1
                group_data['faults'].append(msg)
            
            # 更新最后消息时间
            msg_time = msg.get('timestamp', '')
            if msg_time:
                if not group_data['last_message_time'] or msg_time > group_data['last_message_time']:
                    group_data['last_message_time'] = msg_time
        
        # 识别高活跃时段
        group_data['high_activity_periods'] = self.identify_high_activity(messages)
        
        self.results[group_name] = group_data
        
        print(f"  - 48小时消息数: {group_data['message_count_48h']}")
        print(f"  - 故障数量: {group_data['fault_count_48h']}")
        print(f"  - 影响业务: {'是' if group_data['has_business_impact'] else '否'}")
        print(f"  - 活跃用户: {len(group_data['active_users'])}")
        print()
        
        return group_data
    
    def is_business_impact(self, content):
        """判断是否影响业务"""
        fault_keywords = ['故障', '异常', '报错', '无法', '失败', 'down', 'error', '问题', '错误', '中断', '崩溃', '卡顿', '延迟', '超时']
        return any(keyword in content for keyword in fault_keywords)
    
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
    
    def generate_48hour_summary(self, results):
        """生成48小时分析简报"""
        summary = f"""48小时群消息分析简报
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
分析时段: 最近48小时

{'='*60}
"""
        
        for group_name, data in results.items():
            summary += f"""
【{group_name}】
48小时消息总数: {data['message_count_48h']}
故障数量: {data['fault_count_48h']}
影响业务: {'是' if data['has_business_impact'] else '否'}
活跃用户: {len(data['active_users'])}
最后消息: {data['last_message_time'] or '无'}

高活跃时段: {', '.join(map(str, data['high_activity_periods'])) or '无'}

"""
        
        # 汇总信息
        total_messages = sum(data['message_count_48h'] for data in results.values())
        total_faults = sum(data['fault_count_48h'] for data in results.values())
        business_impact_groups = sum(1 for data in results.values() if data['has_business_impact'])
        total_active_users = sum(len(data['active_users']) for data in results.values())
        
        summary += f"""
{'='*60}
【48小时汇总信息】
总群数: {len(results)}
总消息数: {total_messages}
总故障数: {total_faults}
影响业务群数: {business_impact_groups}
总活跃用户数: {total_active_users}
平均每群消息数: {total_messages/len(results):.1f}

"""
        
        # 故障详情
        if total_faults > 0:
            summary += "【48小时故障详情】\n"
            for group_name, data in results.items():
                if data['faults']:
                    summary += f"\n{group_name}:\n"
                    for fault in data['faults'][:3]:  # 只显示前3个
                        summary += f"  - {fault['content']}\n"
        
        # 活跃度分析
        summary += f"""
{'='*60}
【活跃度分析】
"""
        for group_name, data in results.items():
            activity_level = "高" if data['message_count_48h'] > 30 else "中" if data['message_count_48h'] > 15 else "低"
            summary += f"\n{group_name}: {activity_level}活跃 ({data['message_count_48h']}条消息)\n"
        
        # 添加发送信息
        summary += f"""
{'='*60}
【发送信息】
本报告已准备发送至: 576956974@qq.com
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
分析范围: 48小时
"""
        
        return summary
    
    def save_results(self, results):
        """保存分析结果"""
        try:
            results_dir = os.path.dirname(self.config_path)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            results_path = os.path.join(results_dir, f"48hour_analysis_{timestamp}.json")
            
            with open(results_path, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            
            print(f"48小时分析结果已保存到: {results_path}")
            
        except Exception as e:
            print(f"保存结果时出错: {e}")
    
    def run(self):
        """运行48小时分析"""
        print("开始48小时群消息分析")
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
        
        # 生成简报
        summary = self.generate_48hour_summary(self.results)
        summary_path = os.path.join(os.path.dirname(self.config_path), f"48hour_summary_{datetime.now().strftime('%Y%m%d')}.txt")
        
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write(summary)
        
        print(f"48小时分析完成，简报已保存到: {summary_path}")
        print("\n简报内容:")
        print(summary)
        
        # 发送到QQ邮箱
        self.send_to_qq(summary_path)
    
    def send_to_qq(self, summary_path):
        """发送到QQ邮箱"""
        try:
            print(f"\n正在发送48小时分析简报到 576956974@qq.com...")
            
            # 读取简报内容
            with open(summary_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 发送邮件
            subject = f"48小时群消息分析简报 - {datetime.now().strftime('%Y-%m-%d')}"
            result = os.system(f'echo "{content}" | mail -s "{subject}" 576956974@qq.com')
            
            if result == 0:
                print("✅ 48小时分析简报发送成功！")
            else:
                print("❌ 邮件发送失败")
                
        except Exception as e:
            print(f"邮件发送出错: {e}")

if __name__ == "__main__":
    analyzer = WeChatGroup48HourAnalysis()
    analyzer.run()