#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
企业微信自动化分析演示
展示如何自动化分析企业微信群消息
"""

import pyautogui
import time
import json
import os
from datetime import datetime

class WeChatWorkAnalyzerDemo:
    def __init__(self):
        self.screen_width, self.screen_height = pyautogui.size()
        print(f"屏幕尺寸: {self.screen_width}x{self.screen_height}")
        
        # 安全设置
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.5
        
        # 配置路径
        self.config_path = os.path.expanduser("~/.hermes/enterprise-wechat/config.json")
        
    def load_config(self):
        """加载配置"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载配置失败: {e}")
            return None
    
    def take_screenshot_demo(self):
        """演示截图功能"""
        print("\n=== 演示：截图分析 ===")
        
        # 1. 截取全屏
        print("1. 截取全屏...")
        full_screen = pyautogui.screenshot()
        full_screen.save("demo_fullscreen.png")
        print("   全屏截图已保存")
        
        # 2. 截取特定区域（模拟搜索框区域）
        print("2. 截取搜索框区域...")
        search_area = (50, 50, 200, 40)  # x, y, width, height
        search_screenshot = pyautogui.screenshot(region=search_area)
        search_screenshot.save("demo_search_area.png")
        print("   搜索框区域截图已保存")
        
        # 3. 截取消息区域
        print("3. 截取消息区域...")
        message_area = (300, 200, 800, 600)
        message_screenshot = pyautogui.screenshot(region=message_area)
        message_screenshot.save("demo_message_area.png")
        print("   消息区域截图已保存")
        
        return {
            "full_screen": "demo_fullscreen.png",
            "search_area": "demo_search_area.png",
            "message_area": "demo_message_area.png"
        }
    
    def simulate_message_analysis(self):
        """模拟消息分析"""
        print("\n=== 演示：消息分析 ===")
        
        # 模拟消息数据
        mock_messages = [
            {
                "timestamp": "2026-05-05 09:00:00",
                "user": "张三",
                "content": "系统出现故障，无法登录",
                "group": "客户A"
            },
            {
                "timestamp": "2026-05-05 09:15:00",
                "user": "李四",
                "content": "数据库连接超时",
                "group": "客户A"
            },
            {
                "timestamp": "2026-05-05 10:00:00",
                "user": "王五",
                "content": "功能正常，运行稳定",
                "group": "客户B"
            },
            {
                "timestamp": "2026-05-05 10:30:00",
                "user": "赵六",
                "content": "页面加载缓慢",
                "group": "客户B"
            },
            {
                "timestamp": "2026-05-05 11:00:00",
                "user": "钱七",
                "content": "数据同步失败",
                "group": "客户C"
            }
        ]
        
        # 分析故障
        fault_keywords = ["故障", "异常", "报错", "无法", "失败", "超时", "缓慢"]
        fault_messages = []
        
        for msg in mock_messages:
            content = msg["content"]
            if any(keyword in content for keyword in fault_keywords):
                fault_messages.append(msg)
        
        # 统计群活跃度
        group_stats = {}
        for msg in mock_messages:
            group = msg["group"]
            if group not in group_stats:
                group_stats[group] = {
                    "total_messages": 0,
                    "fault_messages": 0,
                    "messages": []
                }
            group_stats[group]["total_messages"] += 1
            group_stats[group]["messages"].append(msg)
            
            if any(keyword in msg["content"] for keyword in fault_keywords):
                group_stats[group]["fault_messages"] += 1
        
        # 生成分析报告
        report = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_messages": len(mock_messages),
            "fault_messages": len(fault_messages),
            "fault_rate": len(fault_messages) / len(mock_messages) * 100,
            "group_analysis": group_stats,
            "fault_details": fault_messages,
            "recommendations": []
        }
        
        # 生成建议
        for group, stats in group_stats.items():
            if stats["fault_messages"] > 2:
                report["recommendations"].append(f"群 '{group}' 故障较多（{stats['fault_messages']}个），建议重点关注")
            elif stats["total_messages"] > 10:
                report["recommendations"].append(f"群 '{group}' 活跃度高（{stats['total_messages']}条消息），建议安排专人跟进")
        
        return report
    
    def analyze_group_activity(self, group_name, days=7):
        """分析群活跃度"""
        print(f"\n=== 演示：群 '{group_name}' 活跃度分析 ===")
        
        # 模拟活跃度数据
        mock_activity = {
            "客户A": {"total": 156, "avg_daily": 22.3, "peak": "2026-05-04", "peak_messages": 45},
            "客户B": {"total": 89, "avg_daily": 12.7, "peak": "2026-05-03", "peak_messages": 28},
            "客户C": {"total": 234, "avg_daily": 33.4, "peak": "2026-05-05", "peak_messages": 67},
            "客户D": {"total": 45, "avg_daily": 6.4, "peak": "2026-05-02", "peak_messages": 15},
            "客户E": {"total": 12, "avg_daily": 1.7, "peak": "2026-05-01", "peak_messages": 5}
        }
        
        activity = mock_activity.get(group_name, {"total": 0, "avg_daily": 0, "peak": None, "peak_messages": 0})
        
        analysis = {
            "group": group_name,
            "period": f"最近{days}天",
            "total_messages": activity["total"],
            "avg_daily_messages": activity["avg_daily"],
            "peak_day": activity["peak"],
            "peak_messages": activity["peak_messages"],
            "activity_level": self.get_activity_level(activity["avg_daily"])
        }
        
        return analysis
    
    def get_activity_level(self, avg_daily):
        """获取活跃度等级"""
        if avg_daily >= 30:
            return "高"
        elif avg_daily >= 10:
            return "中"
        elif avg_daily >= 1:
            return "低"
        else:
            return "极低"
    
    def simulate_automation_workflow(self):
        """模拟自动化工作流"""
        print("\n=== 演示：自动化工作流 ===")
        
        # 步骤1：启动企业微信
        print("步骤1: 启动企业微信")
        print("  ✓ 企业微信已在运行")
        
        # 步骤2：切换到群聊列表
        print("步骤2: 切换到群聊列表")
        print("  模拟按下 Ctrl+1...")
        time.sleep(0.5)
        
        # 步骤3：搜索群聊
        print("步骤3: 搜索群聊")
        print("  模拟输入群名...")
        time.sleep(0.5)
        
        # 步骤4：进入群聊
        print("步骤4: 进入群聊")
        print("  模拟按下 Enter...")
        time.sleep(0.5)
        
        # 步骤5：滚动查看消息
        print("步骤5: 滚动查看消息")
        print("  模拟滚动10次...")
        for i in range(10):
            print(f"  滚动 {i+1}/10")
            time.sleep(0.2)
        
        # 步骤6：分析消息
        print("步骤6: 分析消息内容")
        print("  ✓ 识别故障关键词")
        print("  ✓ 统计消息数量")
        print("  ✓ 生成分析报告")
        
        # 步骤7：保存结果
        print("步骤7: 保存分析结果")
        print("  ✓ 生成JSON报告")
        print("  ✓ 生成文本报告")
        
        print("\n✓ 自动化工作流演示完成")
    
    def generate_demo_report(self):
        """生成演示报告"""
        print("\n=== 生成演示报告 ===")
        
        # 加载配置
        config = self.load_config()
        if not config:
            print("✗ 无法加载配置文件")
            return
        
        # 分析每个群
        all_groups = config.get('internal_groups', []) + list(config.get('external_groups', {}).values())
        
        report = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "analysis_type": "demo_analysis",
            "groups_analyzed": len(all_groups),
            "group_results": {},
            "summary": {},
            "recommendations": []
        }
        
        # 分析每个群
        for group in all_groups:
            activity = self.analyze_group_activity(group)
            report["group_results"][group] = activity
            
            # 生成建议
            if activity["activity_level"] == "高":
                report["recommendations"].append(f"群 '{group}' 活跃度高，建议安排专人跟进")
            elif activity["activity_level"] == "极低":
                report["recommendations"].append(f"群 '{group}' 活跃度极低，建议主动沟通")
        
        # 生成摘要
        total_groups = len(all_groups)
        high_activity = sum(1 for g in all_groups if self.analyze_group_activity(g)["activity_level"] == "高")
        medium_activity = sum(1 for g in all_groups if self.analyze_group_activity(g)["activity_level"] == "中")
        low_activity = sum(1 for g in all_groups if self.analyze_group_activity(g)["activity_level"] in ["低", "极低"])
        
        report["summary"] = {
            "total_groups": total_groups,
            "high_activity_groups": high_activity,
            "medium_activity_groups": medium_activity,
            "low_activity_groups": low_activity,
            "analysis_coverage": f"{total_groups}/{total_groups} (100%)"
        }
        
        # 保存报告
        report_path = f"~/.hermes/enterprise-wechat/demo_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        report_path = os.path.expanduser(report_path)
        
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"✓ 演示报告已保存: {report_path}")
        
        # 显示报告摘要
        print("\n=== 报告摘要 ===")
        print(f"分析时间: {report['timestamp']}")
        print(f"分析群数: {report['summary']['total_groups']}")
        print(f"高活跃群: {report['summary']['high_activity_groups']}")
        print(f"中活跃群: {report['summary']['medium_activity_groups']}")
        print(f"低活跃群: {report['summary']['low_activity_groups']}")
        
        print("\n=== 改进建议 ===")
        for i, rec in enumerate(report['recommendations'], 1):
            print(f"{i}. {rec}")
        
        return report_path
    
    def run_demo(self):
        """运行演示"""
        print("企业微信自动化分析演示")
        print("=" * 60)
        
        # 1. 演示截图功能
        screenshots = self.take_screenshot_demo()
        
        # 2. 演示消息分析
        analysis_report = self.simulate_message_analysis()
        
        # 3. 演示自动化工作流
        self.simulate_automation_workflow()
        
        # 4. 生成演示报告
        report_path = self.generate_demo_report()
        
        # 5. 显示结果
        print("\n" + "=" * 60)
        print("演示完成！")
        print("=" * 60)
        print("生成的文件:")
        print(f"1. 截图文件:")
        for name, path in screenshots.items():
            print(f"   {name}: {path}")
        print(f"2. 分析报告: {report_path}")
        
        print("\n演示说明:")
        print("- 截图功能可以用于识别UI元素")
        print("- 消息分析可以识别故障和异常")
        print("- 自动化工作流可以减少人工操作")
        print("- 定时任务可以每天自动执行")
        
        return True

def main():
    """主函数"""
    try:
        analyzer = WeChatWorkAnalyzerDemo()
        analyzer.run_demo()
    except KeyboardInterrupt:
        print("\n演示被用户中断")
    except Exception as e:
        print(f"\n演示出错: {e}")
        import traceback
        traceback.print_exc()
        
    return 0

if __name__ == "__main__":
    main()