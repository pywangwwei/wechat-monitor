#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
企业微信自动化演示脚本
演示如何使用pyautogui操作企业微信
"""

import pyautogui
import time
import sys
import os

class WeChatWorkDemo:
    def __init__(self):
        self.screen_width, self.screen_height = pyautogui.size()
        print(f"屏幕尺寸: {self.screen_width}x{self.screen_height}")
        
        # 安全设置
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 1.0
        
    def wait_for_user(self, message="按回车继续..."):
        """等待用户确认"""
        input(f"\n{message}")
        
    def demo_basic_operations(self):
        """演示基本操作"""
        print("\n=== 基本操作演示 ===")
        
        # 1. 获取当前鼠标位置
        print("1. 获取当前鼠标位置...")
        x, y = pyautogui.position()
        print(f"   当前鼠标位置: ({x}, {y})")
        
        # 2. 移动鼠标
        print("2. 移动鼠标到屏幕中心...")
        center_x, center_y = self.screen_width // 2, self.screen_height // 2
        pyautogui.moveTo(center_x, center_y, duration=1.0)
        time.sleep(2)
        
        # 3. 相对移动
        print("3. 相对移动鼠标...")
        pyautogui.moveRel(100, 100, duration=0.5)
        time.sleep(1)
        pyautogui.moveRel(-100, -100, duration=0.5)
        time.sleep(1)
        
        # 4. 鼠标点击
        print("4. 鼠标点击演示...")
        pyautogui.click()
        time.sleep(1)
        pyautogui.doubleClick()
        time.sleep(1)
        
        # 5. 键盘输入
        print("5. 键盘输入演示...")
        pyautogui.write("企业微信自动化测试", interval=0.1)
        time.sleep(1)
        
        print("✓ 基本操作演示完成")
        
    def demo_wechat_navigation(self):
        """演示企业微信导航"""
        print("\n=== 企业微信导航演示 ===")
        
        # 等待用户将鼠标移动到企业微信窗口
        print("请将鼠标移动到企业微信窗口，然后按回车...")
        input()
        
        # 获取当前鼠标位置
        x, y = pyautogui.position()
        print(f"企业微信窗口位置: ({x}, {y})")
        
        # 模拟按Tab键导航
        print("模拟Tab键导航...")
        for i in range(5):
            pyautogui.press('tab')
            time.sleep(0.5)
            
        # 模拟Enter键
        print("模拟Enter键...")
        pyautogui.press('enter')
        time.sleep(1)
        
        print("✓ 导航演示完成")
        
    def demo_screenshot(self):
        """演示截图功能"""
        print("\n=== 截图演示 ===")
        
        # 1. 全屏截图
        print("1. 全屏截图...")
        screenshot = pyautogui.screenshot()
        screenshot.save("fullscreen_screenshot.png")
        print("   全屏截图已保存为 fullscreen_screenshot.png")
        
        # 2. 区域截图
        print("2. 区域截图...")
        region = (100, 100, 300, 200)
        region_screenshot = pyautogui.screenshot(region=region)
        region_screenshot.save("region_screenshot.png")
        print("   区域截图已保存为 region_screenshot.png")
        
        print("✓ 截图演示完成")
        
    def demo_search_function(self):
        """演示搜索功能"""
        print("\n=== 搜索功能演示 ===")
        
        # 等待用户确认
        print("请在企业微信中打开搜索功能，然后按回车...")
        input()
        
        # 模拟输入搜索内容
        print("模拟输入搜索内容...")
        pyautogui.write("测试群")
        time.sleep(1)
        
        # 模拟按Enter
        pyautogui.press('enter')
        time.sleep(2)
        
        print("✓ 搜索演示完成")
        
    def demo_scroll(self):
        """演示滚动功能"""
        print("\n=== 滚动演示 ===")
        
        print("演示滚动功能...")
        for i in range(5):
            pyautogui.scroll(-100)  # 向下滚动
            time.sleep(0.5)
            
        for i in range(5):
            pyautogui.scroll(100)   # 向上滚动
            time.sleep(0.5)
            
        print("✓ 滚动演示完成")
        
    def demo_hotkeys(self):
        """演示快捷键"""
        print("\n=== 快捷键演示 ===")
        
        # 常用快捷键
        hotkeys = [
            ("Ctrl + 1", "切换到消息列表"),
            ("Ctrl + 2", "切换到通讯录"),
            ("Ctrl + 3", "切换到工作台"),
            ("Alt + F4", "关闭窗口"),
        ]
        
        for key, desc in hotkeys:
            print(f"{key}: {desc}")
            
        # 演示快捷键
        print("\n演示Ctrl + 1 (切换到消息列表)...")
        pyautogui.hotkey('ctrl', '1')
        time.sleep(1)
        
        print("演示Ctrl + 2 (切换到通讯录)...")
        pyautogui.hotkey('ctrl', '2')
        time.sleep(1)
        
        print("演示Ctrl + 1 (切换回消息列表)...")
        pyautogui.hotkey('ctrl', '1')
        time.sleep(1)
        
        print("✓ 快捷键演示完成")
        
    def demo_group_analysis(self):
        """演示群分析流程"""
        print("\n=== 群分析流程演示 ===")
        
        # 模拟分析流程
        steps = [
            "1. 打开企业微信",
            "2. 切换到群聊列表",
            "3. 搜索群聊",
            "4. 进入群聊",
            "5. 滚动查看消息",
            "6. 分析消息内容",
            "7. 生成报告",
        ]
        
        for step in steps:
            print(f"  {step}")
            time.sleep(0.5)
            
        print("\n✓ 群分析流程演示完成")
        
    def run_demo(self):
        """运行演示"""
        print("企业微信自动化演示")
        print("=" * 50)
        
        demos = [
            ("基本操作", self.demo_basic_operations),
            ("企业微信导航", self.demo_wechat_navigation),
            ("截图功能", self.demo_screenshot),
            ("搜索功能", self.demo_search_function),
            ("滚动功能", self.demo_scroll),
            ("快捷键", self.demo_hotkeys),
            ("群分析流程", self.demo_group_analysis),
        ]
        
        while True:
            print("\n请选择要演示的功能:")
            for i, (name, _) in enumerate(demos, 1):
                print(f"{i}. {name}")
            print("0. 退出")
            
            try:
                choice = int(input("\n请输入选项 (0-7): "))
                if choice == 0:
                    print("演示结束！")
                    break
                elif 1 <= choice <= len(demos):
                    demos[choice-1][1]()
                else:
                    print("无效选项，请重新输入")
            except ValueError:
                print("请输入数字")
                
        print("\n演示完成！")

def main():
    """主函数"""
    try:
        demo = WeChatWorkDemo()
        demo.run_demo()
    except KeyboardInterrupt:
        print("\n演示被用户中断")
    except Exception as e:
        print(f"\n演示出错: {e}")
        
    return 0

if __name__ == "__main__":
    sys.exit(main())