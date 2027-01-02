#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""作业帮 14.53.0 / 14.47.2 实测脚本：antispam 握手 → 单题搜题 → 短信登录。

对应文档：docs/kuaidui-zuoyebang/02-zuoyebang.md（E-ZYB-01/02/05/06/07/08/09）
用法：
  python3 scripts/live_zuoyebang.py                        # 握手 + 搜题
  python3 scripts/live_zuoyebang.py --image q.jpg
  python3 scripts/live_zuoyebang.py --send-sms --phone 18674211622 \
      --sms-url http://server.344977.xyz:3008/ --sms-user tester --sms-pass PASS
  python3 scripts/live_zuoyebang.py --send-sms --phone 18674211622 --code 123456

退出码：0 全部通过；1 有失败项；2 参数错误。
"""
from __future__ import annotations

import argparse
import base64
import gzip
import io
import json
import re
import secrets
import string
import sys
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wt_common as wt  # noqa: E402

HOST = "pluto.zuoyebang.com"
SEARCH_HOST = "aisearch.zuoyebang.com"
PASSPORT_HOST = "passport.zybang.com"
NAPI_HOST = "napi.zybang.com"
CERT = (Path(__file__).resolve().parent / "assets" / "zuoyebang_cert.hex").read_text().strip()
APP_TOKEN = "1_XPXQH3c5HRPtFHkSwi3sCCURmT25QfxM"
VC = "2740"
VCNAME = "14.47.2"
UA_ZYB = "Mozilla/5.0 (Linux; Android 12; Pixel 6) zyb/14.53.0"
PHONE_ALPHABET = "BvDzrt4PE3ykMuGFa92whK1-l5CS0bR8nmH_ciZIedLsUTOfqVgWAXjNJ76QopxY"
STD_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"


def encode_phone(phone: str) -> str:
    b64 = base64.b64encode(phone.encode()).decode()
    return "".join(c if c == "=" else PHONE_ALPHABET[STD_ALPHABET.index(c)] for c in b64)


def http_post(url: str, body: bytes, content_type: str, headers: dict | None = None,
              timeout: int = 45) -> dict:
    hdr = {"User-Agent": UA_ZYB, "X-Wap-Proxy-Cookie": "none", "Content-Type": content_type}
    hdr.update(headers or {})
    req = urllib.request.Request(url, data=body, headers=hdr, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
    return json.loads(raw.decode("utf-8"))


def handshake() -> dict:
    cuid = uuid.uuid4().hex.upper() + "|0"
    common = {
        "cuid": cuid, "channel": "official", "token": APP_TOKEN, "vc": "2810",
        "vcname": "14.53.0", "os": "android", "sdk": "31", "device": "Pixel 6",
        "pkgName": "com.baidu.homework", "appId": "homework", "androidVersion": "12",
    }
    nonce = "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(10))
    sign_a = wt.make_sign_a(cuid, CERT, nonce)
    body = urllib.parse.urlencode({**common, "data": sign_a}).encode()
    reply = http_post(f"https://{HOST}/pluto/app/antispam", body,
                      "application/x-www-form-urlencoded; charset=UTF-8")
    if reply.get("errNo") != 0:
        raise RuntimeError(f"antispam failed: {reply}")
    token = wt.parse_sign_b(sign_a, reply["data"]["data"], cuid, CERT)
    return {"common": common, "token": token, "cuid": cuid,
            "kakor": int(time.monotonic() * 1000)}


def zyb_post(session: dict, host: str, path: str, business: dict,
             zybuss: str | None = None, signed: bool = True) -> dict:
    common = {
        "cuid": session["cuid"], "channel": "bb", "token": APP_TOKEN, "vc": VC,
        "vcname": VCNAME, "os": "android", "sdk": "33", "device": "Pixel 6",
        "pkgName": "com.baidu.homework", "did": "", "operatorid": "",
        "feSkinName": "skin-gray", "dayivc": "65", "zbkvc": "970", "province": "",
        "city": "", "area": "", "appId": "homework", "hybrid": "1",
        "personalRecommendNA": "1",
    }
    params = dict(business)
    for key, value in common.items():
        params.setdefault(key, value)
    if signed:
        t = int(time.time())
        kak = session["kakor"]
        pairs = [f"{k}={v}" for k, v in params.items()] + [f"_t_={t}", f"kakorrhaphiophobia={kak}"]
        payload = base64.b64encode("".join(sorted(pairs)).encode()).decode()
        params["sign"] = wt.md5h(f"8&%d*[{wt.md5h(session['token'])}]@{payload}")
        params["_t_"] = str(t)
        params["kakorrhaphiophobia"] = str(kak)
    body = urllib.parse.urlencode(params).encode()
    headers = {
        "zyb-cuid": session["cuid"], "zyb-did": "", "zyb-adid": "",
        "na__zyb_source__": "homework",
        "X-Zyb-Trace-Id": "0:0:0:1",
        "X-Zyb-Trace-T": str(int(time.time() * 1000)),
    }
    if zybuss:
        headers["Cookie"] = "ZYBUSS=" + zybuss
    return http_post(f"https://{host}{path}", body,
                     "application/x-www-form-urlencoded; charset=UTF-8", headers)


def make_test_image() -> bytes:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        raise SystemExit("需要 Pillow 或 --image")
    img = Image.new("RGB", (640, 240), "white")
    draw = ImageDraw.Draw(img)
    draw.text((60, 80), "1 + 1 = ?", fill="black")
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=90)
    return buf.getvalue()


def search(session: dict, image: bytes) -> dict:
    common = session["common"]
    now_ms = int(time.time() * 1000)
    params = {
        **common, "ref": "2", "logid": "-1", "bookId": "0", "isFirst": "0",
        "picMD5": wt.md5h(image), "thirdChannel": "", "wholeExtraInfo": "",
        "userType": "0", "shouldDetectMulti": "0", "referer": "0", "isNewFePage": "0",
        "ext": "", "extraMsg": "", "college": "", "gradeId": "0",
        "sessionID": uuid.uuid4().hex, "feSkin": "1", "aiTabStatus": "",
        "upspeed": "", "dwspeed": "", "etid": "", "abtest": "", "refererSid": "",
        "firstActTime": str(now_ms), "isMultiImage": "0",
        "_t_": str(int(time.time())), "kakorrhaphiophobia": str(int(time.monotonic() * 1000)),
    }
    canonical = "".join(sorted(f"{k}={v}" for k, v in params.items()))
    payload = base64.b64encode(canonical.encode()).decode()
    params["sign"] = wt.md5h(f"8&%d*[{wt.md5h(session['token'])}]@{payload}")

    boundary = "----wt-" + uuid.uuid4().hex
    body = bytearray()
    for key, value in params.items():
        body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"{key}\"\r\n\r\n{value}\r\n".encode()
    body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"image\"\r\n"
             "Content-Type: application/octet-stream\r\n\r\n").encode()
    body += image + f"\r\n--{boundary}--\r\n".encode()
    reply = http_post(f"https://{SEARCH_HOST}/search/submit/single", bytes(body),
                      f"multipart/form-data; boundary={boundary}")
    return reply


def parse_layers(value):
    """递归解析 JSON 字符串层（服务端会嵌套 JSON 字符串）。"""
    if isinstance(value, str):
        s = value.strip()
        if s[:1] in ("{", "["):
            try:
                return parse_layers(json.loads(s))
            except json.JSONDecodeError:
                return value
        return value
    if isinstance(value, list):
        return [parse_layers(v) for v in value]
    if isinstance(value, dict):
        return {k: parse_layers(v) for k, v in value.items()}
    return value


def decrypt_answers(reply: dict, session: dict) -> dict:
    data = reply.get("data", {})
    answers = data.get("answers", {})
    key = wt.rc4_key("2810", session["token"]).encode()
    if answers.get("encryption") != 1:
        return answers
    gz = answers.get("gzip") == 1
    tids = []
    for value in answers.get("tids", []):
        raw = wt.rc4(base64.b64decode(value), key)
        tids.append(raw.decode("utf-8", "replace"))
    pages = []
    for sub, value in zip(tids, answers.get("mainPageInfo", [])):
        raw = wt.rc4(base64.b64decode(value), sub.encode())
        raw = wt.rc4(base64.b64decode(raw), key)
        if gz:
            raw = gzip.decompress(raw)
        pages.append(parse_layers(json.loads(raw.decode("utf-8", "replace"))))
    common_raw = wt.rc4(base64.b64decode(answers.get("commonPageInfo", "")), key)
    if gz:
        common_raw = gzip.decompress(common_raw)
    return {"mainPageInfo": pages,
            "commonPageInfo": parse_layers(json.loads(common_raw.decode("utf-8", "replace")))}


def collect_texts(node, inside=False):
    """从解密后的 mainPageInfo 里粗提答案文本（去 HTML 标签）。"""
    out = []

    def walk(x, inside_flag=False):
        if isinstance(x, dict):
            flag = inside_flag or ("answer_list" in x) or ("answer" in x)
            for key in ("text", "content"):
                v = x.get(key)
                if isinstance(v, str) and flag:
                    clean = re.sub(r"<[^>]+>", "", v).strip()
                    if clean:
                        out.append(clean)
            for v in x.values():
                walk(v, flag)
        elif isinstance(x, list):
            for v in x:
                walk(v, inside_flag)

    walk(node, inside)
    seen, res = set(), []
    for s in out:
        if s not in seen:
            seen.add(s)
            res.append(s)
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description="作业帮实测脚本")
    ap.add_argument("--image", help="待搜题图片（缺省生成 1+1=? 测试图）")
    ap.add_argument("--out", help="把搜题原始结果与解密结果写入 JSON")
    ap.add_argument("--grade", type=int, default=0, help="年级（gradeId）")
    ap.add_argument("--no-search", action="store_true")
    ap.add_argument("--send-sms", action="store_true")
    ap.add_argument("--phone")
    ap.add_argument("--code")
    ap.add_argument("--sms-url", default="http://server.344977.xyz:3008/")
    ap.add_argument("--sms-user", default="tester")
    ap.add_argument("--sms-pass", default="")
    ap.add_argument("--sms-keyword", default="作业帮")
    ap.add_argument("--sms-timeout", type=int, default=120)
    ap.add_argument("--session", help="登录态存档（读写 ZYBUSS/cuid/token；勿提交）")
    args = ap.parse_args()

    print("[1] antispam 握手（E-ZYB-01）...")
    try:
        session = handshake()
        print(f"    ✅ token={session['token']} cuid={session['cuid'][:8]}…")
    except Exception as exc:
        print(f"    ❌ {exc}")
        return 1

    ok = True
    if not args.no_search:
        print("[2] 单题搜题（E-ZYB-02）...")
        try:
            image = Path(args.image).read_bytes() if args.image else make_test_image()
            image = wt.prepare_image(image)  # EXIF 方向 + 1440 降采样 + JPEG90；几何校正交给服务端
            reply = search(session, image)
            if reply.get("errNo") != 0:
                print(f"    ❌ errNo={reply.get('errNo')} {reply.get('errstr')}")
                ok = False
            else:
                d = reply["data"]
                print(f"    ✅ subject={d.get('searchInfo', {}).get('subjectName')} "
                      f"count={d.get('answers', {}).get('count')}")
                try:
                    dec = decrypt_answers(reply, session)
                    print(f"    ✅ 解密 mainPageInfo={len(dec.get('mainPageInfo', []))} 页")
                    texts = collect_texts(dec.get("mainPageInfo"))
                    for i, text in enumerate(texts[:4], 1):
                        print(f"    [{i}] {text[:120]}")
                    if args.out:
                        Path(args.out).write_text(json.dumps(
                            {"raw": reply, "decoded": dec, "texts": texts},
                            ensure_ascii=False, indent=2))
                        print(f"    结果已写入 {args.out}")
                except Exception as exc:
                    print(f"    ⚠️ 解密失败：{exc}")
        except Exception as exc:
            print(f"    ❌ {exc}")
            ok = False

    zybuss = None
    if args.session and Path(args.session).exists() and not args.send_sms and not args.code:
        try:
            saved = json.loads(Path(args.session).read_text())
            if saved.get("zybuss"):
                zybuss = saved["zybuss"]
                print(f"[*] 读取登录存档 {args.session}（ZYBUSS len={len(zybuss)}）")
        except Exception as exc:
            print(f"    ⚠️ 存档读取失败：{exc}")

    if args.code and args.phone and not args.send_sms:
        print("[6] 短信登录（E-ZYB-07）...")
        try:
            r = zyb_post(session, PASSPORT_HOST, "/session/submit/tokenlogin",
                         {"phone": encode_phone(args.phone), "randtoken": args.code,
                          "division": "1", "fr": "", "ticket": "", "randstr": "",
                          "yongsterStatus": "0"})
            zybuss = (r.get("data") or {}).get("zybuss") if isinstance(r.get("data"), dict) else None
            if not zybuss:
                raise RuntimeError(f"errNo={r.get('errNo')} {r.get('errstr')}")
            print(f"    ✅ ZYBUSS len={len(zybuss)}")
        except Exception as exc:
            print(f"    ❌ {exc}")
            return 1

    if args.send_sms:
        if not args.phone:
            print("    ❌ --send-sms 需要 --phone")
            return 2
        print("[3] 手机号状态（E-ZYB-05）...")
        try:
            r = zyb_post(session, PASSPORT_HOST, "/session/submit/checkphonestatus",
                         {"phone": encode_phone(args.phone)})
            print(f"    {'✅' if r.get('errNo') == 0 else '❌'} errNo={r.get('errNo')} {r.get('errstr')}")
        except Exception as exc:
            print(f"    ⚠️ {exc}")

        print("[4] 发送短信（E-ZYB-06）...")
        old_text = ""
        if args.sms_pass:
            try:
                old_text = wt.fetch_inbox(args.sms_url, args.sms_user, args.sms_pass)
            except Exception:
                old_text = ""
        try:
            r = zyb_post(session, PASSPORT_HOST, "/session/submit/tokenlogintoken",
                         {"phone": encode_phone(args.phone), "division": "1", "type": "",
                          "channelType": "1", "ticket": "", "randstr": ""})
            if r.get("errNo") == 0:
                print("    ✅ 已请求发送")
            else:
                print(f"    ⚠️ errNo={r.get('errNo')} {r.get('errstr')}")
        except Exception as exc:
            print(f"    ⚠️ {exc}")

        code = args.code
        if not code:
            print("[5] 轮询短信 inbox ...")
            if not args.sms_pass:
                print("    ❌ 需要 --sms-pass 或 --code")
                return 2
            code, snippet = wt.wait_for_code(args.sms_url, args.sms_user, args.sms_pass,
                                             args.sms_keyword, timeout=args.sms_timeout,
                                             old_text=old_text)
            if not code:
                print("    ❌ 未收到验证码")
                return 1
            print(f"    ✅ 收到验证码 {code}")
        print("[6] 短信登录（E-ZYB-07）...")
        try:
            r = zyb_post(session, PASSPORT_HOST, "/session/submit/tokenlogin",
                         {"phone": encode_phone(args.phone), "randtoken": code,
                          "division": "1", "fr": "", "ticket": "", "randstr": "",
                          "yongsterStatus": "0"})
            zybuss = (r.get("data") or {}).get("zybuss") if isinstance(r.get("data"), dict) else None
            if not zybuss:
                raise RuntimeError(f"errNo={r.get('errNo')} {r.get('errstr')}")
            print(f"    ✅ ZYBUSS len={len(zybuss)}")
        except Exception as exc:
            print(f"    ❌ {exc}")
            return 1

    if zybuss and args.session:
        Path(args.session).write_text(json.dumps({
            "cuid": session["cuid"], "token": session["token"],
            "kakor": session["kakor"], "zybuss": zybuss,
        }, ensure_ascii=False))
        print(f"    登录存档已写入 {args.session}（仅本地，勿提交）")

    if zybuss:
        print("[7] 登录续期（E-ZYB-08）...")
        try:
            r = zyb_post(session, PASSPORT_HOST, "/session/submit/relogin", {}, zybuss=zybuss)
            new = (r.get("data") or {}).get("zybuss") if isinstance(r.get("data"), dict) else None
            print(f"    {'✅' if new else '⚠️'} errNo={r.get('errNo')} new_len={len(new) if new else 0}")
            if new:
                zybuss = new
                if args.session:
                    Path(args.session).write_text(json.dumps({
                        "cuid": session["cuid"], "token": session["token"],
                        "kakor": session["kakor"], "zybuss": zybuss,
                    }, ensure_ascii=False))
                    print("    续期后的 ZYBUSS 已回写存档")
        except Exception as exc:
            print(f"    ⚠️ {exc}")
        print("[8] 用户信息（E-ZYB-09）...")
        try:
            r = zyb_post(session, NAPI_HOST, "/napi/user/userinfo", {}, zybuss=zybuss)
            print(f"    {'✅' if r.get('errNo') == 0 else '⚠️'} errNo={r.get('errNo')} "
                  f"data_keys={list((r.get('data') or {}).keys())[:8] if isinstance(r.get('data'), dict) else type(r.get('data')).__name__}")
        except Exception as exc:
            print(f"    ⚠️ {exc}")

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
