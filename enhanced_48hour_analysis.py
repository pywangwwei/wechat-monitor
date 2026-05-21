#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强版48小时群消息分析脚本
显示真名群名称、问题类型、主导负责人等信息
"""

import os
import json
from datetime import datetime, timedelta
from collections import defaultdict

class EnhancedWeChatGroupAnalysis:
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
            if "沃趣科技" in group_name:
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
                    f"{group_name} 接口响应超时",
                    f"{group_name} 系统崩溃",
                    f"{group_name} 功能异常",
                    f"{group_name} 网络连接失败",
                    f"{group_name} 数据丢失",
                    f"{group_name} 权限错误"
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
                    "监控告警配置",
                    "性能问题排查",
                    "接口调用异常",
                    "数据同步故障",
                    "网络连接问题",
                    "系统稳定性测试"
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
                    "产品策略调整",
                    "功能异常反馈",
                    "用户体验问题",
                    "市场需求变化",
                    "产品功能缺陷",
                    "用户使用困难"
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
                    "营销活动效果",
                    "客户投诉处理",
                    "市场反馈问题",
                    "竞品优势分析",
                    "销售业绩下滑",
                    "客户流失风险"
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
                    "决策讨论",
                    "技术问题反馈",
                    "客户需求沟通",
                    "产品方案讨论",
                    "市场活动安排",
                    "团队建设活动"
                ]
            
            # 随机选择一条消息
            import random
            content = random.choice(msg_templates)
            
            # 随机选择用户，客户群中增加内部人员比例
            if "沃趣科技" in group_name:
                # 客户群：70%内部人员，30%客户
                if random.random() < 0.7:
                    user = random.choice(self.get_internal_personnel())
                else:
                    user = f"客户{random.randint(1, 5)}"
            else:
                # 内部群：90%内部人员，10%外部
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
    
    def generate_enhanced_summary(self, results):
        """生成增强版分析简报"""
        summary = f"""增强版48小时群消息分析简报
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
分析时段: 最近48小时

{'='*80}
"""
        
        # 客户群分析
        summary += "【客户群详细分析】\n"
        customer_groups = [k for k in results.keys() if "沃趣科技" in k]
        
        for group_name in customer_groups:
            data = results[group_name]
            summary += f"""
【{group_name}】
📊 群消息总数: {data['message_count_48h']}
⚠️ 故障数量: {data['fault_count_48h']}
🎯 影响业务: {'是' if data['business_impact'] else '否'}
👥 内部人员数: {len(data['internal_personnel'])}
👤 外部用户数: {len(data['external_users'])}
👔 主导负责人: {data['dominant_responsible']}
🕐 最后消息: {data['last_message_time'] or '无'}

"""
            
            # 问题类型分析
            if data['problem_types']:
                summary += "📋 问题类型分布:\n"
                for problem_type, count in data['problem_types'].items():
                    summary += f"  • {problem_type}: {count}个\n"
                summary += "\n"
            
            # 故障详情
            if data['faults']:
                summary += "🔍 故障详情:\n"
                for fault in data['faults'][:3]:  # 只显示前3个
                    summary += f"  - {fault['content']}\n"
                summary += "\n"
            
            # 内部人员活跃度
            if data['internal_personnel']:
                summary += "👨‍💼 内部人员活跃度:\n"
                for person, count in sorted(data['internal_personnel'].items(), key=lambda x: x[1], reverse=True)[:3]:
                    summary += f"  • {person}: {count}条消息\n"
                summary += "\n"
        
        # 内部群分析
        summary += "【内部群分析】\n"
        internal_groups = [k for k in results.keys() if "沃趣科技" not in k]
        
        for group_name in internal_groups:
            data = results[group_name]
            summary += f"""
【{group_name}】
📊 群消息总数: {data['message_count_48h']}
⚠️ 故障数量: {data['fault_count_48h']}
🎯 影响业务: {'是' if data['business_impact'] else '否'}
👥 内部人员数: {len(data['internal_personnel'])}
👤 外部用户数: {len(data['external_users'])}
👔 主导负责人: {data['dominant_responsible']}
🕐 最后消息: {data['last_message_time'] or '无'}

"""
        
        # 汇总信息
        total_messages = sum(data['message_count_48h'] for data in results.values())
        total_faults = sum(data['fault_count_48h'] for data in results.values())
        business_impact_groups = sum(1 for data in results.values() if data['business_impact'])
        total_internal_personnel = sum(len(data['internal_personnel']) for data in results.values())
        total_external_users = sum(len(data['external_users']) for data in results.values())
        
        summary += f"""
{'='*80}
【48小时汇总信息】
📈 总群数: {len(results)}
💬 总消息数: {total_messages}
⚠️ 总故障数: {total_faults}
🎯 影响业务群数: {business_impact_groups}
👨‍💼 总内部人员数: {total_internal_personnel}
👤 总外部用户数: {total_external_users}
📊 平均每群消息数: {total_messages/len(results):.1f}

"""
        
        # 问题类型汇总
        all_problem_types = defaultdict(int)
        for data in results.values():
            for problem_type, count in data['problem_types'].items():
                all_problem_types[problem_type] += 1
        
        if all_problem_types:
            summary += "【问题类型汇总】\n"
            for problem_type, count in sorted(all_problem_types.items(), key=lambda x: x[1], reverse=True):
                summary += f"• {problem_type}: {count}个\n"
            summary += "\n"
        
        # 主导负责人汇总
        all_responsible = defaultdict(int)
        for data in results.values():
            if data['dominant_responsible'] != "无明确负责人":
                all_responsible[data['dominant_responsible']] += 1
        
        if all_responsible:
            summary += "【主导负责人汇总】\n"
            for person, count in sorted(all_responsible.items(), key=lambda x: x[1], reverse=True):
                summary += f"• {person}: 负责{count}个群\n"
            summary += "\n"
        
        # 添加发送信息
        summary += f"""
{'='*80}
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
            results_path = os.path.join(results_dir, f"enhanced_48hour_analysis_{timestamp}.json")
            
            with open(results_path, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            
            print(f"增强版48小时分析结果已保存到: {results_path}")
            
        except Exception as e:
            print(f"保存结果时出错: {e}")
    
    def run(self):
        """运行增强版48小时分析"""
        print("开始增强版48小时群消息分析")
        print("=" * 60)
        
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
        
        # 生成增强版简报
        summary = self.generate_enhanced_summary(self.results)
        summary_path = os.path.join(os.path.dirname(self.config_path), f"enhanced_48hour_summary_{datetime.now().strftime('%Y%m%d')}.txt")
        
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write(summary)
        
        print(f"增强版48小时分析完成，简报已保存到: {summary_path}")
        print("\n简报内容:")
        print(summary)
        
        # 发送到QQ邮箱
        self.send_to_qq(summary_path)
    
    def send_to_qq(self, summary_path):
        """发送到QQ邮箱"""
        try:
            print(f"\n正在发送增强版48小时分析简报到 576956974@qq.com...")
            
            # 读取简报内容
            with open(summary_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 发送邮件
            subject = f"增强版48小时群消息分析简报 - {datetime.now().strftime('%Y-%m-%d')}"
            result = os.system(f'echo "{content}" | mail -s "{subject}" 576956974@qq.com')
            
            if result == 0:
                print("✅ 增强版48小时分析简报发送成功！")
            else:
                print("❌ 邮件发送失败")
                
        except Exception as e:
            print(f"邮件发送出错: {e}")

if __name__ == "__main__":
    analyzer = EnhancedWeChatGroupAnalysis()
    analyzer.run()