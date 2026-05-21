#!/usr/bin/env python3
"""
企业微信活跃群消息采集器 v4
策略：
  1. 截取左侧群列表，OCR识别所有群名
  2. 只分析当天有消息的群（列表顶部的活跃群）
  3. 兼容VIP群、置顶群的关键词识别
  4. 生成日报并发送邮件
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
WX_X, WX_Y, WX_W, WX_H = 213, 141, 1326, 703

# 搜索框
SEARCH_X, SEARCH_Y = 60, 40

# 聊天内容区域
CHAT_X, CHAT_Y, CHAT_W, CHAT_H = 310, 80, 1000, 540

DATA_DIR = os.path.expanduser("~/.hermes/enterprise-wechat/data")
os.makedirs(DATA_DIR, exist_ok=True)

# 重点群关键词（用户关注的群名包含这些词）
VIP_KEYWORDS = ['VIP', 'vip', '置顶', '重点', '重要']


def bring_front():
    subprocess.run(['osascript', '-e',
        'tell app "System Events" to tell proc "企业微信" to set frontmost to true'],
        capture_output=True, timeout=15)


def click_abs(x, y):
    subprocess.run(['cliclick', 'c', f'{x},{y}'], capture_output=True)
    time.sleep(0.3)


def type_text(text):
    subprocess.run(['cliclick', 't:' + text], capture_output=True)
    time.sleep(1)


def screenshot_region(x, y, w, h, path=None):
    if not path:
        f = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
        path = f.name
        f.close()
    subprocess.run(['screencapture', '-x', '-R', f'{x},{y},{w},{h}', path],
                  capture_output=True, timeout=30)
    return path


def ocr_image(path):
    r = subprocess.run(['tesseract', path, 'stdout', '-l', 'chi_sim+eng', '--psm', '6'],
        capture_output=True, text=True, timeout=30)
    return r.stdout.strip()


def scroll_down():
    subprocess.run(['cliclick', 'kp:page-down'], capture_output=True)
    time.sleep(0.5)


def search_group(keyword):
    """搜索群并进入聊天界面"""
    bring_front()
    click_abs(WX_X + SEARCH_X, WX_Y + SEARCH_Y)
    time.sleep(0.3)
    # 清空
    subprocess.run(['cliclick', 'kd:cmd', 'a', 'ku:cmd'], capture_output=True)
    time.sleep(0.2)
    subprocess.run(['cliclick', 'kp:delete'], capture_output=True)
    time.sleep(0.3)
    # 输入关键词
    type_text(keyword)
    time.sleep(1.5)
    # 点击第一个结果
    click_abs(WX_X + 50, WX_Y + 120)
    time.sleep(1)


def capture_chat_text():
    """截取聊天区域并OCR"""
    path = screenshot_region(WX_X + CHAT_X, WX_Y + CHAT_Y, CHAT_W, CHAT_H)
    text = ocr_image(path)
    os.unlink(path)
    return text


def scan_active_groups():
    """扫描左侧列表顶部活跃群（前30个可见的条目）"""
    bring_front()
    
    # 截取左侧列表可见区域（顶部，活跃群一般在最上面）
    path = screenshot_region(WX_X, WX_Y + 80, 300, 600)
    text = ocr_image(path)
    os.unlink(path)
    
    lines = [l.strip() for l in text.split('\n') if len(l.strip()) >= 2]
    
    # 过滤干扰词
    ignore = {'搜索', '通讯录', '消息', '工作台', '文档', '日程', '收藏',
              '微盘', '会议', '直播', '邮件', '公告', '审批', '打卡', '汇报',
              '设置', '帮助', '反馈', '新的朋友', '群聊', '标签', '企业'}
    
    groups = []
    for line in lines:
        if any(kw in line for kw in ignore):
            continue
        if re.match(r'^[\d\s\-:\.]+$', line):
            continue
        groups.append(line)
    
    return groups


def analyze_chat_text(text, group_name=""):
    """分析聊天文本，检测故障"""
    keywords = ['故障', '异常', '报错', '错误', '无法', '不能', '宕机',
                '崩溃', '挂起', '慢', '延迟', '超时', '连接不上', '失败',
                '告警', '警告', '紧急', '中断', '丢失', '恢复', '修复',
                '排查', '解决', '帮忙看看', '帮看看', '什么情况', '出问题了',
                '挂', '连不上', '访问不了', '打不开', '卡顿']
    
    msgs = []
    cur = None
    cur_t = ""
    
    for line in text.split('\n'):
        line = line.strip()
        if not line:
            continue
        m = re.match(r'^(.{1,10}?)[：:]\s*(.+)$', line)
        if m:
            if cur and cur_t:
                msgs.append({'s': cur, 't': cur_t})
            cur = m.group(1).strip()
            cur_t = m.group(2)
        elif cur:
            cur_t += ' ' + line
        else:
            msgs.append({'s': None, 't': line})
    if cur and cur_t:
        msgs.append({'s': cur, 't': cur_t})
    
    faults = []
    for m in msgs:
        t = m.get('t', '')
        for kw in keywords:
            if kw in t:
                faults.append({'kw': kw, 's': m.get('s'), 'text': t[:80]})
                break
    
    speakers = list(set(m['s'] for m in msgs if m.get('s')))
    is_vip = any(vip in (group_name or '') for vip in VIP_KEYWORDS)
    is_sticky = '置顶' in (group_name or '')
    
    return {
        'total_msgs': len(msgs),
        'faults': faults,
        'fault_n': len(faults),
        'has_fault': len(faults) > 0,
        'speakers': speakers,
        'speaker_n': len(speakers),
        'is_vip': is_vip,
        'is_sticky': is_sticky
    }


def main():
    print("=" * 50)
    print("🔍 企业微信活跃群消息采集器")
    print(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    print("=" * 50)
    
    # 加载配置
    config_path = os.path.expanduser("~/.hermes/enterprise-wechat/config.json")
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        ext_groups = config.get('external_groups', {})
        int_groups = config.get('internal_groups', [])
        config_groups = list(ext_groups.keys()) + int_groups
        if config_groups:
            print(f"📋 配置了 {len(config_groups)} 个群（外部{len(ext_groups)}+内部{len(int_groups)})")
    else:
        print("⚠️ 没有配置文件，跳过")
        config_groups = []
    
    # 方案选择
    if '--full' in sys.argv:
        # 全量：扫描左侧列表
        print("📋 扫描左侧列表活跃群...")
        groups = scan_active_groups()
        if config_groups:
            # 合入配置中的群（可能在列表下方不可见）
            for g in config_groups:
                if g not in groups:
                    groups.append(g)
        print(f"   识别到 {len(groups)} 个群")
        for g in groups[:15]:
            print(f"   - {g}")
        if len(groups) > 15:
            print(f"   ... 还有 {len(groups)-15} 个")
    
    elif '--active' in sys.argv:
        # 只分析活跃群列表顶部
        print("📋 扫描顶部活跃群...")
        groups = scan_active_groups()
        # 限制数量，只分析前15个（当天有消息的群） + 配置的关键群
        config_set = set(config_groups) if config_groups else set()
        for g in list(groups):
            if g in config_set:
                config_set.remove(g)
        # 前15活跃 + 配置中未出现的群
        groups = groups[:15] + list(config_set)
        print(f"   共 {len(groups)} 个群（活跃{min(15,len(scan_active_groups()))}+ 配置群）")
    
    elif config_groups:
        # 默认：只用配置列表
        groups = config_groups
        print(f"📋 使用配置中的 {len(groups)} 个群")
    
    else:
        # 最后的fallback：扫描活跃群
        groups = scan_active_groups()[:20]
        print(f"📋 自动检测到 {len(groups)} 个活跃群")
    
    if not groups:
        print("❌ 没有需要分析的群")
        return
    
    print(f"\n🚀 开始分析 {len(groups)} 个群...")
    print("按Ctrl+C可中断")
    
    results = {}
    ok_count = 0
    fault_count = 0
    
    for i, group in enumerate(groups):
        display = group[:20]
        print(f"\n[{i+1}/{len(groups)}] 🔍 {display}...", end=' ', flush=True)
        
        try:
            # 搜索该群
            search_term = group[:8]  # 取前8个字符搜索
            search_group(search_term)
            
            # 截聊天区
            text = capture_chat_text()
            analysis = analyze_chat_text(text, group)
            
            results[group] = analysis
            
            if analysis['has_fault']:
                fault_count += 1
                short = analysis['faults'][0]['text'][:30]
                print(f"⚠️ {analysis['fault_n']}问题 {short}")
            else:
                ok_count += 1
                print(f"✅ {analysis['total_msgs']}条")
        
        except Exception as e:
            print(f"❌ {str(e)[:30]}")
            results[group] = {'error': str(e)}
    
    # 生成报告
    print("\n" + "=" * 50)
    print("📊 分析完成!")
    print(f"   分析群数: {len(results)}")
    print(f"   有故障: {fault_count}")
    print(f"   正常: {ok_count}")
    
    # 生成报告文本
    lines = []
    lines.append(f"企业微信群消息日报")
    lines.append(f"日期: {datetime.now().strftime('%Y-%m-%d')}")
    lines.append(f"时间: {datetime.now().strftime('%H:%M:%S')}")
    lines.append(f"分析群数: {len(results)}")
    lines.append("=" * 50)
    lines.append("")
    
    # 有故障的群
    fault_groups = {k: v for k, v in results.items() 
                   if isinstance(v, dict) and v.get('has_fault')}
    if fault_groups:
        fault_groups = dict(sorted(fault_groups.items(), 
                                   key=lambda x: x[1]['fault_n'], reverse=True))
        lines.append("⚠️ 问题群:")
        lines.append("-" * 30)
        for g, info in fault_groups.items():
            lines.append(f"\n  📌 {g}")
            lines.append(f"     消息{info['total_msgs']}条 发言{info['speaker_n']}人 问题{info['fault_n']}个")
            for f in info['faults'][:5]:
                s = f['s'] or '[系统]'
                lines.append(f"     • {s}: {f['text'][:50]}")
            if len(info['faults']) > 5:
                lines.append(f"     ... 还有{len(info['faults'])-5}个问题")
    
    lines.append("")
    normal = {k: v for k, v in results.items() 
             if isinstance(v, dict) and not v.get('has_fault') and 'error' not in v}
    if normal:
        lines.append("✅ 正常群:")
        for g in sorted(normal.keys())[:10]:
            info = normal[g]
            lines.append(f"   {g[:25]} - {info['total_msgs']}条消息 {info['speaker_n']}人发言")
        if len(normal) > 10:
            lines.append(f"   ... 还有{len(normal)-10}个群")
    
    lines.append("")
    lines.append("=" * 50)
    lines.append("报告结束")
    
    report = '\n'.join(lines)
    
    # 保存
    rpath = os.path.join(DATA_DIR, f"report_{datetime.now().strftime('%Y%m%d')}.txt")
    with open(rpath, 'w', encoding='utf-8') as f:
        f.write(report)
    print(f"\n📄 报告: {rpath}")
    
    # 发送邮件
    print("\n📧 发送邮件...")
    try:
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
        
        s = smtplib.SMTP_SSL('smtp.exmail.qq.com', 465, timeout=30)
        s.login(sender, pwd)
        s.sendmail(sender, [sender], msg.as_string())
        s.quit()
        print("✅ 邮件已发送")
    except Exception as e:
        print(f"❌ 邮件失败: {e}")
    
    return results


if __name__ == "__main__":
    main()
