#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WorldTreeDocs 公共算法层（纯 Python 标准库）。

覆盖：
  * 变体 DES（LSB-first、PC2[35]=46、零填充+末字节长度）与 wire 编解码
  * 快对 / 作业帮的 antispam 握手、请求签名、128 字符 RC4 基础密钥
  * RC4、MD5、Java URLEncoder
  * SMS webhook inbox 读取（用于登录实测）

算法说明见 docs/kuaidui-zuoyebang/03-signatures.md。
"""
from __future__ import annotations

import base64
import hashlib
import re
import time
import urllib.parse
import urllib.request

# ---------------------------------------------------------------- MD5 / 编码

def md5h(data) -> str:
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.md5(data).hexdigest()


def java_encode(value: str) -> str:
    """Java URLEncoder: 空格 -> +, 保留 *-._, ~ -> %7E."""
    return urllib.parse.quote_plus(str(value), safe="*-._").replace("~", "%7E")


def b64_nopad_wrap(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


# ---------------------------------------------------------------- 变体 DES
# 表按 SO 内 uint32 数组原样（LSB-first）。PC2[35] = 46（标准为 47）。

_IP = (57,49,41,33,25,17,9,1,59,51,43,35,27,19,11,3,61,53,45,37,29,21,13,5,63,55,47,39,31,23,15,7,56,48,40,32,24,16,8,0,58,50,42,34,26,18,10,2,60,52,44,36,28,20,12,4,62,54,46,38,30,22,14,6)
_IP_INV = (39,7,47,15,55,23,63,31,38,6,46,14,54,22,62,30,37,5,45,13,53,21,61,29,36,4,44,12,52,20,60,28,35,3,43,11,51,19,59,27,34,2,42,10,50,18,58,26,33,1,41,9,49,17,57,25,32,0,40,8,48,16,56,24)
_E = (31,0,1,2,3,4,3,4,5,6,7,8,7,8,9,10,11,12,11,12,13,14,15,16,15,16,17,18,19,20,19,20,21,22,23,24,23,24,25,26,27,28,27,28,29,30,31,0)
_P = (15,6,19,20,28,11,27,16,0,14,22,25,4,17,30,9,1,7,23,13,31,26,2,8,18,12,29,5,21,10,3,24)
_PC1 = (56,48,40,32,24,16,8,0,57,49,41,33,25,17,9,1,58,50,42,34,26,18,10,2,59,51,43,35,62,54,46,38,30,22,14,6,61,53,45,37,29,21,13,5,60,52,44,36,28,20,12,4,27,19,11,3)
_PC2 = (13,16,10,23,0,4,2,27,14,5,20,9,22,18,11,3,25,7,15,6,26,19,12,1,40,51,30,36,46,54,29,39,50,44,32,46,43,48,38,55,33,52,45,41,49,35,28,31)
_SHIFTS = (1,1,2,2,2,2,2,2,1,2,2,2,2,2,2,1)
_SBOX = (
((14,4,13,1,2,15,11,8,3,10,6,12,5,9,0,7),(0,15,7,4,14,2,13,1,10,6,12,11,9,5,3,8),(4,1,14,8,13,6,2,11,15,12,9,7,3,10,5,0),(15,12,8,2,4,9,1,7,5,11,3,14,10,0,6,13)),
((15,1,8,14,6,11,3,4,9,7,2,13,12,0,5,10),(3,13,4,7,15,2,8,14,12,0,1,10,6,9,11,5),(0,14,7,11,10,4,13,1,5,8,12,6,9,3,2,15),(13,8,10,1,3,15,4,2,11,6,7,12,0,5,14,9)),
((10,0,9,14,6,3,15,5,1,13,12,7,11,4,2,8),(13,7,0,9,3,4,6,10,2,8,5,14,12,11,15,1),(13,6,4,9,8,15,3,0,11,1,2,12,5,10,14,7),(1,10,13,0,6,9,8,7,4,15,14,3,11,5,2,12)),
((7,13,14,3,0,6,9,10,1,2,8,5,11,12,4,15),(13,8,11,5,6,15,0,3,4,7,2,12,1,10,14,9),(10,6,9,0,12,11,7,13,15,1,3,14,5,2,8,4),(3,15,0,6,10,1,13,8,9,4,5,11,12,7,2,14)),
((2,12,4,1,7,10,11,6,8,5,3,15,13,0,14,9),(14,11,2,12,4,7,13,1,5,0,15,10,3,9,8,6),(4,2,1,11,10,13,7,8,15,9,12,5,6,3,0,14),(11,8,12,7,1,14,2,13,6,15,0,9,10,4,5,3)),
((12,1,10,15,9,2,6,8,0,13,3,4,14,7,5,11),(10,15,4,2,7,12,9,5,6,1,13,14,0,11,3,8),(9,14,15,5,2,8,12,3,7,0,4,10,1,13,11,6),(4,3,2,12,9,5,15,10,11,14,1,7,6,0,8,13)),
((4,11,2,14,15,0,8,13,3,12,9,7,5,10,6,1),(13,0,11,7,4,9,1,10,14,3,5,12,2,15,8,6),(1,4,11,13,12,3,7,14,10,15,6,8,0,5,9,2),(6,11,13,8,1,4,10,7,9,5,0,15,14,2,3,12)),
((13,2,8,4,6,15,11,1,10,9,3,14,5,0,12,7),(1,15,13,8,10,3,7,4,12,5,6,11,0,14,9,2),(7,11,4,1,9,12,14,2,0,6,10,13,15,3,5,8),(2,1,14,7,4,10,8,13,15,12,9,0,3,5,6,11)),
)


def _bits(data: bytes):
    return [(byte >> bit) & 1 for byte in data for bit in range(8)]


def _pack(bits):
    return bytes(sum(bits[offset + i] << i for i in range(8))
                 for offset in range(0, len(bits), 8))


def _subkeys(key: bytes):
    selected = [_bits(key)[i] for i in _PC1]
    left, right = selected[:28], selected[28:]
    out = []
    for shift in _SHIFTS:
        left = left[shift:] + left[:shift]
        right = right[shift:] + right[:shift]
        joined = left + right
        out.append([joined[i] for i in _PC2])
    return out


def _crypt_block(block: bytes, key: bytes, decrypt: bool = False) -> bytes:
    permuted = [_bits(block)[i] for i in _IP]
    left, right = permuted[:32], permuted[32:]
    keys = _subkeys(key)
    if decrypt:
        keys.reverse()
    for subkey in keys:
        expanded = [right[i] for i in _E]
        mixed = [a ^ b for a, b in zip(expanded, subkey)]
        substituted = []
        for box in range(8):
            chunk = mixed[box * 6:box * 6 + 6]
            row = chunk[0] * 2 + chunk[5]
            col = chunk[1] * 8 + chunk[2] * 4 + chunk[3] * 2 + chunk[4]
            value = _SBOX[box][row][col]
            substituted.extend((value >> bit) & 1 for bit in (3, 2, 1, 0))
        transformed = [substituted[i] for i in _P]
        left, right = right, [a ^ b for a, b in zip(left, transformed)]
    return _pack([(right + left)[i] for i in _IP_INV])


def des_encrypt(clear: bytes, key: bytes) -> bytes:
    n = 8 - len(clear) % 8
    padded = clear + b"\x00" * (n - 1) + bytes([n])
    return b"".join(_crypt_block(padded[i:i + 8], key) for i in range(0, len(padded), 8))


def des_decrypt(cipher: bytes, key: bytes) -> bytes:
    clear = b"".join(_crypt_block(cipher[i:i + 8], key, True) for i in range(0, len(cipher), 8))
    n = clear[-1]
    if not 1 <= n <= 8 or clear[-n:-1] != b"\x00" * (n - 1):
        raise ValueError("bad padding")
    return clear[:-n]


def _rev4(n: int) -> int:
    return ((n & 1) << 3) | ((n & 2) << 1) | ((n & 4) >> 1) | ((n & 8) >> 3)


def encode_wire(data: bytes) -> str:
    return "".join(f"{_rev4(v & 15):02x}{_rev4(v >> 4):02x}" for v in data)


def decode_wire(text: str) -> bytes:
    out = bytearray()
    for i in range(0, len(text), 4):
        a, b = int(text[i:i + 2], 16), int(text[i + 2:i + 4], 16)
        out.append(_rev4(a) | (_rev4(b) << 4))
    return bytes(out)


# ---------------------------------------------------------------- 握手 / 签名

PREFIX = "8&%d*"
INIT_KEY = b"@fG2SuLA"


def make_sign_a(cuid: str, cert_hex: str, nonce: str) -> str:
    plain = PREFIX.encode() + b"##" + nonce.encode() + b"##" + md5h(cert_hex).encode() + b"##" + cuid.encode()
    return encode_wire(des_encrypt(plain, INIT_KEY))


def parse_sign_b(sign_a: str, sign_b: str, cuid: str, cert_hex: str) -> str:
    plain = des_decrypt(decode_wire(sign_a), INIT_KEY)
    nonce = plain[7:17].decode()
    if plain[19:51].decode() != md5h(cert_hex):
        raise ValueError("signA certificate mismatch")
    if plain[53:].decode() != cuid:
        raise ValueError("signA cuid mismatch")
    b = des_decrypt(decode_wire(sign_b), (nonce[:5] + "#G4").encode())
    if len(b) != 22 or b[:10] != nonce.encode():
        raise ValueError("signB layout mismatch")
    return b[12:22].decode()


def request_sign(pairs, token: str, t_seconds: int, kakor_ms: int) -> str:
    items = list(pairs) + [f"_t_={t_seconds}", f"kakorrhaphiophobia={kakor_ms}"]
    ordered = sorted(items, key=lambda s: s.encode("utf-16-be", "surrogatepass"))
    payload = base64.b64encode("".join(ordered).encode("utf-8")).decode("ascii")
    core = md5h(f"{PREFIX}[{md5h(token)}]@{payload}")
    return f"{core}&_t_={t_seconds}&kakorrhaphiophobia={kakor_ms}"


def _swap_ends(data, n):
    a = list(data)
    for i in range(n):
        a[i], a[-1 - i] = a[-1 - i], a[i]
    return "".join(a)


def rc4_key(vc: str, token: str) -> str:
    first = md5h("@#AIjd83#@6B")
    second = md5h(str(vc))
    third = _swap_ends(md5h(f"[{token}]@"), 15)
    combined = _swap_ends(first + second + third, 3)
    return _swap_ends(combined + md5h(combined), 60)


def rc4(data: bytes, key) -> bytes:
    if isinstance(key, str):
        key = key.encode()
    state = list(range(256))
    j = 0
    for i in range(256):
        j = (j + state[i] + key[i % len(key)]) & 255
        state[i], state[j] = state[j], state[i]
    i = j = 0
    out = bytearray()
    for byte in data:
        i = (i + 1) & 255
        j = (j + state[i]) & 255
        state[i], state[j] = state[j], state[i]
        out.append(byte ^ state[(state[i] + state[j]) & 255])
    return bytes(out)


# ---------------------------------------------------------------- 图片预处理

def prepare_image(data: bytes, max_side: int = 1440, quality: int = 90) -> bytes:
    """按官方客户端行为做最小本地预处理：EXIF 方向校正 + 最长边降采样 + JPEG(q=90)。

    不做裁切 / 透视 / 去倾斜（官方客户端同样不做，几何校正交给服务端）。
    缺少 Pillow 时原样返回。
    """
    try:
        from PIL import Image, ImageOps
        import io
    except ImportError:
        return data
    img = Image.open(io.BytesIO(data))
    img = ImageOps.exif_transpose(img)
    if img.mode != "RGB":
        img = img.convert("RGB")
    img.thumbnail((max_side, max_side))
    out = io.BytesIO()
    img.save(out, "JPEG", quality=quality)
    return out.getvalue()


# ---------------------------------------------------------------- SMS inbox

def fetch_inbox(url: str, user: str, password: str, timeout: int = 15) -> str:
    req = urllib.request.Request(url)
    token = base64.b64encode(f"{user}:{password}".encode()).decode()
    req.add_header("Authorization", "Basic " + token)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "replace")


def extract_codes(text: str):
    """返回 [(code, snippet)]，按页面顺序（新→旧）。snippet 已压缩空白。"""
    out = []
    for m in re.finditer(r"(验证码[是为：:\s]*(\d{4,6})|(\d{4,6})\s*[，,]?\s*(?:\d+\s*分钟内有效|有效期))", text):
        code = m.group(2) or m.group(3)
        start = max(0, m.start() - 240)
        snippet = re.sub(r"\s+", " ", text[start:m.end() + 60])
        out.append((code, snippet))
    return out


def wait_for_code(inbox_url: str, user: str, password: str, keyword: str,
                  timeout: int = 120, poll: int = 3, old_text: str = ""):
    """轮询 inbox，返回 old_text 中未出现过、且包含 keyword 的验证码。"""
    deadline = time.time() + timeout
    seen_codes = {code for code, _ in extract_codes(old_text)}
    while time.time() < deadline:
        text = fetch_inbox(inbox_url, user, password)
        for code, snippet in extract_codes(text):
            if code not in seen_codes and keyword in snippet:
                return code, snippet
        time.sleep(poll)
    return None, ""
