#!/usr/bin/env python3
"""
企业微信批量群消息采集器 v3
策略：
  1. 一次性滚动截取左侧群列表，识别所有群名
  2. 逐个群点击 → 截图聊天区 → OCR分析
  3. 每10个群存一次中间结果，防崩溃
运行方式：
  python3 wechat_screen_capture_v3.py
  python3 wechat_screen_capture_v3.py --dry-run  # 只识别群名，不分析消息
"""

import subprocess
import tempfile
import os
import json
import time
import re
import sys
import signal
from datetime import datetime
from pathlib import Path

# ============ 配置 ============
WX_X, WX_Y, WX_W, WX_H = 213, 141, 1326, 703

# 企业微信左侧列表区域
LIST_X, LIST_Y, LIST_W, LIST_H = 0, 100, 300, 580

# 聊天内容区域
CHAT_X, CHAT_Y, CHAT_W, CHAT_H = 310, 80, 1000, 540

DATA_DIR = os.path.expanduser("~/.hermes/enterprise-wechat/data")
os.makedirs(DATA_DIR, exist_ok=True)


def bring_front():
    subprocess.run(['osascript', '-e',
        'tell app "System Events" to tell proc "企业微信" to set frontmost to true'],
        capture_output=True, timeout=15)
    time.sleep(0.3)


def click_abs(x, y):
    subprocess.run(['cliclick', 'c', f'{x},{y}'], capture_output=True)
    time.sleep(0.5)


def screenshot(region, path=None):
    if not path:
        f = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
        path = f.name
        f.close()
    subprocess.run(['screencapture', '-x', '-R',
        f'{region[0]},{region[1]},{region[2]},{region[3]}', path],
        capture_output=True, timeout=30)
    return path


def ocr(path):
    r = subprocess.run(['tesseract', path, 'stdout', '-l', 'chi_sim+eng', '--psm', '6'],
        capture_output=True, text=True, timeout=30)
    return r.stdout.strip()


def scroll_down_list():
    """滚动左侧列表（模拟鼠标滚轮）"""
    x, y = WX_X + 150, WX_Y + 500
    subprocess.run(['cliclick', 'kp:page-down'], capture_output=True)
    time.sleep(0.8)


def scroll_up_list():
    subprocess.run(['cliclick', 'kp:page-up'], capture_output=True)
    time.sleep(0.8)


def scan_group_list():
    """滚动截取整个左侧列表，识别所有群名称"""
    bring_front()
    
    # 先回到顶部
    click_abs(WX_X + 150, WX_Y + 120)
    time.sleep(0.3)
    
    all_lines = set()
    
    print("扫描左侧列表（滚动5次）...")
    for i in range(6):
        region = (WX_X + LIST_X, WX_Y + LIST_Y, LIST_W, LIST_H)
        path = screenshot(region)
        text = ocr(path)
        os.unlink(path)
        
        # 提取行
        for line in text.split('\n'):
            line = line.strip()
            if len(line) >= 2 and not re.match(r'^[\d\s\-:\.]+$', line):
                all_lines.add(line)
        
        if i < 5:
            scroll_down_list()
    
    # 过滤掉非群聊的常见干扰词
    ignore = {'搜索', '通讯录', '消息', '工作台', '文档', '日程', '收藏',
              '微盘', '会议', '直播', '邮件', '公告', '审批', '打卡', '汇报',
              '设置', '帮助', '反馈', '新的朋友', '群聊', '标签', '企业',
              '外部联系人', '我的客户', '客户群', '同事', '部门'}
    
    groups = [g for g in all_lines if not any(kw in g for kw in ignore)]
    
    # 回到顶部
    for _ in range(5):
        scroll_up_list()
    
    return groups


