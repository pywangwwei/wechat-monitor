#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试企业微信启动和基本功能
"""

import subprocess
import time
import os
import sys

def test_wechat_launch():
    """测试企业微信启动"""
    print("测试企业微信启动...")
    
    # 企业微信路径
    wechat_path = "/Applications/企业微信.app/Contents/MacOS/企业微信"
    
    try:
        # 启动企业微信
        print(f"正在启动企业微信: {wechat_path}")
        process = subprocess.Popen([wechat_path])
        
        # 等待启动
        print("等待企业微信启动...")
        time.sleep(10)
        
        # 检查进程是否还在运行
        poll = process.poll()
        if poll is None:
            print("✓ 企业微信启动成功")
            process.terminate()
            time.sleep(2)
            print("✓ 企业微信已关闭")
            return True
        else:
            print(f"✗ 企业微信启动失败，退出码: {poll}")
            return False
            
    except Exception as e:
        print(f"✗ 启动企业微信时出错: {e}")
        return False

def test_pyautogui():
    """测试pyautogui功能"""
    print("\n测试pyautogui功能...")
    
    try:
        import pyautogui
        print(f"✓ 屏幕尺寸: {pyautogui.size()}")
        
        # 测试鼠标移动
        print("测试鼠标移动...")
        pyautogui.moveTo(100, 100, duration=0.5)
        time.sleep(1)
        pyautogui.moveTo(200, 200, duration=0.5)
        time.sleep(1)
        
        # 测试键盘输入
        print("测试键盘输入...")
        pyautogui.write("测试文本")
        time.sleep(1)
        
        print("✓ pyautogui功能正常")
        return True
        
    except Exception as e:
        print(f"✗ pyautogui测试失败: {e}")
        return False

def test_config():
    """测试配置文件"""
    print("\n测试配置文件...")
    
    config_path = os.path.expanduser("~/.hermes/enterprise-wechat/config.json")
    
    if os.path.exists(config_path):
        print(f"✓ 配置文件存在: {config_path}")
        try:
            import json
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                print(f"✓ 配置加载成功")
                print(f"  内部群数量: {len(config.get('internal_groups', []))}")
                print(f"  外部群数量: {len(config.get('external_groups', {}))}")
                return True
        except Exception as e:
            print(f"✗ 配置文件读取失败: {e}")
            return False
    else:
        print(f"✗ 配置文件不存在: {config_path}")
        return False

def main():
    """主函数"""
    print("企业微信自动化测试")
    print("=" * 50)
    
    results = []
    
    # 测试配置文件
    results.append(("配置文件", test_config()))
    
    # 测试pyautogui
    results.append(("pyautogui", test_pyautogui()))
    
    # 测试企业微信启动
    results.append(("企业微信启动", test_wechat_launch()))
    
    print("\n" + "=" * 50)
    print("测试结果:")
    
    all_passed = True
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{name}: {status}")
        if not result:
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("✓ 所有测试通过！可以开始自动化测试")
    else:
        print("✗ 部分测试失败，请检查问题")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)