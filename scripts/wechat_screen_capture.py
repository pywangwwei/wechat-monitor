#!/usr/bin/env python3
"""
企业微信群消息采集器 - 屏幕截图+OCR方案
通过自动化操作企业微信桌面客户端，截取每个群的聊天内容并OCR识别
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
# 企业微信主窗口位置（屏幕绝对坐标）
WX_WIN_X = 213
WX_WIN_Y = 141
WX_WIN_W = 1326
WX_WIN_H = 703

# 相对窗口的坐标
# 左侧群列表区域
GROUP_LIST_X = 0      # 相对窗口
GROUP_LIST_Y = 80     # 跳过标题栏
GROUP_LIST_W = 300
GROUP_LIST_H = 550    # 群列表高度

# 聊天内容区域
CHAT_X = 300
CHAT_Y = 80
CHAT_W = 1026
CHAT_H = 550

# 报告输出路径
OUTPUT_DIR = os.path.expanduser("~/.hermes/enterprise-wechat/data")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============ 工具函数 ============

def screen_shot(region=None, path=None):
    """截屏，region=(x,y,w,h) 屏幕绝对坐标"""
    if path is None:
        f = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
        f.close()
        path = f.name
    
    if region:
        x, y, w, h = region
        subprocess.run(['screencapture', '-x', '-R', f'{x},{y},{w},{h}', path],
                      capture_output=True, timeout=30)
    else:
        subprocess.run(['screencapture', '-x', path], capture_output=True, timeout=30)
    return path


def ocr_image(image_path, lang='chi_sim+eng'):
    """OCR识别图片中的文字"""
    result = subprocess.run(
        ['tesseract', image_path, 'stdout', '-l', lang, '--psm', '6'],
        capture_output=True, text=True, timeout=30
    )
    return result.stdout.strip()


def click_at(wx, wy):
    """模拟点击屏幕上的某个位置（用AppleScript）"""
    abs_x = WX_WIN_X + wx
    abs_y = WX_WIN_Y + wy
    script = f'''
    tell application "System Events"
        tell process "企业微信"
            set frontmost to true
        end tell
        delay 0.3
        do shell script "cliclick c:{abs_x},{abs_y}"
    end tell
    '''
    subprocess.run(['osascript', '-e', script], capture_output=True, timeout=15)


def scroll_down():
    """模拟滚动（滚动聊天区域）"""
    script = '''
    tell application "System Events"
        tell process "企业微信"
            set frontmost to true
        end tell
        delay 0.2
        -- 用键盘 Page Up 滚动
        key code 116 using {command down}
    end tell
    '''
    subprocess.run(['osascript', '-e', script], capture_output=True, timeout=10)


def get_group_list():
    """从左侧群列表区域截图识别群名称"""
    region = (WX_WIN_X + GROUP_LIST_X, WX_WIN_Y + GROUP_LIST_Y, 
              GROUP_LIST_W, GROUP_LIST_H)
    img_path = screen_shot(region)
    text = ocr_image(img_path)
    
    # 解析群名称（每行一个群）
    groups = []
    for line in text.split('\n'):
        line = line.strip()
        # 过滤掉非群条目（数字、时间、状态栏等）
        if len(line) < 2:
            continue
        # 过滤常见的干扰词
        ignore_words = ['搜索', '通讯录', '消息', '工作台', '文档', '日程',
                       '收藏', '更多', '微盘', '会议', '直播', '邮件',
                       '公告', '审批', '打卡', '汇报', '企业', '设置',
                       '帮助', '反馈', '切换']
        if any(kw in line for kw in ignore_words) and len(line) < 6:
            continue
        # 纯数字/时间的跳过
        if re.match(r'^[\d\s:\.\-]+$', line):
            continue
        if line not in groups:
            groups.append(line)
    
    return groups


def capture_chat_content(group_name):
    """进入指定群并截取聊天内容"""
    # 点击左侧群列表中的该群
    # 由于无法精确点击文本，我们点击群列表区域的中间位置
    # 假设：第一个群大约在 y=10，每个群占35px
    # 这里先固定点击群列表某个位置，后续优化
    
    # 点击左侧群列表区域（先点击一个固定位置让焦点在左侧）
    click_at(GROUP_LIST_X + 100, GROUP_LIST_Y + 10)
    time.sleep(1)
    
    # 截图聊天区域
    region = (WX_WIN_X + CHAT_X, WX_WIN_Y + CHAT_Y, CHAT_W, CHAT_H)
    img_path = screen_shot(region)
    
    # OCR识别
    text = ocr_image(img_path)
    os.unlink(img_path)
    
    return text


def extract_messages_from_ocr(text):
    """从OCR文本中提取消息（按发言人分组）"""
    lines = text.split('\n')
    messages = []
    
    current_speaker = None
    current_text = ""
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # 尝试识别发言人（以中文冒号或英文冒号结尾的短句）
        speaker_match = re.match(r'^(.{1,8}?)[：:]\s*(.+)$', line)
        if speaker_match:
            # 保存上一条消息
            if current_speaker and current_text:
                messages.append({
                    'speaker': current_speaker,
                    'text': current_text.strip()
                })
            current_speaker = speaker_match.group(1).strip()
            current_text = speaker_match.group(2)
        else:
            # 继续上一条消息的内容，或作为新行
            if current_speaker:
                current_text += ' ' + line
            else:
                messages.append({
                    'speaker': None,
                    'text': line
                })
    
    # 保存最后一条
    if current_speaker and current_text:
        messages.append({
            'speaker': current_speaker,
            'text': current_text.strip()
        })
    
    return messages


def analyze_group_messages(messages):
    """分析群消息中的故障/问题"""
    fault_keywords = ['故障', '异常', '报错', '错误', '无法', '不能', '宕机',
                     '崩溃', '挂起', '慢', '延迟', '超时', '连接不上',
                     '失败', '告警', '警告', '紧急', '中断', '丢失',
                     '数据不一致', '恢复', '修复', '排查', '解决']
    
    faults = []
    has_fault = False
    
    for msg in messages:
        text = msg.get('text', '')
        for kw in fault_keywords:
            if kw in text:
                faults.append({
                    'speaker': msg.get('speaker'),
                    'text': text[:100],
                    'keyword': kw
                })
                has_fault = True
                break
    
    return {
        'total_messages': len(messages),
        'has_fault': has_fault,
        'faults': faults,
        'active_speakers': list(set(m.get('speaker') for m in messages if m.get('speaker')))
    }


def main():
    """主流程：扫描所有群并分析消息"""
    print(f"🕐 {datetime.now().strftime('%H:%M:%S')} 开始采集...")
    
    # 步骤1: 获取群列表
    print("📋 正在获取群列表...")
    groups = get_group_list()
    print(f"   识别到 {len(groups)} 个群")
    for g in groups[:20]:
        print(f"   - {g}")
    if len(groups) > 20:
        print(f"   ... 还有 {len(groups)-20} 个群")
    
    # 步骤2: 逐个群分析
    all_reports = {}
    for i, group in enumerate(groups):
        print(f"\n📱 [{i+1}/{len(groups)}] 分析: {group[:20]}...")
        
        # 点击群
        click_at(GROUP_LIST_X + 100, GROUP_LIST_Y + 10 + i * 35)
        time.sleep(1.5)
        
        # 截图聊天区
        region = (WX_WIN_X + CHAT_X, WX_WIN_Y + CHAT_Y, CHAT_W, CHAT_H)
        img_path = screen_shot(region)
        text = ocr_image(img_path)
        os.unlink(img_path)
        
        # 分析消息
        messages = extract_messages_from_ocr(text)
        analysis = analyze_group_messages(messages)
        
        all_reports[group] = {
            'name': group,
            'ocr_text': text[:200],  # 只保存摘要
            'messages_count': analysis['total_messages'],
            'has_fault': analysis['has_fault'],
            'faults': analysis['faults'],
            'speakers': analysis['active_speakers']
        }
        
        if analysis['has_fault']:
            print(f"   ⚠️ 发现 {len(analysis['faults'])} 个故障/问题")
            for f in analysis['faults'][:3]:
                print(f"     - [{f['keyword']}] {f['text'][:50]}")
        else:
            print(f"   ✅ {analysis['total_messages']} 条消息，无故障")
    
    # 步骤3: 生成报告
    report_path = os.path.join(OUTPUT_DIR, f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(all_reports, f, ensure_ascii=False, indent=2)
    
    # 汇总
    fault_groups = [g for g, r in all_reports.items() if r['has_fault']]
    print(f"\n{'='*40}")
    print(f"📊 采集完成!")
    print(f"   总群数: {len(all_reports)}")
    print(f"   有故障群: {len(fault_groups)}")
    print(f"   报告保存: {report_path}")
    
    if fault_groups:
        print(f"\n⚠️ 故障群列表:")
        for g in fault_groups:
            f_count = len(all_reports[g]['faults'])
            print(f"   {g[:30]} ({f_count}个问题)")
    
    return all_reports


if __name__ == "__main__":
    main()