def analyze_chat(text):
    """分析聊天文本中的故障"""
    keywords = ['故障', '异常', '报错', '错误', '无法', '不能', '宕机',
                '崩溃', '挂起', '慢', '延迟', '超时', '连接不上', '失败',
                '告警', '警告', '紧急', '中断', '丢失', '恢复', '修复',
                '排查', '解决', '帮忙看看', '帮看看', '什么情况', '出问题了']
    
    msgs = []
    cur_speaker = None
    cur_text = ""
    
    for line in text.split('\n'):
        line = line.strip()
        if not line:
            continue
        m = re.match(r'^(.{1,10}?)[：:]\s*(.+)$', line)
        if m:
            if cur_speaker and cur_text:
                msgs.append({'s': cur_speaker, 't': cur_text})
            cur_speaker = m.group(1).strip()
            cur_text = m.group(2)
        elif cur_speaker:
            cur_text += ' ' + line
        else:
            msgs.append({'s': None, 't': line})
    
    if cur_speaker and cur_text:
        msgs.append({'s': cur_speaker, 't': cur_text})
    
    faults = []
    for m in msgs:
        for kw in keywords:
            if kw in m.get('t', ''):
                faults.append({'kw': kw, 'speaker': m.get('s'), 'text': m['t'][:80]})
                break
    
    speakers = list(set(m['s'] for m in msgs if m.get('s')))
    
    return {
        'total_msgs': len(msgs),
        'faults': faults,
        'fault_count': len(faults),
        'has_fault': len(faults) > 0,
        'speakers': speakers,
        'speaker_count': len(speakers)
    }


def analyze_groups(groups, start_from=0, max_groups=None):
    """逐个分析群"""
    if max_groups:
        groups = groups[start_from:start_from+max_groups]
    else:
        groups = groups[start_from:]
    
    results = {}
    total = len(groups)
    batch_size = 10
    
    print(f"\n开始分析 {total} 个群...")
    print(f"按 Ctrl+C 可中断，已分析的结果会保存\n")
    
    try:
        for i, group in enumerate(groups):
            if i >= total:
                break
            
            pct = f"[{start_from+i+1}/{start_from+total}]"
            print(f"{pct} 📱 {group[:25]}...", end=' ', flush=True)
            
            # 点击左侧列表中的这个群
            # 每个群大约占35px高度，从列表顶部开始点击
            # 但群位置不精确，先尝试用关键词搜索定位
            
            # 简单方法：直接点击左侧列表固定位置
            # 更精确：用搜索
            click_abs(WX_X + 50, WX_Y + 100)
            time.sleep(0.3)
            
            # 用搜索定位这个群
            click_abs(WX_X + 50, WX_Y + 40)
            time.sleep(0.3)
            subprocess.run(['cliclick', 'kd:cmd', 'a', 'ku:cmd'], capture_output=True)
            time.sleep(0.2)
            subprocess.run(['cliclick', 'kp:delete'], capture_output=True)
            time.sleep(0.3)
            subprocess.run(['cliclick', 't:' + group[:6]], capture_output=True)
            time.sleep(1.5)
            click_abs(WX_X + 50, WX_Y + 100)
            time.sleep(1.5)
            
            # 截聊天区
            chat_path = screenshot((WX_X + CHAT_X, WX_Y + CHAT_Y, CHAT_W, CHAT_H))
            ocr_text = ocr(chat_path)
            os.unlink(chat_path)
            
            analysis = analyze_chat(ocr_text)
            analysis['name'] = group
            analysis['ocr_preview'] = ocr_text[:150]
            results[group] = analysis
            
            if analysis['has_fault']:
                print(f"⚠️ {analysis['fault_count']}问题/{analysis['total_msgs']}条/{analysis['speaker_count']}人")
            else:
                print(f"✅ {analysis['total_msgs']}条/{analysis['speaker_count']}人")
            
            # 每10个群保存一次中间结果
            if (i + 1) % batch_size == 0:
                _save_checkpoint(results, start_from + i + 1)
    
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断，保存已分析的结果...")
    
    _save_checkpoint(results, start_from + len(results))
    return results


def _save_checkpoint(results, count):
    path = os.path.join(DATA_DIR, f"checkpoint_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{count}.json")
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"  💾 已保存 {count} 个群的结果 → {path}")


