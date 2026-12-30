# 签名算法与固定向量（快对 / 作业帮）

> 本页把两个产品的签名算法放在一起对照。**实现前先读 [../STANDARD.md](../STANDARD.md) 的「签名块」约定。**
> 所有十六进制为小写；所有 MD5 为 `md5hex`（32 位小写）；`H(x)` 表示 `md5hex(x)`。

## 0. 算法登记表

| 签名 ID | 产品 / 版本 | 输入 | 公式核心 | 状态 |
|---|---|---|---|---|
| `SIGN-ZYB-INIT` | 作业帮 14.53.0 / 14.47.2 | `cuid` + `cert_hex` + `challenge` | `encode_wire(DES("8&%d*##c##md5(cert)##cuid", "@fG2SuLA"))` | ✅ 实测 |
| `SIGN-ZYB-1453` | 作业帮 14.53.0 | 全部参数 | `H("8&%d*[" + H(token) + "]@" + B64(concat(sort(k=v))))` | ✅ 实测 |
| `SIGN-KD-INIT` | 快对 6.98.0 | `cuid` + `cert_hex` + `nonce` | 同 `SIGN-ZYB-INIT`（前缀 `8&%d*`） | ✅ 实测 |
| `SIGN-KD-698` | 快对 6.98.0 | 全部参数 | 同 `SIGN-ZYB-1453` | ✅ 实测（握手）/ 🧩 请求 |
| `SIGN-KD-514` | 快对 5.14.0 | 全部参数 | 同 `SIGN-ZYB-1453`，密钥来自 `md5(SECRET)` | ✅ 真机验证 |
| `CRYPTO-ZYB-KEY` / `CRYPTO-KD-RC4KEY` | 作业帮 2810 / 快对 1690 | `vc` + `token` | `S_60((S_3(A+B+S_15(H("["+t+"]@")))) + H(...))` | ✅ 原生差分 |
| `CRYPTO-*-RC4` | 两产品 | `answers` 字段 | 基础 key / 子 key RC4（见各产品文档） | ✅ / 🧩 |

---

## 1. SIGN-KD-514 快对 5.14.0 请求签名

| 项 | 值 |
|---|---|
| 适用范围 | 快对 5.14.0（`vc=5140`；实测样本 `vc=660`）`/kdtools/book/downloadanswer`、`/kdtools/book/answeranalysis` |
| 状态 | ✅ 真机请求逐字节验证（2026-11-21）；token 需从真机/桥取得 |
| 证据 | `junxi8686/kuaidui-downloader app/REVERSE.md:130-160, 743-757`、`app/kd_sign.py:73-127` |

**输入**

1. 参数 `key=value` 原始串列表（`bookId`、`pageNo`、`appId=scancode`、公共参数……）；
2. `_t_`：**秒级 epoch**（服务端时间）；
3. `kakorrhaphiophobia`：**开机以来毫秒数（uptime / elapsedRealtime）**，初始化时记录；
4. 32 位 `md5(SECRET)`：`SECRET` 是 `signB` 解密后第 12–22 字节的 10 字符 token。

**步骤**

1. 列表追加 `_t_=<秒>` 与 `kakorrhaphiophobia=<毫秒>`；
2. `Collections.sort(list)`（Java 字符串序）→ `TextUtils.join("", list)`（**无分隔符**）；
3. UTF-8 → `Base64.NO_WRAP`；
4. `core = H("8&%d*[" + md5_secret_hex + "]@" + payload_b64)`；
5. 最终 `sign` = `<core>&_t_=<秒>&kakorrhaphiophobia=<毫秒>`。

**固定向量**

| 输入 | 期望输出 |
|---|---|
| `cuid`/证书使用样本；`SECRET="3QJPbGFFQJ"` → `md5_secret_hex="16da319cadec25d7897de248f446502f"`；参数 `bookId=cee9bcf902dcb3ba990f58d7b7d82efe, pageNo=1, appId=scancode, _t_=1795248841, kakorrhaphiophobia=123456` | payload `X3RfPTE3OTUyNDg4NDFhcHBJZD1zY2FuY29kZWJvb2tJZD1jZWU5YmNmOTAyZGNiM2JhOTkwZjU4ZDdiN2Q4MmVmZWtha29ycmhhcGhpb3Bob2JpYT0xMjM0NTZwYWdlTm89MQ==` → `core=2166a6004f722043ad7dc178bd7da4e8` |
| 参数 `bookId=cee9bcf902dcb3ba990f58d7b7d82efe, pageNo=1, appId=scancode`（不含时间） | payload `YXBwSWQ9c2NhbmNvZGVib29rSWQ9Y2VlOWJjZjkwMmRjYjNiYTk5MGY1OGQ3YjdkODJlZmVwYWdlTm89MQ==` |

