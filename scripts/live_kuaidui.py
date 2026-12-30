#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""快对 6.98.0 实测脚本：antispam 初始化 → 短信登录 → 会话校验 → 书籍答案。

对应文档：docs/kuaidui-zuoyebang/01-kuaidui.md（E-KD-01/02/05/06/07）
用法：
  python3 scripts/live_kuaidui.py                       # 仅初始化
  python3 scripts/live_kuaidui.py --send-sms --phone 18674211622 --code 1234
  python3 scripts/live_kuaidui.py --send-sms --phone 18674211622 \
      --sms-url http://server.344977.xyz:3008/ --sms-user tester --sms-pass PASS
  python3 scripts/live_kuaidui.py --session /tmp/kd_session.json --book <32hex>

退出码：0 全部通过；1 有失败项；2 参数错误。
"""
from __future__ import annotations

import argparse
import base64
import gzip
import http.client
import json
import secrets
import ssl
import string
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wt_common as wt  # noqa: E402

HOST = "https://www.kuaiduizuoye.com"
UA = ("Mozilla/5.0 (Linux; Android 11; ProtocolTest Build/TEST; wv) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Version/4.0 Chrome/83.0.4103.106 Mobile Safari/537.36")
CERT = (Path(__file__).resolve().parent / "assets" / "kuaidui_cert.hex").read_text().strip()
APP_TOKEN = "1_XPXQH3c5HRPtFHkSwi3sCCURmT25QfxM"
VC = "1690"


def new_common(cuid: str) -> dict[str, str]:
    return {
        "cuid": cuid, "token": APP_TOKEN, "vc": VC, "vcname": "6.98.0",
        "channel": "10003e4", "os": "android", "sdk": "30", "device": "ProtocolTest",
        "pkgName": "com.kuaiduizuoye.scan", "appId": "scancode", "operatorid": "",
        "osVersion": "11", "brand": "ProtocolTest", "abis": "0", "appBit": "32", "isPad": "0",
    }


def post(host: str, path: str, body: str, cookie: str = "", dp_ticket: str = "") -> dict:
    conn = http.client.HTTPSConnection(host.replace("https://", ""), timeout=30,
                                       context=ssl.create_default_context())
    try:
        conn.request("POST", path, body=body.encode(), headers={
            "User-Agent": UA, "Cookie": cookie, "Dp-Ticket": dp_ticket,
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "Accept-Encoding": "identity", "X-Wap-Proxy-Cookie": "none",
        })
        resp = conn.getresponse()
        raw = resp.read(2_000_001)
        if len(raw) > 2_000_000:
            raise ValueError("response too large")
        if resp.status != 200:
            raise RuntimeError(f"HTTP {resp.status}")
        return json.loads(raw.decode("utf-8"))
    finally:
        conn.close()


def unwrap(envelope: dict) -> tuple[int, str, dict]:
    code = envelope.get("errNo", envelope.get("errno", -1))
    return int(code), envelope.get("errstr", ""), envelope


def initialize():
    cuid = uuid.uuid4().hex.upper() + "|0"
    common = new_common(cuid)
    nonce = "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(10))
    sign_a = wt.make_sign_a(cuid, CERT, nonce)
    body = "&".join(wt.java_encode(k) + "=" + wt.java_encode(v)
                    for k, v in {**common, "data": sign_a}.items())
    reply = post(HOST, "/napi/user/antispam", body)
    code, errstr, _ = unwrap(reply)
    if code != 0:
        raise RuntimeError(f"antispam failed: errNo={code} {errstr}")
    token = wt.parse_sign_b(sign_a, reply["data"]["data"], cuid, CERT)
    return {"common": common, "token": token, "kakor": int(time.monotonic() * 1000)}


def signed_body(values: dict[str, str], token: str, kakor: int) -> str:
    secs = int(time.time())
    sign = wt.request_sign([k + "=" + v for k, v in values.items()], token, secs, kakor)
    return "&" + "&".join(wt.java_encode(k) + "=" + wt.java_encode(v)
                          for k, v in values.items()) + "&sign=" + sign


def decode_field_text(text: str, key: str) -> str:
    try:
        raw = base64.b64decode(text + "=" * (-len(text) % 4), validate=True)
    except Exception:
        return text
    raw = wt.rc4(raw, key)
    try:
        raw = gzip.decompress(raw)
    except OSError:
        pass
    return raw.decode("utf-8", "replace")


def request(session: dict, host: str, path: str, params: dict, encrypted: bool = False,
            kduss: str | None = None) -> dict:
    common, token, kakor = session["common"], session["token"], session["kakor"]
    key = wt.rc4_key(VC, token)
    if encrypted:
        inner = "&" + "&".join(k + "=" + wt.java_encode(str(v)) for k, v in params.items())
        params = {"data": wt.b64_nopad_wrap(wt.rc4(inner.encode(), key))}
    values = {**common, **{k: str(v) for k, v in params.items()}, "nt": "wifi"}
    cookie = "cuid=" + wt.java_encode(values["cuid"])
    if kduss:
        cookie += "; KDUSS=" + wt.java_encode(kduss)
    reply = post(host, path, signed_body(values, token, kakor), cookie=cookie)
    code, errstr, envelope = unwrap(reply)
    if code != 0:
        raise RuntimeError(f"errNo={code} {errstr}")
    data = envelope.get("data")
    if isinstance(data, str):
        try:
            data = json.loads(decode_field_text(data, key))
        except Exception:
            pass
    return {"data": data, "envelope": envelope}


def send_sms(session: dict, phone: str):
    return request(session, "https://passport.kuaiduizuoye.com",
                   "/session/submit/tokengettokenv2", {"phone": phone})


def login(session: dict, phone: str, code: str) -> str:
    r = request(session, HOST, "/session/submit/tokenloginv2",
                {"phone": phone, "tokenCode": code, "inviteCode": "", "idfa": "",
                 "yongsterStatus": 0})
    kduss = r["data"].get("kduss") if isinstance(r["data"], dict) else None
    if not kduss:
        raise RuntimeError("login response missing kduss")
    return kduss


def check_session(session: dict, kduss: str) -> bool:
    r = request(session, HOST, "/kdcore/user/userinfov3",
                {"getAchievement": 0, "isHitCoupon": 0, "scenePage": "other"},
                encrypted=True, kduss=kduss)
    data = r["data"] if isinstance(r["data"], dict) else {}
    return bool(data.get("uid") or data.get("userId"))


def book_search(session: dict, kduss: str | None, book_id: str) -> dict:
    key = wt.rc4_key(VC, session["token"])
    order = ["bookId", "ticket", "randStr", "isXposed", "isEmulator",
             "isHitDayup", "grade", "resolution"]
    vals = {"bookId": book_id, "ticket": "", "randStr": "", "isXposed": "0",
            "isEmulator": "0", "isHitDayup": "0", "grade": "0", "resolution": ""}
    inner = "&" + "&".join(k + "=" + wt.java_encode(vals[k]) for k in order)
    data = wt.b64_nopad_wrap(wt.rc4(inner.encode(), key))
    return request(session, HOST, "/search/submit/booksearch", {"data": data}, kduss=kduss)


def main() -> int:
    ap = argparse.ArgumentParser(description="快对 6.98.0 实测脚本")
    ap.add_argument("--send-sms", action="store_true", help="发送短信验证码")
    ap.add_argument("--phone", help="11 位手机号")
    ap.add_argument("--code", help="短信验证码（不自动轮询 inbox）")
    ap.add_argument("--sms-url", default="http://server.344977.xyz:3008/")
    ap.add_argument("--sms-user", default="tester")
    ap.add_argument("--sms-pass", default="")
    ap.add_argument("--sms-keyword", default="快对")
    ap.add_argument("--sms-timeout", type=int, default=120)
    ap.add_argument("--session", help="保存/读取会话 JSON")
    ap.add_argument("--book", help="书籍 32 位 hex（booksearch 实测）")
    args = ap.parse_args()

    ok = True
    print("[1] antispam 初始化（E-KD-01）...")
    try:
        session = initialize()
        print(f"    ✅ token={session['token']} (len={len(session['token'])}) cuid={session['common']['cuid'][:8]}…")
    except Exception as exc:
        print(f"    ❌ {exc}")
        return 1

    kduss = None
    if args.session and not args.send_sms and not args.code and Path(args.session).exists():
        try:
            saved = json.loads(Path(args.session).read_text())
            kduss = saved.get("kduss")
            print("[*] 已读取会话文件")
        except Exception:
            pass

    if args.send_sms:
        if not args.phone:
            print("    ❌ --send-sms 需要 --phone")
            return 2
        print("[2] 发送短信（E-KD-05）...")
        old_text = ""
        if args.sms_pass:
            try:
                old_text = wt.fetch_inbox(args.sms_url, args.sms_user, args.sms_pass)
            except Exception:
                old_text = ""
        try:
            send_sms(session, args.phone)
            print("    ✅ 已请求发送")
        except Exception as exc:
            print(f"    ⚠️ {exc}")
            ok = False
    else:
        old_text = ""

    if args.code or (args.send_sms and args.phone):
        code = args.code
        if not code:
            print("[3] 轮询短信 inbox ...")
            if not args.sms_pass:
                print("    ❌ 需要 --sms-pass 或 --code")
                return 2
            code, snippet = wt.wait_for_code(args.sms_url, args.sms_user, args.sms_pass,
                                             args.sms_keyword, timeout=args.sms_timeout,
                                             old_text=old_text)
            if not code:
                print("    ❌ 未收到验证码")
                return 1
            print(f"    ✅ 收到验证码 {code}（{snippet.strip()[:60]}…）")
        print("[4] 短信登录（E-KD-06）...")
        try:
            kduss = login(session, args.phone, code)
            print(f"    ✅ kduss len={len(kduss)}")
        except Exception as exc:
            print(f"    ❌ {exc}")
            return 1

    if kduss:
        print("[5] 会话校验（E-KD-07）...")
        try:
            print(f"    ✅ check_session={check_session(session, kduss)}")
        except Exception as exc:
            print(f"    ⚠️ {exc}")
            ok = False
        if args.session:
            Path(args.session).write_text(json.dumps({**session, "kduss": kduss}, ensure_ascii=False))
            print(f"    会话已写入 {args.session}（仅本地，勿提交）")

    if args.book:
        print("[6] 书籍答案（E-KD-02）...")
        try:
            r = book_search(session, kduss, args.book)
            data = r["data"]
            if isinstance(data, dict):
                print(f"    ✅ name={data.get('name')} answerList={len(data.get('answerList', []))}")
            else:
                print(f"    ✅ data={str(data)[:120]}")
        except Exception as exc:
            print(f"    ⚠️ {exc}")

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