def generate_report(all_results):
    """生成邮件报告"""
    fault_groups = {k: v for k, v in all_results.items() if v.get('has_fault')}
    normal = {k: v for k, v in all_results.items() if not v.get('has_fault')}
    
    sorted_faults = sorted(fault_groups.items(), key=lambda x: x[1]['fault_count'], reverse=True)
    
    lines = []
    lines.append(f"企业微信群消息日报")
    lines.append(f"日期: {datetime.now().strftime('%Y-%m-%d')}")
    lines.append(f"时间: {datetime.now().strftime('%H:%M:%S')}")
    lines.append("=" * 50)
    lines.append(f"总分析群数: {len(all_results)}")
    lines.append(f"  有故障/问题: {len(fault_groups)} 个群")
    lines.append(f"  无问题: {len(normal)} 个群")
    lines.append("")
    
    if fault_groups:
        lines.append("⚠️ 问题群汇总:")
        lines.append("-" * 40)
        for g, info in sorted_faults:
            lines.append(f"\n📌 {g}")
            lines.append(f"   消息{info['total_msgs']}条 | 发言{info['speaker_count']}人 | 问题{info['fault_count']}个")
            for f in info['faults'][:5]:
                speaker = f['speaker'] or '系统'
                lines.append(f"   • {speaker}: {f['text'][:60]}")
            if len(info['faults']) > 5:
                lines.append(f"   ... 还有{len(info['faults'])-5}个问题")
    
    lines.append("")
    lines.append("✅ 正常群:")
    for g in sorted(normal.keys())[:10]:
        lines.append(f"   {g[:30]} - {normal[g]['total_msgs']}条消息")
    if len(normal) > 10:
        lines.append(f"   ... 还有{len(normal)-10}个群")
    
    lines.append("")
    lines.append("=" * 50)
    lines.append("报告结束 — 企业微信群消息日报")
    
    return '\n'.join(lines)


def send_email(report):
    """发送邮件"""
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    
    sender = "xianwei.wang@woqutech.com"
    pwd = "EpsrZcGCdRUDiduc"
    
    msg = MIMEMultipart('alternative')
    msg['Subject'] = f"企业微信群消息日报 - {datetime.now().strftime('%Y-%m-%d')}"
    msg['From'] = sender
    msg['To'] = sender
    msg.attach(MIMEText(report, 'plain', 'utf-8'))
    msg.attach(MIMEText(f"<pre>{report}</pre>", 'html', 'utf-8'))
    
    try:
        s = smtplib.SMTP_SSL('smtp.exmail.qq.com', 465, timeout=30)
        s.login(sender, pwd)
        s.sendmail(sender, [sender], msg.as_string())
        s.quit()
        return True
    except Exception as e:
        print(f"邮件失败: {e}")
        return False


def main():
    print("=" * 50)
    print("企业微信批量群消息采集器")
    print(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    print("=" * 50)
    print()
    
    # 检查是否有checkpoint可恢复
    checkpoints = sorted(Path(DATA_DIR).glob("checkpoint_*.json"))
    
    dry_run = '--dry-run' in sys.argv
    
    if dry_run:
        print("🔍 干跑模式：只扫描群列表，不分析消息")
        groups = scan_group_list()
        print(f"\n识别到 {len(groups)} 个群/联系人:")
        for g in groups:
            print(f"  {g}")
        return
    
    # 扫描群列表
    print("📋 扫描群列表...")
    groups = scan_group_list()
    print(f"识别到 {len(groups)} 个群")
    
    if len(groups) > 50:
        print(f"\n⚠️ 群较多({len(groups)}个)，预计需{len(groups)*6//60}分钟")
        print("是否继续？按Ctrl+C取消")
        time.sleep(2)
    
    # 逐个分析
    results = analyze_groups(groups)
    
    # 生成报告
    report = generate_report(results)
    
    # 保存报告
    report_path = os.path.join(DATA_DIR, f"report_{datetime.now().strftime('%Y%m%d')}.txt")
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n📄 报告: {report_path}")
    print("\n" + report[:500])
    
    print("\n📧 发送邮件...")
    if send_email(report):
        print("✅ 邮件已发送")
    else:
        print("❌ 邮件发送失败")


if __name__ == "__main__":
    main()
