#!/usr/bin/env python3
"""
企业微信群消息采集器 v2 - 屏幕截图+OCR方案
策略：通过企业微信搜索功能，按预配置的群列表依次搜索并截取聊天内容
"""

import subprocess
import tempfile
import os
import json
import time
import re
import sys
from datetime import datetime
from pathlib import Path

# ============ 配置 ============
WX_WIN_X = 213
WX_WIN_Y = 141
WX_WIN_W = 1326
WX_WIN_H = 703

# 搜索框位置（相对窗口）
SEARCH_X = 50
SEARCH_Y = 40

# 搜索结果第一条的点击位置（相对窗口）
RESULT_FIRST_X = 50
RESULT_FIRST_Y = 100

# 聊天内容区域（相对窗口）
CHAT_X = 300
CHAT_Y = 80
CHAT_W = 1026
CHAT_H = 550

# 输入框清除按键
CLEAR_SCRIPT = '''
tell application "System Events"
    tell process "企业微信"
        set frontmost to true
    end tell
end tell
'''

OUTPUT_DIR = os.path.expanduser("~/.hermes/enterprise-wechat/data")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 群列表配置（按类别分组）
# 用户需要维护这个列表
GROUP_CONFIG = {
    "internal": [],        # 内部群（自动填充）
    "external": {}         # 外部客户群 {显示名: 搜索关键词}
}


def bring_to_front():
    """把企业微信窗口置前"""
    subprocess.run(['osascript', '-e', CLEAR_SCRIPT], capture_output=True, timeout=10)
    time.sleep(0.5)


def click(wx, wy):
    """点击窗口内相对坐标"""
    subprocess.run(['cliclick', 'c', f'{WX_WIN_X+wx},{WX_WIN_Y+wy}'], capture_output=True)
    time.sleep(0.8)


def type_text(text):
    """输入文本（一次输入，避免中文输入法问题）"""
    # 用AppleScript来输入
    script = f'''
    tell application "System Events"
        tell process "企业微信"
            set frontmost to true
        end tell
        keystroke "{text}"
    end tell
    '''
    subprocess.run(['osascript', '-e', script], capture_output=True, timeout=10)
    time.sleep(1)


def clear_search():
    """清空搜索框"""
    # cmd+A 全选，然后删除
    subprocess.run(['cliclick', 'kd:cmd', 'a', 'ku:cmd'], capture_output=True)
    time.sleep(0.3)
    subprocess.run(['cliclick', 'kp:delete'], capture_output=True)
    time.sleep(0.3)


def search_group(keyword):
    """搜索群并进入"""
    bring_to_front()
    
    # 点击搜索框
    click(SEARCH_X, SEARCH_Y)
    
    # 清空
    clear_search()
    time.sleep(0.5)
    
    # 输入关键词
    type_text(keyword)
    time.sleep(1.5)
    
    # 点击搜索结果第一条
    click(RESULT_FIRST_X, RESULT_FIRST_Y)
    time.sleep(1.5)


def capture_chat_area():
    """截取聊天区域并OCR"""
    region = (WX_WIN_X + CHAT_X, WX_WIN_Y + CHAT_Y, CHAT_W, CHAT_H)
    f = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
    f.close()
    
    subprocess.run(['screencapture', '-x', '-R', f'{region[0]},{region[1]},{region[2]},{region[3]}', f.name],
                  capture_output=True, timeout=30)
    
    result = subprocess.run(
        ['tesseract', f.name, 'stdout', '-l', 'chi_sim+eng', '--psm', '6'],
        capture_output=True, text=True, timeout=30
    )
    
    os.unlink(f.name)
    return result.stdout.strip()


def capture_chat_title():
    """截取聊天标题区域获取群名"""
    region = (WX_WIN_X + CHAT_X, WX_WIN_Y, CHAT_W, 45)
    f = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
    f.close()
    
    subprocess.run(['screencapture', '-x', '-R', f'{region[0]},{region[1]},{region[2]},{region[3]}', f.name],
                  capture_output=True, timeout=30)
    
    result = subprocess.run(
        ['tesseract', f.name, 'stdout', '-l', 'chi_sim+eng', '--psm', '6'],
        capture_output=True, text=True, timeout=30
    )
    
    os.unlink(f.name)
    return result.stdout.strip()