**失效条件**：`errNo 6` / `5103` → token 失效；`errNo 5112 client time too old` → 把 `kakorrhaphiophobia` 误算成 epoch 毫秒。
`md5(SECRET)` 随服务端令牌变化，样本值仅作向量，不是通用凭据。

---

## 2. SIGN-KD-698 / SIGN-ZYB-1453 通用请求签名

```python
# 输入：pairs = ["k=v", ...]（原始值，未 URL 编码）；token = 10 字节；_t_ 秒；kakor 毫秒
items = pairs + [f"_t_={t_seconds}", f"kakorrhaphiophobia={kakor_ms}"]
joined = "".join(sorted(items, key=lambda s: s.encode("utf-16-be", "surrogatepass")))
payload_b64 = base64.b64encode(joined.encode("utf-8")).decode()
core = md5hex("8&%d*[" + md5hex(token) + "]@" + payload_b64)
sign = core + f"&_t_={t_seconds}&kakorrhaphiophobia={kakor_ms}"
```

| 项 | 值 |
|---|---|
| 排序 | Java `String.compareTo` = UTF-16 code unit；不要用 Python 默认 Unicode code point 排序（非 BMP 字符会不同） |
| 拼接 | 无分隔符 |
| 编码 | UTF-8 → Base64，**保留 `=`**，不 URL-safe |
| 公式 | `H("8&%d*[" + H(token) + "]@" + payload_b64)` |
| 输出 | `<core>&_t_=<秒>&kakorrhaphiophobia=<毫秒>` |
| 状态 | 快对 6.98.0 ✅ 握手 + `downloadanswer` 实测（2026-12-30）；作业帮 14.53.0 ✅ 实测（2026-12-27） |

**请求体与签名覆盖范围（v0.4.0 修正，`kuaidui/api.py:82-128`）**

| 端点类型 | 签名输入 | body 形状 |
|---|---|---|
| 普通参数（`downloadanswer`、登录、`userinfov3` 的 `data`） | 公共参数 + 业务参数 + `nt` | `&k=v…&sign=<core>&_t_=…&kakorrhaphiophobia=…` |
| 加密字段（`booksearch`、`answeranalysis`） | 公共参数 + `data` + `nt`（**回显字段不参与签名**） | `&k=v…&sign=<core>&_t_=…` + **明文业务字段回显** `&bookId=…&ticket=…` |

- 回显字段必须与 `data` 解密后的明文逐字节一致，否则 `errNo 6`；
- `_t_` 用服务端时间：从 HTTP `Date` 响应头算偏移（`server_offset`，缓存 600 秒）；
- `errNo 18` 是软失败，可重试 1–2 次；`1 / 6 / 4000 / 51xx` 为硬失败。

**固定向量**

| 产品 | 输入 | 期望输出 |
|---|---|---|
| 作业帮 14.53.0 | token=`rsbV4048PW`，payload=`YWJj` | `12ca66351c37c5fe0e0314c7e4689d33` |
| 快对 6.98.0 | token=`ABCDEFGHIJ`，payload=`YWJj` | `490d8dcef930fa5d821e0ca09013770b` |
| 快对 6.98.0 | token=`ABCDEFGHIJ`，params=`bookId=cee9bcf902dcb3ba990f58d7b7d82efe`, `appId=scancode`，`_t_=1795248841`，kakor=123456 | `f2a38a7926ebedf083bf527899d2dfc6&_t_=1795248841&kakorrhaphiophobia=123456` |

---

## 3. SIGN-*-INIT antispam 握手

```
challenge/nonce = 10 位 A-Za-z0-9
plain = b"8&%d*##" + challenge + b"##" + md5hex(cert_hex) + b"##" + cuid
signA = encode_wire(变体DES_encrypt(plain, b"@fG2SuLA"))

b = 变体DES_decrypt(decode_wire(signB), challenge[:5] + b"#G4")
要求 len(b) == 22；b[:10] == challenge；token = b[12:22]
```

| 产品 | 证书 `md5(cert_hex)` | 备注 |
|---|---|---|
| 作业帮 14.53.0 | `0f3c509eef614432e414ce9d37f00c80` | 证书取自 14.53.0 APK |
| 快对 6.98.0 / 5.14.0 | `2fb53de6d38eff7109f19d68e047123b` | 证书相同 |

**固定向量**：见 [01-kuaidui.md](01-kuaidui.md)
（快对 `cuid="CUID"`, `nonce="ABCDEFGHIJ"` → 256 字符 `signA`）。
作业帮的 `cuid`、`challenge` 为运行时随机，故不列固定 `signA`；只固定 `md5(cert_hex)` 与 `md5(token)` 派生规则。

