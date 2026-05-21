#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, json
from pathlib import Path

sys.path.insert(0, '/app/src')
from WeWorkFinanceSDK_fixed import WeWorkFinanceSdk

config = json.loads(Path('/app/config/config.json').read_text())
corp_id = config['corp_id']
secret = config['secret']

print('CorpID:', corp_id)
print('Secret:', secret[:10]+'...'+secret[-10:])

sdk_wrapper = WeWorkFinanceSdk()
sdk_wrapper.Init(corp_id, secret)
print('OK')

# SDK GetChatData
result = sdk_wrapper.GetChatData(seq=652000, limit=3)
print('GetChatData errcode:', result.get('errcode'))

if result.get('errcode') == 0:
    msgs = result.get('chatdata', [])
    print('Messages:', len(msgs))
    for i, msg in enumerate(msgs):
        seq = msg.get('seq', 0)
        ek = msg.get('encrypt_random_key', '')
        em = msg.get('encrypt_chat_msg', '')
        print('\nMsg', i+1, 'seq=', seq)
        decrypted, err = sdk_wrapper.DecryptData(ek, em)
        if decrypted:
            print('OK:', json.dumps(decrypted, ensure_ascii=False)[:200])
        else:
            print('FAIL:', err)
else:
    status = result.get('errmsg', '')
    print('Err:', status)
    
    # fallback: manually get msgs
    import requests
    resp = requests.get('https://qyapi.weixin.qq.com/cgi-bin/gettoken',
                       params={'corpid': corp_id, 'corpsecret': secret}, timeout=15)
    token = resp.json()['access_token']
    resp2 = requests.post(
        'https://qyapi.weixin.qq.com/cgi-bin/message/getchatdata?access_token='+token,
        json={'seq': 652000, 'limit': 3}, timeout=30)
    msgs = resp2.json().get('chatdata', [])
    for i, msg in enumerate(msgs):
        seq = msg.get('seq', 0)
        ek = msg.get('encrypt_random_key', '')
        em = msg.get('encrypt_chat_msg', '')
        print('\nMsg', i+1, 'seq=', seq)
        decrypted, err = sdk_wrapper.DecryptData(ek, em)
        if decrypted:
            print('OK:', json.dumps(decrypted, ensure_ascii=False)[:200])
        else:
            print('FAIL:', err)

sdk_wrapper.Destroy()
