#!/usr/bin/env python3
"""
企业微信会话存档 C SDK Python封装
基于 NICEXAI/WeWorkFinanceSdk v1.2.1-alpha
"""
import ctypes
import ctypes.util
import json
import os
from pathlib import Path


class WeWorkFinanceSdk:
    """企业微信会话存档SDK封装"""
    
    def __init__(self, lib_path=None):
        """加载SDK"""
        if lib_path is None:
            # 按顺序查找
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
        self.sdk = self.lib.NewSdk()
        
        # 设置函数参数/返回类型
        self.lib.Init.restype = ctypes.c_long
        self.lib.Init.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_char_p]
        
        self.lib.GetChatData.restype = ctypes.c_long
        self.lib.GetChatData.argtypes = [
            ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong, 
            ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int,
            ctypes.c_char_p, ctypes.POINTER(ctypes.c_char_p)
        ]
        
        self.lib.FreeData.argtypes = [ctypes.c_char_p]
        
        print(f"✅ WeWorkFinanceSdk C SDK初始化成功 (sdk={self.sdk})")
    
    def Init(self, corpid, secret):
        """初始化SDK"""
        result = self.lib.Init(
            self.sdk,
            corpid.encode('utf-8'),
            secret.encode('utf-8')
        )
        if result != 0:
            raise Exception(f"SDK Init失败: {result}")
        return True
    
    def GetChatData(self, seq=0, limit=100, proxy="", passwd="", timeout=30):
        """拉取会话存档数据"""
        data_ptr = ctypes.c_char_p()
        result = self.lib.GetChatData(
            self.sdk,
            ctypes.c_ulong(seq),
            ctypes.c_ulong(limit),
            proxy.encode('utf-8'),
            passwd.encode('utf-8'),
            timeout,
            b"",
            ctypes.byref(data_ptr)
        )
        
        if result != 0:
            return {"errcode": result, "errmsg": f"GetChatData返回错误码: {result}"}
        
        raw_data = data_ptr.value
        if raw_data:
            try:
                return json.loads(raw_data.decode('utf-8'))
            except:
                return {"errcode": -1, "errmsg": "解析返回数据失败"}
        return {"errcode": -1, "errmsg": "返回数据为空"}


def test_sdk():
    """测试SDK"""
    # 配置
    corpid = "wwc218348cce4ac770"
    secret = "iX51HtPk0bSzewD7lqOMn3Y4IP4VOIKPk5AZLRNkbck"
    
    sdk = WeWorkFinanceSdk()
    sdk.Init(corpid, secret)
    
    result = sdk.GetChatData(seq=617131, limit=5)
    print(f"GetChatData结果:")
    print(json.dumps(result, indent=2, ensure_ascii=False)[:2000])
    
    if result.get("errcode") == 0:
        chatdata = result.get("chatdata", [])
        print(f"\n✅ 成功获取 {len(chatdata)} 条解密消息!")
        for msg in chatdata[:3]:
            print(f"\n--- 消息 ---")
            print(json.dumps(msg, indent=2, ensure_ascii=False)[:500])
    else:
        print(f"\n❌ 错误: {result}")


if __name__ == "__main__":
    test_sdk()