---

## 4. 变体 DES 与 wire 编码（两产品共用）

| 项 | 值 |
|---|---|
| 位序 | 字节 → bit 时 **LSB first**（`(byte >> i) & 1, i=0..7`）；写回时同样 LSB 打包 |
| PC1 / PC2 / IP / IP_INV / E / P / SBOX / SHIFT | 标准表，**但 `PC2[35] = 46`**（标准为 47） |
| 密钥 | 8 字节；`@fG2SuLA`（signA）或 `challenge[:5] + "#G4"`（signB） |
| 填充 | `0x00`×(n-1) + 末字节 `n`；解密只取末字节，校验中间为零 |
| 模式 | ECB（每 8 字节独立） |
| wire 编码 | 每密文字节 `v` → `f"{rev4(v & 0xF):02x}{rev4(v >> 4):02x}"`（4 字符/字节） |
| 状态 | ✅ 实测 + 原生差分 |
| 证据 | `frs0n/zyb-search-api src/zyb_search_api/protocol.py:14-135`；`preauthn1/kuaidui-books kuaidui/bootstrap_cipher.py:12-64`、`kuaidui/des_tables.json` |

**最小 Python 参考（与上游一致，仅签名骨架）**

```python
import hashlib, base64
H = lambda s: hashlib.md5(s.encode() if isinstance(s, str) else s).hexdigest()

def make_sign_a(cuid, cert_hex, challenge, des_encrypt, encode_wire):
    plain = b"8&%d*##" + challenge.encode() + b"##" + H(cert_hex).encode() + b"##" + cuid.encode()
    return encode_wire(des_encrypt(plain, b"@fG2SuLA"))

def request_sign(pairs, token, t_seconds, kakor_ms):
    items = list(pairs) + [f"_t_={t_seconds}", f"kakorrhaphiophobia={kakor_ms}"]
    joined = "".join(sorted(items, key=lambda s: s.encode("utf-16-be", "surrogatepass")))
    b64 = base64.b64encode(joined.encode()).decode()
    core = H(f"8&%d*[{H(token)}]@{b64}")
    return f"{core}&_t_={t_seconds}&kakorrhaphiophobia={kakor_ms}"
```

> `des_encrypt` / `encode_wire` 请直接调用上游实现或按 §4 自行实现；不要用标准 DES 库（PC2 与位序不同）。

---

## 5. RC4 基础密钥派生（两产品共用）

```python
def swap_ends(s, n):
    a = list(s)
    for i in range(n):
        a[i], a[-1-i] = a[-1-i], a[i]
    return "".join(a)

def rc4_base_key(vc, token):
    A = H("@#AIjd83#@6B")
    B = H(str(vc))
    C = swap_ends(H(f"[{token}]@"), 15)      # 中间两个字符不动
    X = swap_ends(A + B + C, 3)
    return swap_ends(X + H(X), 60)           # 128 字符 ASCII
```

| 产品 | `vc` | token | 期望 key |
|---|---|---|---|
| 作业帮 14.53.0 | `2810` | `rsbV4048PW` | `70d9aac7…03e7918`（完整见 [02-zuoyebang.md §2.4](02-zuoyebang.md)） |
| 快对 6.98.0 | `1690` | `ABCDEFGHIJ` | `384bc6c2484d7d5282ae9a3208a6a6e56a5e45b65b7fbfb7d551ef8edd50920f8f42fb493aac2b9b6d9842ba011ba34d31cd22941af1d9898bc5ba70303e7668` |

---

## 6. 排错清单

| 症状 | 原因 | 处理 |
|---|---|---|
| `5103 user params lack sign key words` | 缺 `sign` 或签名输入少了字段 | 核对公共参数是否全部参与签名 |
| `5110 lack time param: _t_` | 缺 `_t_`，或 `_t_` 藏在 `sign` 里但没作为顶层参数 | 顶层再带一份 `_t_` 与 `kakorrhaphiophobia` |
| `5112 client time too old` | `kakorrhaphiophobia` 用了 epoch 毫秒 | 改用初始化时 `elapsedRealtime()` 毫秒 |
| `errNo 6` | token 失效 / 未初始化 | 重新跑握手（E-KD-01 / E-ZYB-01） |
| 签名长度不对 | Base64 用了 URL-safe 或去掉了 `=` | 用标准 Base64，保留 `=` |
| 中文参数签名不一致 | 排序用了 Unicode 码点 | 用 UTF-16 code unit 排序 |
| `errNo 18`（快对 booksearch 匿名） | 需登录态 | 走 E-KD-05/06 登录后带 `KDUSS` |