def extract_messages_from_ocr(text):
    """从OCR文本中提取消息"""
    lines = text.split('\n')
    messages = []
    current_speaker = None
    current_text = ""
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # 判断是否为新消息（有发言人: 格式）
        speaker_match = re.match(r'^(.{1,8}?)[：:]\s*(.+)$', line)
        if speaker_match:
            if current_speaker and current_text:
                messages.append({
                    'speaker': current_speaker.strip(),
                    'text': current_text.strip()
                })
            current_speaker = speaker_match.group(1).strip()
            current_text = speaker_match.group(2)
        elif current_speaker:
            current_text += ' ' + line
        else:
            # 无发言人，尝试作为独立消息
            messages.append({'speaker': None, 'text': line})
    
    # 最后一条
    if current_speaker and current_text:
        messages.append({
            'speaker': current_speaker.strip(),
            'text': current_text.strip()
        })
    
    return messages


def detect_faults(messages):
    """检测故障/问题"""
    fault_keywords = [
        '故障', '异常', '报错', '错误', '无法', '不能', '宕机',
        '崩溃', '挂起', '慢', '延迟', '超时', '连接不上',
        '失败', '告警', '警告', '紧急', '中断', '丢失',
        '数据不一致', '恢复', '修复', '排查', '解决',
        '帮忙看看', '帮看看', '什么情况', '出问题了'
    ]
    
    faults = []
    for msg in messages:
        text = msg.get('text', '')
        for kw in fault_keywords:
            if kw in text:
                faults.append({
                    'speaker': msg.get('speaker'),
                    'text': text[:100],
                    'keyword': kw
                })
                break
    
    return faults


def analyze_single_group(raw_text, group_keyword):
    """分析单个群的聊天内容"""
    messages = extract_messages_from_ocr(raw_text)
    faults = detect_faults(messages)
    speakers = list(set(m.get('speaker') for m in messages if m.get('speaker')))
    
    return {
        'keyword': group_keyword,
        'messages_count': len(messages),
        'has_fault': len(faults) > 0,
        'faults': faults,
        'fault_count': len(faults),
        'speakers': speakers,
        'speaker_count': len(speakers),
        'ocr_raw': raw_text[:300]  # 保存摘要
    }


def run_analysis(group_list):
    """执行全部分析"""
    all_results = {}
    total = len(group_list)
    
    print(f"📋 共 {total} 个群需要分析")
    
    for i, keyword in enumerate(group_list):
        print(f"\n[{i+1}/{total}] 🔍 搜索: \"{keyword}\"")
        
        try:
            search_group(keyword)
            time.sleep(1)
            
            # 先截标题验证是否进了正确的群
            title = capture_chat_title()
            print(f"   群名: {title[:30]}")
            
            # 截取聊天内容
            chat_text = capture_chat_area()
            analysis = analyze_single_group(chat_text, keyword)
            
            all_results[keyword] = analysis
            
            if analysis['has_fault']:
                print(f"   ⚠️ {analysis['fault_count']}个问题, {analysis['messages_count']}条消息, {analysis['speaker_count']}人发言")
                for f in analysis['faults'][:2]:
                    print(f"     - [{f['keyword']}] {f['text'][:40]}")
            else:
                print(f"   ✅ {analysis['messages_count']}条消息, {analysis['speaker_count']}人发言")
        
        except Exception as e:
            print(f"   ❌ 失败: {e}")
            all_results[keyword] = {
                'keyword': keyword,
                'error': str(e)
            }
    
    return all_results


