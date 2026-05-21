#!/usr/bin/env python3
"""企业微信V5消息解密测试 - 仅纯Python"""
import json, base64, requests
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import padding as asym_padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding

def safe_b64decode(s):
    s = s.replace('-', '+').replace('_', '/')
    missing = len(s) % 4
    if missing: s += '=' * (4 - missing)
    return base64.b64decode(s)

def try_aes_decrypt(key, em_bytes, label):
    """尝试AES-256-CBC解密，多种填充策略"""
    results = []
    iv = em_bytes[:16]
    ct = em_bytes[16:]
    
    # 策略1: PKCS7 unpadding
    try:
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
        decryptor = cipher.decryptor()
        padded = decryptor.update(ct) + decryptor.finalize()
        unpadder = padding.PKCS7(128).unpadder()
        data = unpadder.update(padded) + unpadder.finalize()
        text = data.decode('utf-8')
        parsed = json.loads(text)
        return f"PKCS7+JSON: {parsed.get('msgtype','?')} {str(text)[:150]}"
    except: pass
    
    # 策略2: 无填充
    try:
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
        decryptor = cipher.decryptor()
        padded = decryptor.update(ct) + decryptor.finalize()
        text = padded.decode('utf-8', errors='replace')
        return f"无填充: {text[:150]}"
    except: pass
    
    # 策略3: 去掉最后一个字节的填充
    try:
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
        decryptor = cipher.decryptor()
        data = decryptor.update(ct) + decryptor.finalize()
        # PKCS7: 最后一个字节指示填充长度
        pad_len = data[-1]
        if 1 <= pad_len <= 32 and pad_len < len(data):
            text = data[:-pad_len].decode('utf-8')
            return f"strip:{data[-1]}: {text[:150]}"
    except: pass
    
    return None

def main():
    config = json.loads(Path('/app/config/config.json').read_text())
    corp_id, secret = config['corp_id'], config['secret']

    # 获取token和消息
    resp = requests.get('https://qyapi.weixin.qq.com/cgi-bin/gettoken', 
                       params={'corpid': corp_id, 'corpsecret': secret}, timeout=15)
    token = resp.json()['access_token']
    
    # 拉取消息 - 包含所有ver版本
    for start_seq in [0, 612000, 633000, 652000]:
        resp2 = requests.post(
            f'https://qyapi.weixin.qq.com/cgi-bin/message/getchatdata?access_token={token}',
            json={'seq': start_seq, 'limit': 100}, timeout=30)
        result = resp2.json()
        msgs = result.get('chatdata', [])
        if msgs:
            vers = set(m.get('publickey_ver') for m in msgs)
            print(f"seq={start_seq}: {len(msgs)}条, ver={vers}")
            # 只拿每种ver的第一条
            break

    # 加载RSA私钥
    with open('/app/src/rsa_private.pem', 'rb') as f:
        private_key = serialization.load_pem_private_key(f.read(), password=None)
    
    print(f"\nRSA密钥: {private_key.key_size} bit")
    
    # 重新拉取最新消息
    msgs = requests.post(
        f'https://qyapi.weixin.qq.com/cgi-bin/message/getchatdata?access_token={token}',
        json={'seq': 652000, 'limit': 5}, timeout=30).json().get('chatdata', [])
    
    for i, msg in enumerate(msgs):
        seq = msg.get('seq', 0)
        ver = msg.get('publickey_ver', 0)
        ek = msg.get('encrypt_random_key', '')
        em = msg.get('encrypt_chat_msg', '')
        
        print(f'\n{"="*60}')
        print(f'消息 {i+1}: seq={seq} ver={ver}')
        print(f'  encrypt_random_key len={len(ek)}, encrypt_chat_msg len={len(em)}')
        
        # RSA解密
        ek_bytes = safe_b64decode(ek)
        raw_key = private_key.decrypt(ek_bytes, asym_padding.PKCS1v15())
        print(f'  RSA PKCS1v15: {len(raw_key)} 字节')
        print(f'  hex: {raw_key.hex()[:80]}...')
        
        em_bytes = safe_b64decode(em)
        print(f'  消息体: {len(em_bytes)} 字节 (IV 16B + CT {len(em_bytes)-16}B)')
        
        # 尝试各种AES密钥
        key_candidates = {}
        
        # 1. 取全部
        key_candidates['full'] = raw_key
        
        # 2. 取前/后/中间 16/24/32
        if len(raw_key) >= 32:
            key_candidates['first_32'] = raw_key[:32]
            key_candidates['last_32'] = raw_key[-32:]
        if len(raw_key) >= 24:
            key_candidates['first_24'] = raw_key[:24]
            key_candidates['last_24'] = raw_key[-24:]
        if len(raw_key) >= 16:
            key_candidates['first_16'] = raw_key[:16]
            key_candidates['last_16'] = raw_key[-16:]
        
        # 3. hash衍生
        import hashlib
        key_candidates['sha256_32'] = hashlib.sha256(raw_key).digest()[:32]
        key_candidates['sha256_16'] = hashlib.sha256(raw_key).digest()[:16]
        key_candidates['md5_16'] = hashlib.md5(raw_key).digest()[:16]
        
        # 4. 尝试用前几个字节作为长度指示
        if len(raw_key) >= 4:
            key_len = int.from_bytes(raw_key[:2], 'big')
            if 16 <= key_len <= 32 and key_len < len(raw_key):
                key_candidates[f'biglen_{key_len}'] = raw_key[2:2+key_len]
            key_len_le = int.from_bytes(raw_key[:2], 'little')
            if 16 <= key_len_le <= 32 and key_len_le < len(raw_key):
                key_candidates[f'lillen_{key_len_le}'] = raw_key[2:2+key_len_le]
        
        # 5. 尝试取前32字节做hash
        if len(raw_key) >= 32:
            pre32 = raw_key[:32]
            key_candidates['pre32_sha256'] = hashlib.sha256(pre32).digest()[:32]
        
        found = False
        for name, key in key_candidates.items():
            result = try_aes_decrypt(key, em_bytes, name)
            if result:
                print(f'  ✅ [{name}] (key={len(key)}B) {result}')
                found = True
        
        if not found:
            print(f'  ❌ 全部 {len(key_candidates)} 种AES密钥策略均失败')
            
            # 输出key candidates的hex供分析
            if len(raw_key) <= 64:
                print(f'  raw_key hex: {raw_key.hex()}')
            print(f'  消息体前32字节: {em_bytes[:32].hex()}')

main()
