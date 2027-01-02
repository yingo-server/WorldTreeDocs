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


def single_search(session: dict, image: bytes, *, grade: int = 0, ref: int = 2,
                  referer: int = 0, source: str = "home") -> dict:
    """快对单题拍照搜题（E-KD-03）：multipart，图片字段 image，签名为普通参数签名。"""
    from_map = {"home": "homePage", "overScreen": "overScreen",
                "historyResult": "historyResult", "history_result_again": "historyResult"}
    values = {
        "picMD5": wt.md5h(image).upper(), "shumei": "", "ref": str(ref),
        "pageExtraInfo": "", "referer": str(referer), "isStudentMode": "1",
        "grade": str(grade), "from": from_map.get(source, "otherPage"), "abtest": "",
    }
    for k, v in session["common"].items():
        if k not in ("sign", "nt", "_t_", "kakorrhaphiophobia") and k not in values:
            values[k] = v
    values["nt"] = "wifi"
    secs = int(time.time())
    signed = wt.request_sign([k + "=" + v for k, v in values.items()], session["token"],
                             secs, session["kakor"])
    parts = signed.split("&")
    fields = list(values.items()) + [("sign", parts[0])]
    fields += [tuple(part.split("=", 1)) for part in parts[1:]]
    boundary = "----wt-kd-" + uuid.uuid4().hex
    body = bytearray()
    body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"image\"\r\n"
             "Content-Type: application/octet-stream\r\nContent-Transfer-Encoding: binary\r\n\r\n").encode()
    body += image + b"\r\n"
    for k, v in fields:
        body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n"
                 "Content-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: 8bit\r\n\r\n").encode()
        body += v.encode("utf-8") + b"\r\n"
    body += f"--{boundary}--\r\n".encode()
    conn = http.client.HTTPSConnection("www.kuaiduizuoye.com", timeout=45,
                                       context=ssl.create_default_context())
    try:
        conn.request("POST", "/picsearch/submit/singlesearch", body=bytes(body), headers={
            "User-Agent": UA, "Cookie": "cuid=" + wt.java_encode(values["cuid"]),
            "Content-Type": "multipart/form-data; boundary=" + boundary,
            "Accept-Encoding": "identity", "X-Wap-Proxy-Cookie": "none",
        })
        resp = conn.getresponse()
        raw = resp.read(4_000_001)
        if resp.status != 200:
            raise RuntimeError(f"HTTP {resp.status}")
        envelope = json.loads(raw.decode("utf-8"))
    finally:
        conn.close()
    code = envelope.get("errNo", envelope.get("errno", -1))
    if code != 0:
        raise RuntimeError(f"errNo={code} {envelope.get('errstr', '')}")
    return envelope.get("data") or {}


def decode_single(data: dict, key: str) -> dict:
    """按 6.98.0 规则解 answers：tids/mainPageInfo 两层 RC4 + 可选 gzip。"""
    answers = data.get("answers") or {}
    gz = answers.get("gzip") == 1

    def field(text, k=None):
        if not text:
            return ""
        try:
            raw = base64.b64decode(text + "=" * (-len(text) % 4))
        except Exception:
            return text
        if k:
            raw = wt.rc4(raw, k)
        if gz:
            try:
                raw = gzip.decompress(raw)
            except OSError:
                pass
        return raw.decode("utf-8", "replace")

    if data.get("encode") == 1:
        answers["tids"] = [field(t) for t in answers.get("tids", [])]
        answers["mainPageInfo"] = [field(p) for p in answers.get("mainPageInfo", [])]
    elif answers.get("encryption") == 1:
        tids = [field(t, key) for t in answers.get("tids", [])]
        pages = []
        for i, p in enumerate(answers.get("mainPageInfo", [])):
            sub = tids[i] if i < len(tids) else ""
            pages.append(field(field(p, sub), key))
        answers["tids"] = tids
        answers["mainPageInfo"] = pages
    else:
        answers["tids"] = [field(t, key) for t in answers.get("tids", [])]
        answers["mainPageInfo"] = [field(p, key) for p in answers.get("mainPageInfo", [])]
    return answers


