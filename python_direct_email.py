#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用Python直接发送测试邮件
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import json

def send_direct_email():
    """直接发送邮件"""
    print("Python直接邮件发送测试")
    print("=" * 40)
    
    # 邮件配置
    config = {
        'smtp_server': 'smtp.exmail.qq.com',
        'smtp_port': 465,
        'sender_email': 'hermes@woqutech.com',
        'sender_password': 'WoquTech2024',
        'recipient': 'xianwei.wang@woqutech.com'
    }
    
    # 创建邮件
    msg = MIMEMultipart()
    msg['From'] = config['sender_email']
    msg['To'] = config['recipient']
    msg['Subject'] = f"Python直接测试邮件 - {__import__('datetime').datetime.now().strftime('%H%M%S')}"
    
    # 邮件内容
    body = """
这是使用Python直接发送的测试邮件。

发送时间: {time}
发送方式: Python SMTP
测试目的: 验证直接邮件发送

如果您收到此邮件，说明邮件系统完全正常。

---
这是自动发送的测试邮件，请勿回复。
""".format(time=__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    
    msg.attach(MIMEText(body, 'plain', 'utf-8'))
    
    try:
        print("1. 连接SMTP服务器...")
        server = smtplib.SMTP_SSL(config['smtp_server'], config['smtp_port'])
        print("   ✅ 连接成功")
        
        print("2. 登录邮箱...")
        server.login(config['sender_email'], config['sender_password'])
        print("   ✅ 登录成功")
        
        print("3. 发送邮件...")
        server.send_message(msg)
        server.quit()
        print("   ✅ 发送成功！")
        
        print("\n📧 邮件已直接发送！请立即检查邮箱：")
        print(f"   收件人: {config['recipient']}")
        print(f"   主题: {msg['Subject']}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ 发送失败: {e}")
        
        # 尝试不加密的方式
        try:
            print("\n尝试使用非加密方式...")
            server = smtplib.SMTP(config['smtp_server'], config['smtp_port'])
            server.starttls()
            server.login(config['sender_email'], config['sender_password'])
            server.send_message(msg)
            server.quit()
            print("   ✅ 非加密方式发送成功！")
            return True
        except Exception as e2:
            print(f"   ❌ 非加密方式也失败: {e2}")
            return False

if __name__ == "__main__":
    send_direct_email()