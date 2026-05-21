#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
直接发送测试邮件并立即验证
"""

import os
import subprocess
import time
from datetime import datetime

def send_test_email():
    """发送测试邮件"""
    print("企业微信群分析系统 - 直接邮件测试")
    print("=" * 50)
    
    # 生成唯一邮件ID
    email_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    subject = f"直接测试邮件_{email_id}"
    content = f"""
这是企业微信群分析系统的直接测试邮件。

邮件ID: {email_id}
发送时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
测试目的: 验证邮件系统是否正常工作

如果您收到此邮件，说明邮件系统工作正常。

---
这是自动发送的测试邮件，请勿回复。
"""
    
    print(f"1. 发送测试邮件...")
    print(f"   主题: {subject}")
    print(f"   时间: {datetime.now().strftime('%H:%M:%S')}")
    print()
    
    # 使用Python直接发送
    try:
        # 创建临时邮件文件
        temp_file = f"/tmp/test_email_{email_id}.txt"
        with open(temp_file, 'w') as f:
            f.write(f"Subject: {subject}\n")
            f.write("To: xianwei.wang@woqutech.com\n")
            f.write("Content-Type: text/plain; charset=utf-8\n")
            f.write("MIME-Version: 1.0\n")
            f.write("\n")
            f.write(content)
        
        # 发送邮件
        result = subprocess.run(['mail', '-s', subject, 'xianwei.wang@woqutech.com'], 
                              stdin=open(temp_file), capture_output=True, text=True)
        
        os.unlink(temp_file)
        
        if result.returncode == 0:
            print("✅ 邮件发送成功！")
            print(f"   系统返回: {result.stdout}")
        else:
            print(f"❌ 邮件发送失败")
            print(f"   错误信息: {result.stderr}")
            
        return result.returncode == 0
        
    except Exception as e:
        print(f"❌ 发送过程中出错: {e}")
        return False

def check_immediate_status():
    """立即检查邮件状态"""
    print("\n2. 立即检查邮件状态...")
    
    # 检查邮件队列
    try:
        result = subprocess.run(['mailq'], capture_output=True, text=True)
        if 'empty' in result.stdout.lower():
            print("   邮件队列: 空")
        else:
            print("   邮件队列内容:")
            print(result.stdout)
    except Exception as e:
        print(f"   无法检查队列: {e}")
    
    # 检查邮件日志
    try:
        log_files = [
            '/var/log/mail.log',
            '/var/log/mail.log.1',
            '/var/log/system.log',
            '/var/log/system.log.1'
        ]
        
        for log_file in log_files:
            if os.path.exists(log_file):
                print(f"\n   检查日志: {log_file}")
                try:
                    # 查找最近的邮件相关日志
                    result = subprocess.run(['grep', '-i', 'mail', log_file, '-A', '2', '-B', '2'], 
                                          capture_output=True, text=True)
                    if result.stdout:
                        print("   最近邮件日志:")
                        print(result.stdout[-500:])  # 只显示最后500字符
                except:
                    pass
    except Exception as e:
        print(f"   无法检查日志: {e}")

def provide_alternatives():
    """提供替代方案"""
    print("\n3. 如果仍然没有收到邮件，请尝试以下方法：")
    print()
    
    print("方法1: 使用系统邮件客户端")
    print("   - 打开 Mail 应用")
    print("   - 创建新邮件")
    print("   - 收件人: xianwei.wang@woqutech.com")
    print("   - 主题: 测试邮件")
    print("   - 内容: 请查收这封测试邮件")
    print()
    
    print("方法2: 复制简报内容手动发送")
    print("   # 复制最新简报")
    print("   cat ~/.hermes/enterprise-wechat/night_summary_20260505.txt | pbcopy")
    print("   # 然后粘贴到邮件中发送")
    print()
    
    print("方法3: 检查邮件设置")
    print("   - 确认邮箱地址正确")
    print("   - 检查网络连接")
    print("   - 确认没有邮件过滤规则")

def main():
    # 发送测试邮件
    success = send_test_email()
    
    # 立即检查状态
    check_immediate_status()
    
    # 提供替代方案
    provide_alternatives()
    
    print("\n" + "=" * 50)
    if success:
        print("✅ 测试邮件已发送，请立即检查邮箱！")
    else:
        print("❌ 邮件发送失败，请尝试其他方法")
    print("=" * 50)

if __name__ == "__main__":
    main()