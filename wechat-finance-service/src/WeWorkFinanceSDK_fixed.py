#!/usr/bin/env python3
"""
企业微信会话存档 C SDK Python封装 - 正确版
基于 WeWorkFinanceSdk_C.h 头文件
"""
import ctypes
import json
import os
from pathlib import Path


class Slice_t(ctypes.Structure):
    _fields_ = [
        ("buf", ctypes.c_char_p),
        ("len", ctypes.c_int),
    ]


class WeWorkFinanceSdk:
    """企业微信会话存档SDK封装"""
    
    def __init__(self, lib_path=None):
        if lib_path is None:
            candidates = [
                '/usr/local/lib/libWeWorkFinanceSdk_C.so',
                '/app/src/libWeWorkFinanceSdk_C.so',
                str(Path(__file__).parent / 'libWeWorkFinanceSdk_C.so'),
                str(Path(__file__).parent.parent / 'src' / 'libWeWorkFinanceSdk_C.so'),
                str(Path.home() / '.hermes/enterprise-wechat/wechat-finance-service/src/libWeWorkFinanceSdk_C.so'),
            ]
            for c in candidates:
                if os.path.exists(c):
                    lib_path = c
                    break
        
        if not lib_path or not os.path.exists(lib_path):
            raise FileNotFoundError(f"未找到 libWeWorkFinanceSdk_C.so")
        
        self.lib = ctypes.cdll.LoadLibrary(lib_path)
        
        # 设置函数签名
        self.lib.NewSdk.restype = ctypes.c_void_p
        
        self.lib.Init.restype = ctypes.c_int
        self.lib.Init.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_char_p]
        
        self.lib.NewSlice.restype = ctypes.POINTER(Slice_t)
        
        self.lib.GetChatData.restype = ctypes.c_int
        self.lib.GetChatData.argtypes = [
            ctypes.c_void_p,               # sdk
            ctypes.c_ulonglong,             # seq
            ctypes.c_uint,                  # limit
            ctypes.c_char_p,                # proxy
            ctypes.c_char_p,                # passwd
            ctypes.c_int,                   # timeout
            ctypes.POINTER(Slice_t),        # chatDatas (Slice_t*)
        ]
        
        self.lib.DecryptData.restype = ctypes.c_int
        self.lib.DecryptData.argtypes = [
            ctypes.c_char_p,                # encrypt_key
            ctypes.c_char_p,                # encrypt_msg
            ctypes.POINTER(Slice_t),        # msg (Slice_t*)
        ]
        
        self.lib.GetContentFromSlice.restype = ctypes.c_char_p
        self.lib.GetContentFromSlice.argtypes = [ctypes.POINTER(Slice_t)]
        
        self.lib.GetSliceLen.restype = ctypes.c_int
        self.lib.GetSliceLen.argtypes = [ctypes.POINTER(Slice_t)]
        
        self.lib.FreeSlice.restype = None
        self.lib.FreeSlice.argtypes = [ctypes.POINTER(Slice_t)]
        
        self.lib.DestroySdk.restype = None
        self.lib.DestroySdk.argtypes = [ctypes.c_void_p]
        
        self.sdk = self.lib.NewSdk()
        print(f"✅ C SDK加载成功 (sdk={self.sdk})")
    
    def Init(self, corpid, secret):
        result = self.lib.Init(self.sdk, corpid.encode(), secret.encode())
        if result != 0:
            raise Exception(f"Init失败，错误码: {result}")
        return True
    
    def GetChatData(self, seq=0, limit=100, proxy="", passwd="", timeout=30):
        """拉取并解密会话存档数据"""
        # 创建Slice接收结果
        slice_ptr = self.lib.NewSlice()
        
        try:
            result = self.lib.GetChatData(
                self.sdk, ctypes.c_ulonglong(seq), ctypes.c_uint(limit),
                proxy.encode(), passwd.encode(), timeout,
                slice_ptr
            )
            
            if result != 0:
                return {"errcode": result, "errmsg": f"GetChatData返回错误码: {result}"}
            
            content = self.lib.GetContentFromSlice(slice_ptr)
            if content:
                return json.loads(content.decode('utf-8'))
            return {"errcode": -1, "errmsg": "返回数据为空"}
        finally:
            self.lib.FreeSlice(slice_ptr)
    
    def DecryptData(self, encrypt_key, encrypt_msg):
        """解密单条消息"""
        slice_ptr = self.lib.NewSlice()
        try:
            result = self.lib.DecryptData(
                encrypt_key.encode(), encrypt_msg.encode(), slice_ptr
            )
            if result != 0:
                return None, f"DecryptData失败，错误码: {result}"
            
            content = self.lib.GetContentFromSlice(slice_ptr)
            if content:
                return json.loads(content.decode('utf-8')), None
            return None, "解密结果为空"
        finally:
            self.lib.FreeSlice(slice_ptr)
    
    def Destroy(self):
        if self.sdk:
            self.lib.DestroySdk(self.sdk)
            self.sdk = None


def test():
    corpid = "wwc218348cce4ac770"
    secret = "iX51HtPk0bSzewD7lqOMn3Y4IP4VOIKPk5AZLRNkbck"
    
    sdk = WeWorkFinanceSdk()
    sdk.Init(corpid, secret)
    
    # 拉取消息
    print("\n🚀 拉取消息...")
    result = sdk.GetChatData(seq=0, limit=10)
    print(f"GetChatData结果:")
    print(json.dumps(result, ensure_ascii=False)[:2000])
    
    if result.get("errcode") == 0:
        chatdata = result.get("chatdata", [])
        print(f"\n✅ 成功获取 {len(chatdata)} 条消息!")
        
        # 尝试解密
        for msg in chatdata[:3]:
            seq = msg.get("seq", 0)
            encrypt_key = msg.get("encrypt_random_key", "")
            encrypt_msg = msg.get("encrypt_chat_msg", "")
            
            print(f"\n--- 解密 seq={seq} ---")
            decrypted, err = sdk.DecryptData(encrypt_key, encrypt_msg)
            if decrypted:
                print(f"✅ 解密成功!")
                print(json.dumps(decrypted, ensure_ascii=False)[:300])
            else:
                print(f"❌ 解密失败: {err}")
    
    sdk.Destroy()


if __name__ == "__main__":
    test()