def book_search(session: dict, kduss: str | None, book_id: str) -> dict:
    key = wt.rc4_key(VC, session["token"])
    order = ["bookId", "ticket", "randStr", "isXposed", "isEmulator",
             "isHitDayup", "grade", "resolution"]
    vals = {"bookId": book_id, "ticket": "", "randStr": "", "isXposed": "0",
            "isEmulator": "0", "isHitDayup": "0", "grade": "0", "resolution": ""}
    inner = "&" + "&".join(k + "=" + wt.java_encode(vals[k]) for k in order)
    data = wt.b64_nopad_wrap(wt.rc4(inner.encode(), key))
    return request(session, HOST, "/search/submit/booksearch", {"data": data}, kduss=kduss)


def page_url(session: dict, kduss: str | None, book_id: str, page_no: int) -> str:
    """新版 0.4.0 管道：/kdtools/book/downloadanswer（匿名可用）。

    业务字段直接进签名列表（不加密），响应 imageUrl 用 128 字符 RC4 key 解密。
    """
    # 注意：带 KDUSS 且账号无权益会返回 errNo 909017；downloadanswer 一律匿名调用。
    r = request(session, HOST, "/kdtools/book/downloadanswer",
                {"bookId": book_id, "pageNo": str(page_no)}, kduss=None)
    data = r["data"]
    enc = data.get("imageUrl") if isinstance(data, dict) else None
    if not enc:
        raise RuntimeError(f"no imageUrl: {str(data)[:120]}")
    key = wt.rc4_key(VC, session["token"])
    url = wt.rc4(base64.b64decode(enc), key).decode("utf-8", "replace")
    return url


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
    ap.add_argument("--page", type=int, help="整本答案页码（0 基，走 /kdtools/book/downloadanswer）")
    ap.add_argument("--count", action="store_true", help="探测整本答案页数")
    ap.add_argument("--search-image", help="单题搜题图片路径（E-KD-03）")
    ap.add_argument("--grade", type=int, default=0, help="年级（单题/书籍）")
    ap.add_argument("--out", help="把单题搜题原始结果写入 JSON")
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

    if args.search_image:
        print("[9] 单题搜题（E-KD-03）...")
        try:
            raw = wt.prepare_image(Path(args.search_image).read_bytes())
            data = single_search(session, raw, grade=args.grade)
            info = data.get("searchInfo") or {}
            pic = data.get("picture") or {}
            answers = decode_single(data, wt.rc4_key(VC, session["token"]))
            print(f"    ✅ subject={info.get('subjectName')} count={answers.get('count')} "
                  f"rotateAngle={data.get('rotateAngle')} picture={pic.get('url', '')[:80]}")
            for i, page in enumerate(answers.get("mainPageInfo", [])[:3]):
                print(f"    result[{i}] len={len(str(page))} head={str(page)[:100]}")
            if args.out:
                Path(args.out).write_text(json.dumps({"raw": data, "decoded": answers},
                                                     ensure_ascii=False, indent=2))
                print(f"    原始结果已写入 {args.out}")
        except Exception as exc:
            print(f"    ❌ {exc}")
            ok = False

    if args.book and args.page is not None:
        print(f"[7] 整本答案第 {args.page} 页（E-KD-08）...")
        try:
            url = page_url(session, kduss, args.book, args.page)
            print(f"    ✅ {url}")
        except Exception as exc:
            print(f"    ❌ {exc}")
            ok = False

    if args.book and args.count:
        print("[8] 整本页数探测（E-KD-08，匿名）...")
        try:
            def has_page(n):
                try:
                    page_url(session, kduss, args.book, n)
                    return True
                except Exception as exc:
                    if str(exc).startswith("errNo=1 "):
                        return False
                    raise
            low = 0
            for probe in (0, 1, 2, 3, 6, 10, 15, 20, 30, 40, 60, 80, 100, 150, 200):
                if not has_page(probe):
                    break
                low = probe
            high = low
            while has_page(high):
                low, high = high, high * 2 or 1
            while high - low > 1:
                mid = (low + high) // 2
                if has_page(mid):
                    low = mid
                else:
                    high = mid
            print(f"    ✅ 最后可访问页索引={low}，页数={low + 1}")
        except Exception as exc:
            print(f"    ⚠️ {exc}")

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
