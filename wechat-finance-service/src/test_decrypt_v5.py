#!/usr/bin/env python3
"""企业微信V5消息解密测试 - 纯Python + C SDK双路径"""
import json, base64, ctypes, requests, sys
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

def main():
    config = json.loads(Path('/app/config/config.json').read_text())
    corp_id, secret = config['corp_id'], config['secret']

    # 获取token和消息
    print("Step 1: 获取token...")
    resp = requests.get('https://qyapi.weixin.qq.com/cgi-bin/gettoken', 
                       params={'corpid': corp_id, 'corpsecret': secret}, timeout=15)
    token = resp.json()['access_token']
    print(f"  OK")

    print("Step 2: 拉取消息...")
    resp2 = requests.post(
        f'https://qyapi.weixin.qq.com/cgi-bin/message/getchatdata?access_token={token}',
        json={'seq': 652000, 'limit': 3}, timeout=30)
    msgs = resp2.json().get('chatdata', [])
    print(f"  获取到 {len(msgs)} 条")

    # 加载RSA私钥
    print("Step 3: 加载RSA私钥...")
    with open('/app/src/rsa_private.pem', 'rb') as f:
        private_key = serialization.load_pem_private_key(f.read(), password=None)
    print(f"  OK, {private_key.key_size} bit")

    # 加载SDK
    print("Step 4: 加载C SDK...")
    try:
        sdk = ctypes.cdll.LoadLibrary('/app/src/libWeWorkFinanceSdk_C.so')
        class Slice(ctypes.Structure):
            _fields_ = [('buf', ctypes.c_char_p), ('len', ctypes.c_int)]
        sdk.NewSlice.restype = ctypes.POINTER(Slice)
        sdk.FreeSlice.argtypes = [ctypes.POINTER(Slice)]
        sdk.Init.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
        sdk.Init.restype = ctypes.c_int
        sdk.DecryptData.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.POINTER(Slice)]
        sdk.DecryptData.restype = ctypes.c_int
        print(f"  SDK加载成功")
    except Exception as e:
        print(f"  SDK加载失败: {e}")
        sdk = None

    # Init SDK
    if sdk:
        ret = sdk.Init(corp_id.encode(), secret.encode())
        print(f"  Init: {ret}")

    # 测试每条消息
    for i, msg in enumerate(msgs[:2]):
        seq = msg.get('seq', 0)
        ver = msg.get('publickey_ver', 0)
        ek = msg.get('encrypt_random_key', '')
        em = msg.get('encrypt_chat_msg', '')
        print(f'\n{"="*50}')
        print(f'消息 {i+1}: seq={seq} ver={ver}')
        
        # ==== 路径A: 纯Python解密 ====
        print(f'\n--- 路径A: 纯Python RSA+PKCS1v15 ---')
        ek_bytes = safe_b64decode(ek)
        raw_key = private_key.decrypt(ek_bytes, asym_padding.PKCS1v15())
        print(f'  RSA解密结果: {len(raw_key)} 字节')
        print(f'  前8字节hex: {raw_key[:8].hex()}')
        
        em_bytes = safe_b64decode(em)
        print(f'  消息体: {len(em_bytes)} 字节 (IV 16B + 密文 {len(em_bytes)-16}B)')
        
        # 尝试多种key提取方式
        strategies = [
            ("last_32", raw_key[-32:] if len(raw_key) >= 32 else raw_key),
            ("last_16", raw_key[-16:] if len(raw_key) >= 16 else raw_key),
            ("first_32", raw_key[:32]),
            ("first_16", raw_key[:16]),
            ("full", raw_key),
        ]
        
        found = False
        for name, key in strategies:
            try:
                iv = em_bytes[:16]
                ct = em_bytes[16:]
                cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
                decryptor = cipher.decryptor()
                padded = decryptor.update(ct) + decryptor.finalize()
                unpadder = padding.PKCS7(128).unpadder()
                data = unpadder.update(padded) + unpadder.finalize()
                text = data.decode('utf-8')
                try:
                    parsed = json.loads(text)
                    print(f'  ✅ [{name}] AES-CBC解密+JSON: {parsed.get("msgtype","?")}')
                    print(f'    内容: {str(text)[:200]}')
                    found = True
                except:
                    print(f'  ✅ [{name}] AES-CBC解密(非JSON): {text[:200]}')
                    found = True
            except Exception as ex:
                pass  # 静默忽略
        
        if not found:
            print(f'  ❌ 所有AES策略均失败')
        
        # ==== 路径B: C SDK DecryptData ====
        if sdk:
            print(f'\n--- 路径B: C SDK DecryptData ---')
            slice_ptr = sdk.NewSlice()
            ret3 = sdk.DecryptData(ek.encode(), em.encode(), slice_ptr)
            print(f'  DecryptData: ret={ret3}')
            if ret3 == 0:
                content = slice_ptr.contents.buf
                length = slice_ptr.contents.len
                if content and length > 0:
                    text = content[:length].decode('utf-8', errors='replace')
                    print(f'  ✅ 解密成功: {text[:300]}')
            sdk.FreeSlice(slice_ptr)

    if sdk:
        sdk.DestroySdk()

main()
