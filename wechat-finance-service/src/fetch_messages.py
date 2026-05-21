#!/usr/bin/env python3
"""
企业微信会话存档 - HTTP API消息拉取服务
纯Python实现，不依赖C SDK，通过企业微信HTTP API直连
"""

import json
import os
import time
import base64
import requests
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding, serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding as asym_padding


class WeWorkFinanceCollector:
    """企业微信会话存档数据采集器（纯HTTP API版）"""
    
    def __init__(self, config_path=None):
        """初始化采集器
        
        Args:
            config_path: 配置文件路径，默认读取 config/config.json
        """
        # 加载配置
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config" / "config.json"
        
        with open(str(config_path), 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        self.corp_id = config["corp_id"]
        self.secret = config["secret"]
        
        self.data_dir = Path(__file__).parent / "data"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.output_file = self.data_dir / "messages.json"
        self.status_file = self.data_dir / "fetch_status.json"
        
        # 加载RSA私钥用于解密
        key_path = Path(__file__).parent / "rsa_private.pem"
        if key_path.exists():
            with open(key_path, 'rb') as f:
                self.private_key = serialization.load_pem_private_key(f.read(), password=None)
            print("✅ RSA私钥加载成功")
        else:
            print("⚠️ 密钥文件不存在: rsa_private.pem")
            self.private_key = None
        
        self._token = None
        self._token_expires = 0
    
    def get_token(self) -> str:
        """获取企业微信access_token"""
        if self._token and time.time() < self._token_expires - 120:
            return self._token
        
        resp = requests.get(
            "https://qyapi.weixin.qq.com/cgi-bin/gettoken",
            params={"corpid": self.corp_id, "corpsecret": self.secret},
            timeout=15
        )
        data = resp.json()
        if data.get("errcode") != 0:
            raise Exception(f"获取token失败: {data.get('errmsg')}")
        
        self._token = data["access_token"]
        self._token_expires = time.time() + data["expires_in"]
        return self._token
    
    def get_last_seq(self) -> int:
        """获取上次拉取到的seq"""
        if self.status_file.exists():
            try:
                return json.loads(self.status_file.read_text(encoding='utf-8')).get("last_seq", 0)
            except:
                pass
        return 0
    
    def save_status(self, seq: int, **extra):
        """保存拉取状态"""
        status = {"last_seq": seq, "last_run": datetime.now().isoformat(), **extra}
        self.status_file.write_text(json.dumps(status, indent=2, ensure_ascii=False))
    
    def fetch_via_http(self, seq: int = 0, limit: int = 100) -> Dict:
        """通过HTTP API获取会话存档消息"""
        token = self.get_token()
        
        resp = requests.post(
            f"https://qyapi.weixin.qq.com/cgi-bin/message/getchatdata?access_token={token}",
            json={"seq": seq, "limit": limit},
            timeout=30
        )
        
        return resp.json()
    
    def safe_b64decode(self, s: str) -> bytes:
        """安全base64解码（自动补齐padding）"""
        missing = len(s) % 4
        if missing:
            s += '=' * (4 - missing)
        return base64.b64decode(s)
    
    def decrypt_message(self, encrypt_key: str, encrypt_msg: str) -> Optional[Dict]:
        """纯Python解密消息
        
        企业微信加密流程：
        1. 每个消息有一个独立的AES-256-CBC密钥（encrypt_random_key）
        2. 这个AES密钥用RSA-OAEP加密（encrypt_random_key是RSA密文的base64）
        3. 消息正文用AES-256-CBC加密（encrypt_chat_msg是AES密文的base64）
        
        Args:
            encrypt_key: RSA加密后的AES密钥（base64）
            encrypt_msg: AES加密后的消息正文（base64）
        
        Returns:
            解密后的消息字典，None表示解密失败
        """
        if not self.private_key:
            return None
        
        try:
            # 1. RSA解密获取AES密钥
            encrypted_key = self.safe_b64decode(encrypt_key)
            aes_key = self.private_key.decrypt(
                encrypted_key,
                asym_padding.PKCS1v15()
            )
            
            # 2. AES-256-CBC解密消息正文
            encrypted_data = self.safe_b64decode(encrypt_msg)
            iv = encrypted_data[:16]
            ciphertext = encrypted_data[16:]
            
            cipher = Cipher(algorithms.AES(aes_key), modes.CBC(iv))
            decryptor = cipher.decryptor()
            padded_data = decryptor.update(ciphertext) + decryptor.finalize()
            
            # 3. 去除PKCS7填充
            unpadder = padding.PKCS7(128).unpadder()
            data = unpadder.update(padded_data) + unpadder.finalize()
            
            return json.loads(data.decode('utf-8'))
        except Exception as e:
            return None
    
    def parse_message(self, msg: Dict) -> Optional[Dict]:
        """解析消息为结构化格式"""
        try:
            msg_type = msg.get("msgtype", "")
            action = msg.get("action", "")
            
            # 消息内容
            content = ""
            if msg_type == "text":
                content = msg.get("text", {}).get("content", "")
            elif msg_type == "voice":
                content = "[语音消息]"
            elif msg_type == "image":
                content = "[图片消息]"
            elif msg_type == "file":
                content = f"[文件] {msg.get('file', {}).get('filename', '')}"
            elif msg_type == "link":
                content = f"[链接] {msg.get('link', {}).get('title', '')}"
            elif msg_type == "emotion":
                content = "[表情消息]"
            elif msg_type == "video":
                content = "[视频消息]"
            elif msg_type == "location":
                content = f"[位置] {msg.get('location', {}).get('label', '')}"
            elif msg_type == "doc_msg":
                content = "[文档消息]"
            elif msg_type == "redpacket":
                content = "[红包消息]"
            elif msg_type == "chatrecord":
                content = "[聊天记录]"
            
            # 时间转换
            msg_time = msg.get("msgtime", 0)
            time_str = ""
            if msg_time:
                try:
                    time_str = datetime.fromtimestamp(msg_time).strftime("%Y-%m-%d %H:%M:%S")
                except:
                    try:
                        time_str = datetime.fromtimestamp(msg_time / 1000).strftime("%Y-%m-%d %H:%M:%S")
                    except:
                        pass
            
            room_id = msg.get("roomid", "")
            from_id = msg.get("from", "")
            talker_id = msg.get("talkerid", "")
            
            # 群名称：从成员信息推断或使用room_id
            members = msg.get("member", [])
            group_name = self._get_group_name(room_id, from_id, members)
            
            # 用户名称
            user_name = from_id
            for m in members:
                if m.get("userid") == from_id:
                    user_name = m.get("name", from_id)
                    break
            
            return {
                "seq": msg.get("seq", 0),
                "msg_id": msg.get("msgid", ""),
                "msg_type": msg_type,
                "action": action,
                "room_id": room_id,
                "from_id": from_id,
                "talker_id": talker_id,
                "user": user_name,
                "msg_time": time_str,
                "content": content,
                "group_name": group_name
            }
        except:
            return None
    
    def _get_group_name(self, room_id: str, from_id: str, members: list) -> str:
        """获取群名称"""
        # 从历史消息中查找已有名称
        if self.output_file.exists():
            try:
                messages = json.loads(self.output_file.read_text(encoding='utf-8'))
                for m in messages:
                    if m.get("room_id") == room_id and m.get("group_name"):
                        if m["group_name"] != f"群_{room_id[:8]}":
                            return m["group_name"]
            except:
                pass
        
        # 从群成员中的客户名推断
        internal_keywords = ["@all", "woqutech", "沃趣"]
        customer_names = []
        for m in members:
            name = m.get("name", "")
            userid = m.get("userid", "")
            if name and not any(k in userid.lower() for k in internal_keywords):
                customer_names.append(name)
        
        if customer_names:
            return f"{customer_names[0]}&数据库服务支持"
        
        return f"群_{room_id[:8]}"
    
    def run(self):
        """执行一次拉取"""
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 🚀 开始拉取会话存档消息...")
        
        last_seq = self.get_last_seq()
        print(f"  当前seq: {last_seq}")
        
        # 1. 通过HTTP API拉取
        result = self.fetch_via_http(seq=last_seq)
        
        errcode = result.get("errcode", -1)
        if errcode != 0:
            print(f"  ❌ API错误: {result.get('errmsg', '')}")
            self.save_status(last_seq, error=result.get('errmsg', ''))
            return
        
        chat_data = result.get("chatdata", [])
        if not chat_data:
            print("  没有新消息")
            self.save_status(last_seq, new_messages=0)
            return
        
        print(f"  📥 拉取到 {len(chat_data)} 条加密消息")
        
        # 2. 加载已有消息
        existing = []
        if self.output_file.exists():
            try:
                existing = json.loads(self.output_file.read_text(encoding='utf-8'))
            except:
                pass
        
        existing_ids = {(m.get("msg_id", ""), m.get("seq", 0)) for m in existing}
        new_count = 0
        max_seq = last_seq
        
        # 3. 解密并存储
        for msg in chat_data:
            seq = msg.get("seq", 0)
            max_seq = max(max_seq, seq)
            
            encrypt_key = msg.get("encrypt_random_key", "")
            encrypt_msg = msg.get("encrypt_chat_msg", "")
            
            if encrypt_key and encrypt_msg and self.private_key:
                decrypted = self.decrypt_message(encrypt_key, encrypt_msg)
                if decrypted:
                    parsed = self.parse_message(decrypted)
                    if parsed:
                        msg_id = (parsed.get("msg_id", ""), parsed.get("seq", 0))
                        if msg_id not in existing_ids:
                            existing.append(parsed)
                            existing_ids.add(msg_id)
                            new_count += 1
        
        # 4. 保存
        self.output_file.write_text(
            json.dumps(existing, ensure_ascii=False, indent=2)
        )
        self.save_status(max_seq, new_messages=new_count, total_messages=len(existing))
        
        # 5. 输出统计
        print(f"  ✅ 成功解密 {new_count}/{len(chat_data)} 条新消息")
        print(f"  📍 当前seq: {max_seq}")
        print(f"  💾 共 {len(existing)} 条消息已存储")
        
        groups = set(m.get("group_name", "") for m in existing if m.get("group_name"))
        print(f"  🏷️ 涉及 {len(groups)} 个群")
        
        # 打印本次解密的消息预览
        if new_count > 0:
            print(f"\n  📋 解密预览（最近3条）:")
            count = 0
            for m in reversed(existing):
                if count >= 3:
                    break
                count += 1
                print(f"    [{m.get('group_name', '?')}] {m.get('user', '?')}: {m.get('content', '')[:60]}")


if __name__ == "__main__":
    config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "config", "config.json")
    collector = WeWorkFinanceCollector(config_path)
    collector.run()
