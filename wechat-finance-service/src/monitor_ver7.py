#!/usr/bin/env python3
"""
监控企业微信会话存档，等待 ver=7 消息出现并尝试解密。
每5分钟检查一次，发现 ver=7 消息后自动用新私钥解密。
"""
import json, requests, base64, time, sys, os
from datetime import datetime

CONFIG_PATH = "/app/config/config.json"
DATA_FILE = "/app/data/messages.json"

def load_config():
    with open(CONFIG_PATH) as f:
        return json.load(f)

def get_token(corpid, secret):
    r = requests.post("https://qyapi.weixin.qq.com/cgi-bin/gettoken",
                      params={"corpid": corpid, "corpsecret": secret}, timeout=15)
    data = r.json()
    if data.get("errcode") != 0:
        raise Exception(f"gettoken failed: {data}")
    return data["access_token"]

def fetch_messages(token, seq=0, limit=100):
    r = requests.post(
        f"https://qyapi.weixin.qq.com/cgi-bin/message/getchatdata?access_token={token}",
        json={"seq": seq, "limit": limit}, timeout=30
    )
    data = r.json()
    if data.get("errcode") != 0:
        raise Exception(f"fetch failed: {data}")
    return data.get("chatdata", []), data.get("seq", 0)

def try_decrypt(messages):
    """尝试用C SDK解密ver=7消息"""
    try:
        sys.path.insert(0, "/app/src")
        from WeWorkFinanceSDK_fixed import Finance
        sdk = Finance()
        ret = sdk.Init(corpid, secret)
        if ret != 0:
            print(f"  C SDK Init失败: {ret}")
            return 0
        
        success = 0
        for m in messages:
            if m.get("publickey_ver") == 7:
                ek = m.get("encrypt_random_key", "")
                em = m.get("encrypt_chat_msg", "")
                slice = Finance.NewSlice()
                ret = sdk.DecryptData(ek, em, slice)
                if ret == 0:
                    content = Finance.GetContentFromSlice(slice)
                    msg_data = json.loads(content)
                    with open(DATA_FILE, "a") as f:
                        f.write(json.dumps(msg_data, ensure_ascii=False) + "\n")
                    success += 1
                    print(f"  ✅ 解密成功! seq={m['seq']}, room={msg_data.get('room_name','?')}")
                else:
                    print(f"  ❌ DecryptData={ret}, seq={m['seq']}")
                Finance.FreeSlice(slice)
        
        sdk.Destroy()
        return success
    except Exception as e:
        print(f"  ❌ 解密异常: {e}")
        return 0

def main():
    config = load_config()
    corpid = config["corp_id"]
    secret = config["secret"]
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 🔍 监控ver=7消息...")
    
    token = get_token(corpid, secret)
    messages, cur_seq = fetch_messages(token, seq=0, limit=100)
    
    from collections import Counter
    vers = Counter()
    for m in messages:
        vers[m.get("publickey_ver", "?")] += 1
    
    print(f"  消息数: {len(messages)}, 版本分布: {dict(vers)}")
    
    ver7_count = vers.get(7, 0)
    if ver7_count > 0:
        print(f"  🎉 发现 {ver7_count} 条 ver=7 消息！尝试解密...")
        ok = try_decrypt(messages)
        print(f"  📊 解密结果: {ok}/{ver7_count} 成功")
        return ok > 0
    else:
        print(f"  ⏳ 暂无ver=7消息。最新seq={cur_seq}")
        # 保存seq以供下次增量拉取
        return False

if __name__ == "__main__":
    main()
