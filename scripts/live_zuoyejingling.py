#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""作业精灵 v5 实测脚本：签名 → 书目详情 → 分组搜索 → 书名搜索 → 答案。

对应文档：docs/zuoyejingling/01-zuoyejingling.md（E-ZYJL-01/02/03/04）
用法：
  python3 scripts/live_zuoyejingling.py
  python3 scripts/live_zuoyejingling.py --book 00006060210000000010 --word 实验班
  python3 scripts/live_zuoyejingling.py --cookie 'WrQz_f8d5_saltkey=…; WrQz_f8d5_auth=…'
  python3 scripts/live_zuoyejingling.py --answer-id 344435

依赖：Python 3.9+，AES 用 cryptography（或 pycryptodome）。
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import sys
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

HOST = "http://handler.1010pic.com"
SIGN_KEY = "HSud8%tdFe9k@we5a-a9H&d3*i)k_@dYK9$b1!%eR7kFg8R9#21Hd9@1T"
AES_KEY = b"dGskdP(@6Ty2Ks*9"
AES_IV = b"7632870983764590"
UA = "okhttp/3.8.1"


def aes_decrypt(raw: bytes) -> str:
    data = base64.b64decode(raw)
    try:
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
        dec = Cipher(algorithms.AES(AES_KEY), modes.CBC(AES_IV)).decryptor()
        out = dec.update(data) + dec.finalize()
    except ImportError:
        from Crypto.Cipher import AES
        out = AES.new(AES_KEY, AES.MODE_CBC, AES_IV).decrypt(data)
    return out[:-out[-1]].decode("utf-8", "replace")


def call(path: str, cookie: str | None = None, timeout: int = 20) -> dict:
    url = HOST + path
    uid = uuid.uuid4().hex
    now = int(time.time())
    sign = hashlib.md5((url + SIGN_KEY + uid + str(now)).encode()).hexdigest()
    headers = {
        "VERA": "796", "UUID": uid, "SIGN": sign, "TIME": str(now),
        "CHANNEL": "xiaomi", "SDKVERSION": "27", "User-Agent": UA,
    }
    if cookie:
        headers["Cookie"] = cookie
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
    try:
        return json.loads(aes_decrypt(raw))
    except Exception:
        return {"_raw": raw.decode("utf-8", "replace")[:300]}


def main() -> int:
    ap = argparse.ArgumentParser(description="作业精灵 v5 实测脚本")
    ap.add_argument("--book", default="00006060210000000010")
    ap.add_argument("--word", default="实验班")
    ap.add_argument("--groupby", default="grade", choices=["grade", "subject", "version"])
    ap.add_argument("--page", default="1")
    ap.add_argument("--answer-id", default="344435")
    ap.add_argument("--cookie", help="登录 Cookie（搜索 / 答案接口需要）")
    args = ap.parse_args()

    ok = True
    print("[1] 书目详情（E-ZYJL-01）...")
    try:
        r = call(f"/api/v5/book/detail/{args.book}")
        if r.get("code") == 0:
            info = r["result"]["info"]
            print(f"    ✅ {info.get('bookname')} / {info.get('grade_name')} / "
                  f"{info.get('subject_name')} / {info.get('version_name')}")
        else:
            print(f"    ❌ code={r.get('code')} msg={r.get('msg')}")
            ok = False
    except Exception as exc:
        print(f"    ❌ {exc}")
        ok = False

    print("[2] 分组搜索（E-ZYJL-02）...")
    try:
        word = urllib.parse.quote(args.word)
        r = call(f"/api/v5/search/onlybookgroupby?word={word}&groupby={args.groupby}")
        if r.get("code") == 0:
            print(f"    ✅ {len(r.get('result') or [])} 组，首项={str((r.get('result') or [])[:1])[:80]}")
        else:
            print(f"    ❌ code={r.get('code')} msg={r.get('msg')}")
            ok = False
    except Exception as exc:
        print(f"    ❌ {exc}")
        ok = False

    print("[3] 书名搜索（E-ZYJL-03）...")
    try:
        word = urllib.parse.quote(args.word)
        r = call(f"/api/v5/search/onlybook/v3?page={args.page}&word={word}", cookie=args.cookie)
        if r.get("code") == 0:
            print(f"    ✅ code=0 keys={list((r.get('result') or {}).keys())[:6]}")
        else:
            print(f"    ⚠️ code={r.get('code')} msg={r.get('msg')}（需登录 Cookie）")
    except Exception as exc:
        print(f"    ⚠️ {exc}")

    print("[4] 答案列表（E-ZYJL-04）...")
    try:
        r = call(f"/api/v5/book/answer_v2/{args.answer_id}/0", cookie=args.cookie)
        if r.get("code") == 0:
            print(f"    ✅ code=0 result_type={type(r.get('result')).__name__}")
        else:
            print(f"    ⚠️ code={r.get('code')} msg={r.get('msg')}（需登录 Cookie）")
    except Exception as exc:
        print(f"    ⚠️ {exc}")

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
