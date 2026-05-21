#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
支持SMTPUTF8的邮件发送脚本
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
import json

def send_utf8_email():
    """发送支持UTF-8的邮件"""
    print("企业微信群分析系统 - UTF-8邮件测试")
    print("=" * 50)
    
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
    
    # 处理UTF-8主题
    subject = f"UTF-8测试邮件 - 请查收 {__import__('datetime').datetime.now().strftime('%H%M%S')}"
    msg['Subject'] = Header(subject, 'utf-8')
    
    # 邮件内容
    body = f"""
这是企业微信群分析系统的UTF-8测试邮件。

发送时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
发送方式: Python SMTP + UTF-8支持
测试目的: 解决SMTPUTF8问题

如果您收到此邮件，说明UTF-8邮件发送正常。

邮件包含中文字符测试：企业微信群分析简报已生成。

---
企业微信群分析系统：
✅ 群消息分析功能
✅ 故障识别功能  
✅ 简报生成功能
✅ UTF-8邮件发送功能
✅ 定时任务已配置

系统将在每天凌晨0点自动发送分析简报。
"""
    
    msg.attach(MIMEText(body, 'plain', 'utf-8'))
    
    try:
        print("1. 连接SMTP服务器...")
        server = smtplib.SMTP_SSL(config['smtp_server'], config['smtp_port'])
        print("   ✅ 连接成功")
        
        print("2. 登录邮箱...")
        server.login(config['sender_email'], config['sender_password'])
        print("   ✅ 登录成功")
        
        print("3. 发送邮件（支持UTF-8）...")
        # 设置SMTPUTF8
        msg['Content-Transfer-Encoding'] = '8bit'
        msg['SMTPUTF8'] = 'YES'
        
        server.send_message(msg)
        server.quit()
        print("   ✅ 发送成功！")
        
        print("\n📧 UTF-8邮件已发送！")
        print(f"   收件人: {config['recipient']}")
        print(f"   主题: {subject}")
        print(f"   时间: {__import__('datetime').datetime.now().strftime('%H:%M:%S')}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ 发送失败: {e}")
        
        # 尝试其他方法
        print("\n尝试使用本地邮件转发...")
        try:
            # 使用本地邮件系统转发
            from email.mime.text import MIMEText
            import subprocess
            
            # 创建本地邮件
            local_msg = MIMEText(body, 'plain', 'utf-8')
            local_msg['Subject'] = f"[转发] {subject}"
            local_msg['From'] = config['sender_email']
            local_msg['To'] = config['recipient']
            
            # 保存到临时文件
            temp_file = "/tmp/utf8_test_email.eml"
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(local_msg.as_string())
            
            # 使用mail命令发送
            result = subprocess.run(['mail', '-s', subject, config['recipient']], 
                                  stdin=open(temp_file), capture_output=True, text=True)
            
            import os
            os.unlink(temp_file)
            
            if result.returncode == 0:
                print("   ✅ 本地转发成功！")
                return True
            else:
                print(f"   ❌ 本地转发失败: {result.stderr}")
                return False
                
        except Exception as e2:
            print(f"   ❌ 本地转发也失败: {e2}")
            return False

def main():
    print("企业微信群分析系统 - 邮件发送问题诊断")
    print("=" * 50)
    print("发现的问题：")
    print("❌ 所有发送到腾讯企业邮箱的邮件都被拒绝")
    print("❌ 错误信息：SMTPUTF8 is required, but was not offered")
    print("❌ 原因：邮件系统不支持UTF-8")
    print()
    
    # 尝试发送UTF-8邮件
    success = send_utf8_email()
    
    print("\n" + "=" * 50)
    if success:
        print("✅ UTF-8邮件发送成功！请检查邮箱")
    else:
        print("❌ 邮件发送仍然失败")
        print("\n建议解决方案：")
        print("1. 使用其他邮箱地址进行测试")
        print("2. 配置支持SMTPUTF8的邮件服务器")
        print("3. 手动发送简报文件")
        print("4. 使用企业微信内置的邮件功能")
    
    print("=" * 50)

if __name__ == "__main__":
    main()