#!/usr/bin/env python3
"""
企业微信V5消息解密 - 用OpenSSL命令行做RSA+全部AES变种测试
"""
import json, base64, requests, subprocess, tempfile, os
from pathlib import Path

config = json.loads(Path('/app/config/config.json').read_text())
resp = requests.get('https://qyapi.weixin.qq.com/cgi-bin/gettoken', 
                   params={'corpid': config['corp_id'], 'corpsecret': config['secret']}, timeout=15)
token = resp.json()['access_token']
resp2 = requests.post(
    f'https://qyapi.weixin.qq.com/cgi-bin/message/getchatdata?access_token={token}',
    json={'seq': 652000, 'limit': 3}, timeout=30)
msgs = resp2.json().get('chatdata', [])

def safe_b64decode(s):
    s = s.replace('-', '+').replace('_', '/')
    missing = len(s) % 4
    if missing: s += '=' * (4 - missing)
    return base64.b64decode(s)

for i, msg in enumerate(msgs):
    seq = msg.get('seq', 0)
    ek = msg.get('encrypt_random_key', '')
    em = msg.get('encrypt_chat_msg', '')
    
    print(f'\n{"="*60}')
    print(f'消息 {i+1}: seq={seq}')
    
    ek_bytes = safe_b64decode(ek)
    em_bytes = safe_b64decode(em)
    iv = em_bytes[:16]
    ct = em_bytes[16:]
    
    # 用openssl命令行做RSA解密 (PKCS1v15)
    with tempfile.NamedTemporaryFile(delete=False, suffix='.bin') as f:
        f.write(ek_bytes)
        ek_path = f.name
    with tempfile.NamedTemporaryFile(delete=False, suffix='.bin') as f:
        f.write(ct)
        ct_path = f.name
    
    # RSA解密
    result = subprocess.run(
        ['openssl', 'pkeyutl', '-decrypt', '-inkey', '/app/src/rsa_private.pem',
         '-in', ek_path, '-pkeyopt', 'rsa_padding_mode:pkcs1'],
        capture_output=True, timeout=10
    )
    
    if result.returncode != 0:
        # 尝试旧版openssl语法
        result = subprocess.run(
            ['openssl', 'rsautl', '-decrypt', '-inkey', '/app/src/rsa_private.pem',
             '-in', ek_path, '-pkcs'],
            capture_output=True, timeout=10
        )
    
    os.unlink(ek_path)
    
    if result.returncode != 0:
        print(f'  OpenSSL RSA解密失败: {result.stderr.decode()[:200]}')
        continue
    
    raw_key = result.stdout
    print(f'  OpenSSL RSA PKCS1v15: {len(raw_key)} 字节')
    
    # 用openssl测试多种AES模式
    iv_hex = iv.hex()
    
    aes_modes = [
        ('aes-256-cbc', raw_key[-32:] if len(raw_key) >= 32 else raw_key),
        ('aes-256-cbc', raw_key[:32] if len(raw_key) >= 32 else raw_key),
        ('aes-128-cbc', raw_key[-16:] if len(raw_key) >= 16 else raw_key),
        ('aes-128-cbc', raw_key[:16] if len(raw_key) >= 16 else raw_key),
        ('aes-192-cbc', raw_key[-24:] if len(raw_key) >= 24 else raw_key),
        ('aes-192-cbc', raw_key[:24] if len(raw_key) >= 24 else raw_key),
    ]
    
    # 加入hash衍生
    import hashlib
    aes_modes.append(('aes-256-cbc', hashlib.sha256(raw_key).digest()[:32]))
    
    found = False
    for mode, key in aes_modes:
        key_path = None
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix='.bin') as f:
                f.write(key)
                key_path = f.name
            
            result2 = subprocess.run(
                ['openssl', 'enc', '-d', f'-{mode}',
                 '-in', ct_path, '-iv', iv_hex,
                 '-K', key.hex(), '-nopad'],
                capture_output=True, timeout=10
            )
            
            if result2.returncode == 0:
                out = result2.stdout
                # 尝试解析（可能有PKCS7填充）
                if len(out) > 0:
                    # 去掉PKCS7填充
                    pad_len = out[-1]
                    if 1 <= pad_len <= 32:
                        data = out[:-pad_len]
                    else:
                        data = out
                    
                    try:
                        text = data.decode('utf-8')
                        json.loads(text)
                        print(f'  ✅ [{mode}] key={len(key)}B: {text[:200]}')
                        found = True
                    except:
                        # 可能不是UTF-8
                        pass
        except:
            pass
        finally:
            if key_path and os.path.exists(key_path):
                os.unlink(key_path)
    
    os.unlink(ct_path)
    
    if not found:
        print(f'  ❌ 所有AES模式失败')
        
        # 尝试分析raw_key结构
        # 可能是: timestamp(8B) + aes_key(32B) 或其他结构
        print(f'  raw_key hex: {raw_key.hex()}')
        print(f'  raw_key长度={len(raw_key)}')
        
        # 检查长度是否与消息seq有关
        print(f'  openssl版本: ', end='')
        subprocess.run(['openssl', 'version'], timeout=5)
