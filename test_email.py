#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试邮件发送功能
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import json

def test_email_sending():
    """测试邮件发送"""
    config_path = os.path.expanduser("~/.hermes/enterprise-wechat/email_config.json")
    
    # 加载配置
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        print(f"邮件配置加载成功:")
        print(f"  发件人: {config['sender_email']}")
        print(f"  SMTP服务器: {config['smtp_server']}")
        print(f"  端口: {config['smtp_port']}")
        print()
    except Exception as e:
        print(f"邮件配置加载失败: {e}")
        return False
    
    # 测试邮件内容
    test_subject = "企业微信群分析系统 - 邮件测试"
    test_content = """
企业微信群分析系统 - 邮件测试

测试时间: 2026-05-05 13:45:00

这是一封测试邮件，用于验证邮件发送功能是否正常。

如果收到此邮件，说明邮件配置正确。

系统功能:
1. 自动分析企业微信群消息
2. 识别故障信息
3. 生成分析简报
4. 自动发送邮件通知

测试完成。
"""
    
    # 创建邮件
    msg = MIMEMultipart()
    msg['From'] = config['sender_email']
    msg['To'] = "xianwei.wang@woqutech.com"
    msg['Subject'] = test_subject
    
    # 添加正文
    msg.attach(MIMEText(test_content, 'plain', 'utf-8'))
    
    # 尝试发送
    try:
        print("正在连接SMTP服务器...")
        server = smtplib.SMTP_SSL(config['smtp_server'], config['smtp_port'])
        print("SMTP连接成功")
        
        print("正在登录...")
        server.login(config['sender_email'], config['sender_password'])
        print("登录成功")
        
        print("正在发送邮件...")
        server.send_message(msg)
        server.quit()
        
        print("✅ 邮件发送成功！")
        return True
        
    except Exception as e:
        print(f"❌ 邮件发送失败: {e}")
        print(f"错误类型: {type(e).__name__}")
        
        # 尝试不同的发送方式
        print("\n尝试使用系统mail命令...")
        try:
            import subprocess
            temp_file = "/tmp/test_email.txt"
            with open(temp_file, 'w') as f:
                f.write(f"Subject: {test_subject}\n")
                f.write(f"To: xianwei.wang@woqutech.com\n")
                f.write("Content-Type: text/plain; charset=utf-8\n")
                f.write("MIME-Version: 1.0\n")
                f.write("\n")
                f.write(test_content)
            
            subprocess.run(['mail', '-s', test_subject, 'xianwei.wang@woqutech.com'], 
                         stdin=open(temp_file), check=True)
            
            os.unlink(temp_file)
            print("✅ 系统mail命令发送成功！")
            return True
            
        except Exception as e2:
            print(f"❌ 系统mail命令也失败: {e2}")
            return False

def check_mail_queue():
    """检查邮件队列"""
    print("\n检查邮件队列状态...")
    
    # 检查sendmail队列
    try:
        result = os.system('mailq > /tmp/mailq_output.txt 2>&1')
        with open('/tmp/mailq_output.txt', 'r') as f:
            content = f.read()
            if content.strip() and 'empty' not in content.lower():
                print("邮件队列内容:")
                print(content)
            else:
                print("邮件队列为空")
    except Exception as e:
        print(f"无法检查邮件队列: {e}")

def main():
    print("企业微信群分析系统 - 邮件发送测试")
    print("=" * 50)
    
    # 测试邮件发送
    success = test_email_sending()
    
    # 检查邮件队列
    check_mail_queue()
    
    # 提供手动发送选项
    print("\n" + "=" * 50)
    print("手动发送选项:")
    print("=" * 50)
    
    print("1. 如果自动发送失败，可以使用以下方法:")
    print("   a) 复制邮件内容到剪贴板:")
    print("      cat ~/.hermes/enterprise-wechat/night_summary_20260505.txt | pbcopy")
    print("   b) 使用邮件客户端发送")
    print("   c) 使用其他邮箱服务")
    
    print("\n2. 检查邮箱设置:")
    print("   - 确认邮箱地址正确: xianwei.wang@woqutech.com")
    print("   - 检查垃圾邮件文件夹")
    print("   - 确认邮箱接收设置")
    
    print("\n3. 查看发送记录:")
    print("   ls -la ~/.hermes/enterprise-wechat/send_log_*.txt")
    
    if success:
        print("\n✅ 邮件发送测试成功！")
    else:
        print("\n❌ 邮件发送测试失败，请检查配置")

if __name__ == "__main__":
    main()