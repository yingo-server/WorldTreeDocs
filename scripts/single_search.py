#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""单题搜题聚合脚本：同一张图片，同时提问 作业帮 与 快对，输出统一结果。

对应文档：
  docs/kuaidui-zuoyebang/02-zuoyebang.md  E-ZYB-02
  docs/kuaidui-zuoyebang/01-kuaidui.md    E-KD-03

用法：
  python3 scripts/single_search.py                          # 生成 1+1=? 测试图
  python3 scripts/single_search.py --image question.jpg --out result.json
  python3 scripts/single_search.py --products zuoyebang
  python3 scripts/single_search.py --products kuaidui

统一输出结构：
  {image: {...}, results: [{product, ok, subject, count, picture, answerTexts, error}]}
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wt_common as wt  # noqa: E402
import live_zuoyebang as zyb  # noqa: E402
import live_kuaidui as kd  # noqa: E402

TAG_RE = re.compile(r"<[^>]+>")


def make_test_image() -> bytes:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        raise SystemExit("需要 Pillow 或 --image")
    img = Image.new("RGB", (640, 240), "white")
    ImageDraw.Draw(img).text((60, 80), "1 + 1 = ?", fill="black")
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=90)
    return buf.getvalue()


def strip_html(text: str) -> str:
    return re.sub(r"\s+", " ", TAG_RE.sub("", text)).strip()


def texts_from_kuaidui(decoded: dict) -> list[str]:
    """快对 mainPageInfo 里的 question/answer content。"""
    out: list[str] = []

    def walk(node):
        if isinstance(node, dict):
            for key in ("content", "text"):
                value = node.get(key)
                if isinstance(value, str):
                    clean = strip_html(value)
                    if clean and clean not in out:
                        out.append(clean)
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    for page in decoded.get("mainPageInfo", []):
        try:
            walk(json.loads(page) if isinstance(page, str) else page)
        except json.JSONDecodeError:
            pass
    return out


def search_zuoyebang(image: bytes, grade: int = 0) -> dict:
    try:
        session = zyb.handshake()
        reply = zyb.search(session, image)
        if reply.get("errNo") != 0:
            return {"product": "zuoyebang", "ok": False,
                    "error": f"errNo={reply.get('errNo')} {reply.get('errstr')}"}
        data = reply.get("data", {})
        dec = zyb.decrypt_answers(reply, session)
        texts = zyb.collect_texts(dec.get("mainPageInfo"))
        return {
            "product": "zuoyebang", "ok": True,
            "subject": (data.get("searchInfo") or {}).get("subjectName"),
            "count": (data.get("answers") or {}).get("count"),
            "picture": (data.get("picture") or {}).get("url"),
            "answerTexts": texts,
        }
    except Exception as exc:  # noqa: BLE001
        return {"product": "zuoyebang", "ok": False, "error": str(exc)}


def search_kuaidui(image: bytes, grade: int = 0) -> dict:
    try:
        session = kd.initialize()
        data = kd.single_search(session, image, grade=grade)
        decoded = kd.decode_single(data, wt.rc4_key(kd.VC, session["token"]))
        return {
            "product": "kuaidui", "ok": True,
            "subject": (data.get("searchInfo") or {}).get("subjectName"),
            "count": decoded.get("count"),
            "rotateAngle": data.get("rotateAngle"),
            "picture": (data.get("picture") or {}).get("url"),
            "answerTexts": texts_from_kuaidui(decoded),
        }
    except Exception as exc:  # noqa: BLE001
        return {"product": "kuaidui", "ok": False, "error": str(exc)}


def main() -> int:
    ap = argparse.ArgumentParser(description="单题搜题聚合：作业帮 + 快对")
    ap.add_argument("--image", help="题目图片；缺省生成 1+1=? 测试图")
    ap.add_argument("--products", default="both",
                    choices=["both", "zuoyebang", "kuaidui"])
    ap.add_argument("--grade", type=int, default=0)
    ap.add_argument("--out", help="统一结果 JSON 输出路径")
    ap.add_argument("--no-prepare", action="store_true", help="跳过本地预处理")
    args = ap.parse_args()

    raw = Path(args.image).read_bytes() if args.image else make_test_image()
    image = raw if args.no_prepare else wt.prepare_image(raw)
    print(f"[image] raw={len(raw)}B prepared={len(image)}B "
          f"sha256={hashlib.sha256(image).hexdigest()[:16]}…")

    result = {
        "image": {
            "rawBytes": len(raw), "preparedBytes": len(image),
            "sha256": hashlib.sha256(image).hexdigest(),
            "prepared": not args.no_prepare,
        },
        "results": [],
    }

    if args.products in ("both", "zuoyebang"):
        print("[作业帮] 握手 + 搜题（E-ZYB-02）...")
        r = search_zuoyebang(image, args.grade)
        result["results"].append(r)
        print(f"    {'✅' if r['ok'] else '❌'} {r.get('subject')} count={r.get('count')} "
              f"{r.get('error', '')}".rstrip())
        for i, text in enumerate(r.get("answerTexts", [])[:3], 1):
            print(f"    [{i}] {text[:100]}")

    if args.products in ("both", "kuaidui"):
        print("[快对] 握手 + 搜题（E-KD-03）...")
        r = search_kuaidui(image, args.grade)
        result["results"].append(r)
        print(f"    {'✅' if r['ok'] else '❌'} {r.get('subject')} count={r.get('count')} "
              f"rotate={r.get('rotateAngle')} {r.get('error', '')}".rstrip())
        notes = r.get("answerTexts", [])
        for i, text in enumerate(notes[:3], 1):
            print(f"    [{i}] {text[:100]}")
        if any("登录提醒" in t for t in notes):
            print("    ⚠️ 匿名结果含「登录提醒」，正式答案需登录后才返回")

    if args.out:
        Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2))
        print(f"结果已写入 {args.out}")

    ok = any(r.get("ok") for r in result["results"])
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