def generate_report(all_results):
    """生成汇总报告"""
    fault_groups = {k: v for k, v in all_results.items() 
                   if isinstance(v, dict) and v.get('has_fault')}
    normal_groups = {k: v for k, v in all_results.items() 
                    if isinstance(v, dict) and not v.get('has_fault') and 'error' not in v}
    error_groups = {k: v for k, v in all_results.items() 
                   if isinstance(v, dict) and 'error' in v}
    
    # 按故障数排序
    sorted_faults = sorted(fault_groups.items(), 
                          key=lambda x: x[1].get('fault_count', 0), reverse=True)
    
    report = []
    report.append(f"企业微信群消息分析报告")
    report.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append("=" * 50)
    report.append(f"总群数: {len(all_results)}")
    report.append(f"有故障群: {len(fault_groups)}")
    report.append(f"正常群: {len(normal_groups)}")
    report.append("")
    
    if fault_groups:
        report.append("⚠️ 故障群列表（按问题数排序）:")
        report.append("-" * 40)
        for group, info in sorted_faults:
            report.append(f"\n📌 {group}")
            report.append(f"   消息: {info['messages_count']}条 | 发言: {info['speaker_count']}人")
            for f in info['faults'][:5]:
                report.append(f"   • [{f['keyword']}] {f['speaker']}: {f['text'][:60]}")
            if len(info['faults']) > 5:
                report.append(f"   ... 还有 {len(info['faults'])-5} 个问题")
    
    if error_groups:
        report.append(f"\n❌ 采集失败的群: {len(error_groups)}")
        for k, v in error_groups.items():
            report.append(f"   {k}: {v.get('error', '未知错误')}")
    
    report.append("\n" + "=" * 50)
    report.append("报告结束")
    
    return '\n'.join(report)


def send_email(report_text):
    """发送邮件报告"""
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    
    sender = "xianwei.wang@woqutech.com"
    password = "EpsrZcGCdRUDiduc"
    recipients = ["xianwei.wang@woqutech.com"]
    
    msg = MIMEMultipart('alternative')
    msg['Subject'] = f"企业微信群消息日报 - {datetime.now().strftime('%Y-%m-%d')}"
    msg['From'] = sender
    msg['To'] = ', '.join(recipients)
    
    # 纯文本版本
    msg.attach(MIMEText(report_text, 'plain', 'utf-8'))
    
    # HTML版本
    html_body = report_text.replace('\n', '<br>\n')
    msg.attach(MIMEText(f"<pre>{html_body}</pre>", 'html', 'utf-8'))
    
    try:
        server = smtplib.SMTP_SSL('smtp.exmail.qq.com', 465, timeout=30)
        server.login(sender, password)
        server.sendmail(sender, recipients, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f"邮件发送失败: {e}")
        return False


def main():
    """主入口"""
    print("=" * 50)
    print("🔍 企业微信群消息采集器 v2")
    print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    
    # 加载群列表
    config_path = os.path.expanduser("~/.hermes/enterprise-wechat/config.json")
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        ext_groups = list(config.get('external_groups', {}).keys())
        int_groups = config.get('internal_groups', [])
        all_groups = ext_groups + int_groups
    else:
        print("⚠️ 没有配置文件，请创建 ~/.hermes/enterprise-wechat/config.json")
        print("格式: {\"external_groups\": {\"显示名\": \"搜索词\"}, \"internal_groups\": [\"群名\"]}")
        return
    
    print(f"待分析群: {len(all_groups)} 个")
    print(f"  外部群: {len(ext_groups)}")
    print(f"  内部群: {len(int_groups)}")
    
    # 执行分析
    results = run_analysis(all_groups)
    
    # 生成报告
    report = generate_report(results)
    print(f"\n{'='*50}")
    print(report)
    
    # 保存到文件
    report_path = os.path.join(OUTPUT_DIR, f"daily_report_{datetime.now().strftime('%Y%m%d')}.txt")
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    print(f"\n📄 报告已保存: {report_path}")
    
    # 发送邮件
    print("\n📧 正在发送邮件...")
    if send_email(report):
        print("✅ 邮件已发送到 xianwei.wang@woqutech.com")
    else:
        print("❌ 邮件发送失败")
    
    return results


if __name__ == "__main__":
    main()
