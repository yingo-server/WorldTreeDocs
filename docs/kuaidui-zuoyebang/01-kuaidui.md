# 快对（Kuaidui）协议文档

> 产品：快对（`com.kuaiduizuoye.scan`）· 主版本 **6.98.0**（`vc=1690`）· 历史版本 5.14.0（`vc=660`）
> 复验日期：2026-12-27 · 文档标准：[../STANDARD.md](../STANDARD.md)
> 同目录的作业帮文档：[02-zuoyebang.md](02-zuoyebang.md)

---

## 0. 速查

| 项 | 值 |
|---|---|
| 主 Host | `https://www.kuaiduizuoye.com` |
| 登录 Host | `https://passport.kuaiduizuoye.com` |
| 协议栈 | antispam 握手（变体 DES）→ 请求签名（MD5 拼串）→ RC4 字段加密 |
| App 公共参数 | `token=1_XPXQH3c5HRPtFHkSwi3sCCURmT25QfxM`、`vc=1690`、`vcname=6.98.0`、`appId=scancode`、`channel=10003e4` |
| 公共签名盐 | `8&%d*`；`@#AIjd83#@6B`；`@fG2SuLA`；`#G4` |
| 版本矩阵 | 6.98.0（v0.4.0）：**初始化、整本答案、元信息全程匿名可用**；`booksearch` 服务端失效（恒 `errNo 18`） |
| 关键结论 | `_t_` 是**秒级 epoch**（从 HTTP `Date` 校准）；`kakorrhaphiophobia` 是**初始化时的 uptime 毫秒**；整本答案走 `downloadanswer`，元信息走移动端详情页 |
| 证据仓库 | `preauthn1/kuaidui-books`（6.98.0）、`junxi8686/kuaidui-downloader`（5.14.0） |

### 0.1 版本与端点索引

| 编号 | 方法 | Host + Path | 鉴权 | 状态 |
|---|---|---|---|---|
| [E-KD-01](#e-kd-01-antispam-应用初始化) | POST | `www.kuaiduizuoye.com/napi/user/antispam` | 无 | ✅ 实测 2026-12-27 |
| [E-KD-02](#e-kd-02-书籍答案booksearch) | POST | `www.kuaiduizuoye.com/search/submit/booksearch` | CUID（+KDUSS） | ❌ 失效（2026-12-27/30 恒 `errNo 18`；上游 0.4.0 穷举参数同样 18） |
| [E-KD-03](#e-kd-03-单题拍照搜题) | POST | `www.kuaiduizuoye.com/picsearch/submit/singlesearch` | CUID（+KDUSS） | ✅ 实测 2026-12-30（匿名返回真实答案 + 登录提醒） |
| [E-KD-04](#e-kd-04-大学版单题搜题) | POST | `www.kuaiduizuoye.com/kdtools/collegesearch/singlesearch` | CUID（+KDUSS） | 🧩 源码 |
| [E-KD-05](#e-kd-05-发送短信验证码) | POST | `passport.kuaiduizuoye.com/session/submit/tokengettokenv2` | CUID | ✅ 实测 2026-12-30 |
| [E-KD-06](#e-kd-06-短信验证码登录) | POST | `www.kuaiduizuoye.com/session/submit/tokenloginv2` | CUID | ✅ 实测 2026-12-30 |
| [E-KD-07](#e-kd-07-登录态校验) | POST | `www.kuaiduizuoye.com/kdcore/user/userinfov3` | CUID + KDUSS | ✅ 实测 2026-12-30 |
| [E-KD-08](#e-kd-08-整本答案单页downloadanswer) | POST | `www.kuaiduizuoye.com/kdtools/book/downloadanswer` | 无（匿名） | ✅ 实测 2026-12-30（19 页整本） |
| [E-KD-09](#e-kd-09-整本答案结构-5140) | POST | `www.kuaiduizuoye.com/kdtools/book/answeranalysis` | CUID | 🧩 源码 |
| [E-KD-10](#e-kd-10-网页端书籍页) | GET | `https://m.kuaiduizuoye.com/bookid<32hex>` | 无 | ✅ 实测 2026-12-30（元信息） |
| [E-KD-11](#e-kd-11-frida-桥可选) | GET/POST | `http://127.0.0.1:8710/*` | 本地 | 🧩 源码 |

---

## 1. 公共参数与请求头

### 1.1 公共参数（6.98.0，`auth.py:38-50`）

| 名称 | 示例 / 默认 | 说明 |
|---|---|---|
| `cuid` | `UUID4 大写 hex + "\|0"` | 客户端实例 ID；每台设备随机生成 |
| `token` | `1_XPXQH3c5HRPtFHkSwi3sCCURmT25QfxM` | APK 内公共常量，**不是** native token |
| `vc` | `1690` | versionCode，参与签名和 RC4 密钥派生 |
| `vcname` | `6.98.0` | versionName |
| `channel` | `10003e4` | 渠道号 |
| `os` | `android` | — |
| `sdk` | `30` | — |
| `device` | `ProtocolTest` | 机型，可任意字符串 |
| `pkgName` | `com.kuaiduizuoye.scan` | — |
| `appId` | `scancode` | antispam 只登记了这个 appId（5.14.0 实测） |
| `operatorid` | 空串 | — |
| `osVersion` | `11` | — |
| `brand` | `ProtocolTest` | — |
| `abis` | `0` | **0/1 标志**（是否支持 ARM64），不是 `armeabi-v7a` |
| `appBit` | `32` | 进程位数 |
| `isPad` | `0` | — |
| `nt` | `wifi` | 网络类型；由请求构造器管理，不参与构造输入 |

规则：所有值以**原始字符串**参与签名，不 URL 编码；`_t_`、`kakorrhaphiophobia`、`sign` 由签名器管理。

### 1.2 请求头（6.98.0）

| 头 | 值 | 适用 |
|---|---|---|
| `User-Agent` | `Mozilla/5.0 (Linux; Android 11; <device> Build/TEST; wv) AppleWebKit/537.36 … Chrome/83.0.4103.106 Mobile Safari/537.36` | 全部 |
| `Cookie` | `cuid=<CUID>[; KDUSS=<session>]` | 全部（登录后带 KDUSS） |
| `Content-Type` | `application/x-www-form-urlencoded; charset=UTF-8`（`booksearch`/登录）或 `multipart/form-data; boundary=…`（单题搜题） | 按端点 |
| `Accept-Encoding` | `identity` | 全部 |
| `X-Wap-Proxy-Cookie` | `none` | 全部 |
| `Dp-Ticket` | 设备票据（可为空） | 全部 |

5.14.0 抓包还见到（`junxi8686/kuaidui-downloader app/REVERSE.md:743-751`）：
`zyb-cuid`、`zyb-did`、`zyb-adid`、`x-zyb-trace-id`、`cookie: cuid=…`，UA 为 WebView UA。

### 1.3 URL 编码（Java `URLEncoder`）

```
java_encode(s) = UTF-8 percent-encode，空格→"+", 保留 - _ . *，~→"%7E"
```

Python 等价：`urllib.parse.quote_plus(s, safe="*-._", encoding="utf-8").replace("~","%7E")`。
证据：`preauthn1/kuaidui-books kuaidui/transport.py:26-31`。

### 1.4 表单请求体的固定形状

`booksearch` 与登录接口的 body 以一个多余的 `&` 开头，`sign` 值原样拼接（内部再带 `&_t_=…`）：

```
&<k1>=<v1>&<k2>=<v2>…&sign=<core>&_t_=<秒>&kakorrhaphiophobia=<毫秒>
```

证据：`kuaidui/auth.py:53-73`、`kuaidui/books.py:35-60`。

---

## 2. 加密与签名

### 2.1 CRYPTO-KD-DES 变体 DES（初始化用）

| 项 | 值 |
|---|---|
| 用途 | `signA` 加密、`signB` 解密 |
| 算法 | DES 形状（ECB，8 字节分组），但 **LSB-first bit 展开**、**PC2[35]=46**（标准为 47）、**非 PKCS#7 填充** |
| 密钥 | `signA`：`@fG2SuLA`（8 字节）；`signB`：`nonce 前 5 字符 + "#G4"` |
| 填充 | 补 `0x00`×(n-1) + 末字节 `n`（例：补 3 字节 = `00 00 03`） |
| 表 | `kuaidui/des_tables.json`（SO 内 uint32 数组原样） |
| 状态 | ✅ 实测（2026-12-27 token 解出）+ 与原生实现 4096 字节比对 |
| 证据 | `preauthn1/kuaidui-books kuaidui/bootstrap_cipher.py:12-64`；`junxi8686/kuaidui-downloader app/REVERSE.md:421-465` |

**wire 编码**：每个密文字节拆两个 nibble，各自反转 4 位，再分别格式化为两位 hex（低 nibble 在前），
即每输入字节 → 4 个字符：

```
encode_wire(b) = for each byte v: f"{rev4(v & 0xF):02x}{rev4(v >> 4):02x}"
rev4(x) = 位反转4位
```

证据：`kuaidui/bootstrap_cipher.py:52-64`。作业帮侧等价实现见 `frs0n/zyb-search-api src/zyb_search_api/protocol.py:116-135`。

### 2.2 SIGN-KD-698 快对 6.98.0 请求签名

| 项 | 值 |
|---|---|
| 适用范围 | 快对 6.98.0（`vc=1690`）全部签名接口 |
| 状态 | ✅ 实测（2026-12-27 初始化与 token 派生）/ 🧩 源码（请求签名） |
| 证据 | `preauthn1/kuaidui-books kuaidui/native.py:47-67`、`kuaidui/books.py:35-60` |

**输入**

1. 业务参数 + 公共参数的原始 `key=value` 字符串列表（**未 URL 编码**）；
2. 10 字节 native token（由 `signB` 解出）；
3. `_t_`：**秒级 Unix 时间戳**（服务端时间）；
4. `kakorrhaphiophobia`：**初始化成功时的 `elapsedRealtime()` 毫秒值**（开机以来毫秒，不是 epoch）。

**步骤**

1. 追加 `_t_=<秒>` 与 `kakorrhaphiophobia=<毫秒>`；
2. 按 Java `String` 顺序（**UTF-16 code unit**）排序；
3. 无分隔符拼接 → UTF-8 → Base64（`NO_WRAP`，保留 `=`）；
4. `core = md5hex("8&%d*[" + md5hex(token) + "]@" + base64Payload)`；
5. `sign` 字段值 = `<core>&_t_=<秒>&kakorrhaphiophobia=<毫秒>`。

**输出形态**：`[0-9a-f]{32}&_t_=[0-9]+&kakorrhaphiophobia=[0-9]+`（`transport.py:100-103` 强校验）。

**固定向量**（token=`ABCDEFGHIJ`）：

| 输入 | 期望输出 |
|---|---|
| `base64Payload="YWJj"` | `490d8dcef930fa5d821e0ca09013770b` |
| `params=["bookId=cee9bcf902dcb3ba990f58d7b7d82efe","appId=scancode"]`，`_t_=1795248841`，kakor=123456 | `f2a38a7926ebedf083bf527899d2dfc6&_t_=1795248841&kakorrhaphiophobia=123456` |

**失效条件**：`errNo 6` / `5103` 表示 token 失效；`vc` 变化后需重新验证签名盐与密钥派生。

### 2.3 SIGN-KD-INIT 初始化握手（6.98.0，`/napi/user/antispam`）

| 项 | 值 |
|---|---|
| 状态 | ✅ 实测（2026-12-27） |
| 证据 | `kuaidui/bootstrap_native.py:1-83`、`kuaidui/bootstrap.py:14-45` |

**signA 明文**（`bootstrap_cipher.py:69-80`）：

```
8&%d*##<nonce(10)>##<md5hex(certDER.hex())>##<cuid>
```

- `nonce`：10 位 `A-Za-z0-9`；原生用 `srand(time(0)+clock())` + `rand()%62`，脚本可用安全随机；
- `cert`：APK 签名证书 DER；`Signature.toCharsString()` = DER 的**小写 hex 文本**，再 MD5 一次；
- 本样本证书的 `md5(cert_hex) = 2fb53de6d38eff7109f19d68e047123b`（与 5.14.0 证书一致）；
- `signA = encode_wire(变体DES_encrypt(明文, "@fG2SuLA"))`。

**signB 解密**（`bootstrap_native.py:53-83`）：

```
b = 变体DES_decrypt(decode_wire(signB), nonce[:5] + "#G4")
要求 len(b) == 22，b[:10] == nonce，b[12:22] = token（10 字节）
```

服务端不校验 `b[10:12]` 两个分隔符是否等于 `##`（`bootstrap_native.py:62-66` 注释）。

**固定向量**：`cuid="CUID"`、`nonce="ABCDEFGHIJ"`、证书为 `app_profile.json` 中的公开证书（md5 见上）：

```
signA = 0b020b0403030a070c020501060c0a090005010f050e0b0207080901040f03010e0f0206000c0d090b0305030e040b07070f0f080306060b00000f0d04070d0d02070b0f020a01010c0d030a09080e090b040f02080c0b040c0e0e060c0d02010b0a020907040b0303000703060208070b0003070d0e000a0b030a0a0f040502（256 字符）
```

### 2.4 CRYPTO-KD-RC4KEY 128 字符 RC4 基础密钥（6.98.0）

| 项 | 值 |
|---|---|
| 用途 | 请求字段 `data` 加密、响应字段解密 |
| 状态 | ✅ 源码 + 与 APK Java 实现 4096 字节比对 |
| 证据 | `preauthn1/kuaidui-books kuaidui/native.py:37-57` |

```
H(x)   = 小写 MD5 hex 文本
S_n(s) = 交换 s 的首尾 n 对字符
A = H("@#AIjd83#@6B")
B = H(versionCode)        # 6.98.0 为 "1690"
C = S_15(H("[" + token + "]@"))
X = S_3(A + B + C)
key = S_60(X + H(X))      # 128 个 ASCII 字符，不是 hex-decode 后的 64 字节
```

**固定向量**（`vc=1690`, token=`ABCDEFGHIJ`）：

```
384bc6c2484d7d5282ae9a3208a6a6e56a5e45b65b7fbfb7d551ef8edd50920f8f42fb493aac2b9b6d9842ba011ba34d31cd22941af1d9898bc5ba70303e7668
```

### 2.5 CRYPTO-KD-RC4 字段加解密（6.98.0）

| 项 | 值 |
|---|---|
| 算法 | RC4（`com/baidu/android/common/security/RC4.java`） |
| 密钥 | `CRYPTO-KD-RC4KEY` 的 128 字节 ASCII |
| 编码 | Base64（Java `Base64.decode`，允许省略 padding 与空白） |
| 状态 | 🧩 源码 |
| 证据 | `preauthn1/kuaidui-books kuaidui/codec.py:13-89` |

`decode_field(value, key, compressed)`：Base64 解码 → RC4 →（可选）gzip → UTF-8；
非 Base64 输入按原 UTF-8 文本回退。单题结果里：

- `encode == 1`：`tids` / `mainPageInfo` 只做 Base64（+gzip），不做 RC4；
- `encode != 1` 且 `encryption == 1`：`tids[i]` 先 Base64→RC4(基础 key) 得子 key；
  `mainPageInfo[i]` 先 Base64→RC4(子 key)，结果再 Base64→RC4(基础 key)（+gzip）；
- `answers.gzip == 1` 时结果要 gzip 解压。

`booksearch` 的响应 `data` 是字符串时：`json.loads(decode_field(data, key))`，然后对
`name`、`primaryName`、`subName`、`cover`、`shareCover`、`originCover`、`answerList[]`、
`pageList[].{thumbnail,url,locs,tids}` 等已知字段逐个 `decode_field(…, key)`（`books.py:14-30`）。
**不要**递归把所有字符串都当密文。

---

## 3. 端点卡片

### E-KD-01 antispam 应用初始化

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://www.kuaiduizuoye.com/napi/user/antispam` |
| App / 版本 | `com.kuaiduizuoye.scan` / 6.98.0（`vc=1690`） |
| 鉴权 | 无（**不签名**，`Net.postSync` 两参版本） |
| 签名 | 无；请求体里 `data` 本身是 `signA` |
| Content-Type | `application/x-www-form-urlencoded; charset=UTF-8` |
| 状态 | ✅ 实测（2026-12-27，匿名换到 10 字节 token） |

**参数**

| 名称 | 位置 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|---|
| `data` | body | string | 是 | — | `signA`，见 SIGN-KD-INIT |
| `cuid` / `token` / `vc` / `vcname` / `channel` / `os` / `sdk` / `device` / `pkgName` / `appId` / `operatorid` / `osVersion` / `brand` / `abis` / `appBit` / `isPad` | body | string | 是 | 见 §1.1 | 公共参数，与 `data` 同表单 |

**请求示例**

```bash
curl -X POST 'https://www.kuaiduizuoye.com/napi/user/antispam' \
  -H 'User-Agent: Mozilla/5.0 (Linux; Android 11; ProtocolTest Build/TEST; wv) ... Chrome/83.0.4103.106 Mobile Safari/537.36' \
  -H 'Content-Type: application/x-www-form-urlencoded; charset=UTF-8' \
  -H 'X-Wap-Proxy-Cookie: none' -H 'Accept-Encoding: identity' -H 'Dp-Ticket;' \
  --data-urlencode 'data=<signA>' --data-urlencode 'cuid=<CUID>' ...公共参数
```

**响应字段**

| 字段 | 类型 | 说明 |
|---|---|---|
| `errNo` | int | `0` 成功 |
| `data` | string | `signB`（wire 编码），交给 SIGN-KD-INIT 解出 token |
| `errstr` | string | 错误文案（失败时） |

**错误码**（5.14.0 实测阶梯，`junxi8686 app/REVERSE.md:107-128`）

| 码 | 文案 | 含义 |
|---|---|---|
| `5103` | `user params lack sign key words` | 缺 `sign` |
| `5109` | `cuid is empty` | 缺 `cuid` |
| `5110` | `lack time param: _t_` | 缺 `_t_` |
| `5115` | `antispam not register appId` | `appId` 非 `scancode` |
| `7` | `antispam data error` | `signA` 解不开 |
| `6` | `get antispam token fail` | 无 token / token 失效 |

**备注**：5.14.0 的初始化路径是 `/pluto/app/antispam`（URL 重写器改写成 `/napi/user/antispam`），
host 仍是 `www.kuaiduizuoye.com`。文档以 6.98.0 的 `/napi/user/antispam` 为准。
证据：`kuaidui/bootstrap.py:14-45`、`kuaidui/bootstrap_native.py`。

---

### E-KD-02 书籍答案（booksearch）

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://www.kuaiduizuoye.com/search/submit/booksearch` |
| App / 版本 | 6.98.0（`vc=1690`） |
| 鉴权 | 匿名 / `Cookie: cuid=<CUID>`（加 `KDUSS` 不改变结果） |
| 签名 | SIGN-KD-698；业务字段 RC4 成 `data`，**并在 `sign` 之后明文回显一遍** |
| Content-Type | `application/x-www-form-urlencoded; charset=UTF-8` |
| 状态 | ❌ 失效：2026-12-27/30 匿名与登录态均 `errNo 18 网络悲剧啦，再努力试试～`；上游 0.4.0（2026-12-27）穷举参数同样恒 18 |

**参数**

| 名称 | 位置 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|---|
| `data` | body | base64 string | 是 | — | RC4(基础 key) → Base64；明文见下 |
| 公共参数 | body | string | 是 | §1.1 | 与 `data` 同层 |
| `nt` | body | string | 是 | `wifi` | — |
| `sign` | body | string | 是 | — | SIGN-KD-698（只覆盖 `common + data + nt`） |
| 业务字段回显 | body（`sign` 之后） | string | 是 | — | `&bookId=..&ticket=..&randStr=..&…`，与 `data` 解密后**逐字节一致**，否则 `errNo 6` |

`data` 明文（**以 `&` 开头，无分隔符**）：

```
&bookId=<32hex>&ticket=<ticket>&randStr=<randStr>&isXposed=0&isEmulator=0&isHitDayup=0&grade=<grade>&resolution=<resolution>
```

| 字段 | 说明 |
|---|---|
| `bookId` | 32 位小写 hex，或 `https://www.kuaiduizuoye.com/bookid<32hex>` 链接 |
| `ticket` | 可为空串 |
| `randStr` | 可为空串 |
| `isXposed` / `isEmulator` / `isHitDayup` | 固定 `0` |
| `grade` | 年级，默认 `0` |
| `resolution` | 设备分辨率，可为空串 |

**构造顺序**（v0.4.0 `kuaidui/api.py:82-128`、`kuaidui/books.py:207-220`）
1. `key = derive_rc4_key(vc, token)`；
2. 明文按上表顺序按 `java_encode` 拼接后 `data = base64(rc4(明文, key))`；
3. `values = 公共参数 + data + nt`；`sign` 的输入只有 `values` 的 `k=v` 列表（**回显字段不参与签名**）；
4. body = `&` + 编码后的 `values` + `&sign=<sign>` + **明文业务字段回显**；
5. `_t_` 用**服务端时间**（从 HTTP `Date` 响应头校准），`kakorrhaphiophobia` 用初始化时的单调时钟毫秒。

**为什么不是「缺参数」**（上游 0.4.0 README 的穷举记录）
- 编码：`&` 前缀 / 无前缀 / JSON / 再套一层 Base64 —— 全 18；
- 字段集：仅 `bookId`、全量八字段、再加 `shumei/ref/referer/from/abtest/pageExtraInfo` —— 全 18；
- 签名变体：只签 `common+data`（回 6）、业务参数进签名列表（回 18）、两者都签、`data` 参与签名 —— 全 18；
- 字段顺序：四组参数共 24 种排列 —— 全 18；
- 双重编码：加密进 `data` 后再明文回显（回 6 说明一致性校验生效）—— 仍 18；
- 请求头：加 `zyb-cuid/zyb-did/zyb-adid/x-zyb-trace-id` —— 仍 18；
- 新会话、换版本号、换密钥派生 —— 全 18。
- 同一套签名打 `downloadanswer` / `answeranalysis` / `userinfov3` 都正常，说明签名层无误，卡点在业务层。
- 反证：完全不带 `data` 回 `errNo 4000 need encrypted data`；签名与字段不一致回 `errNo 6 anti spam sign error`。

**结论**：`booksearch` 目前对所有格式正确的请求都回 `errNo 18`，**不是缺参数**。
元信息改走 E-KD-10（移动端详情页，无签名）；答案图片走 E-KD-08（`downloadanswer`，匿名可用）。
`books._search_metadata()` 保留，服务端修好后可切回。

**响应字段**（理论上仍是 `name / primaryName / subName / cover / shareCover / originCover /
answerList[] / pageList[] / answerListTotal`，`data` 字符串先 `Base64→RC4→JSON`；无成功样本）
来源：`preauthn1/kuaidui-books README.md`（v0.4.0）、`kuaidui/books.py:207-220`、`kuaidui/api.py:82-128`。


---

### E-KD-03 单题拍照搜题

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://www.kuaiduizuoye.com/picsearch/submit/singlesearch` |
| App / 版本 | 6.98.0（`vc=1690`） |
| 鉴权 | `Cookie: cuid=<CUID>`（匿名可调；正式答案需登录，见「匿名行为」） |
| 签名 | SIGN-KD-698 |
| Content-Type | `multipart/form-data; boundary=<随机>` |
| 状态 | ✅ 实测（2026-12-30：1+1=? → 数学 / count=2 / 解密出答案文本） |

**multipart 字段**

| 名称 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `image` | binary | 是 | 图片字节；`filename="image"`，`Content-Type: application/octet-stream`，`Content-Transfer-Encoding: binary` |
| `picMD5` | string | 是 | 图片 MD5，**大写 hex**（预处理后的图） |
| `shumei` | string | 否 | 数美设备指纹，默认空串 |
| `ref` | int | 是 | 来源编号（示例 `2`） |
| `referer` | int | 是 | 来源编号（示例 `0`） |
| `grade` | int | 是 | 年级（默认 `0`） |
| `abtest` | string | 否 | 实验参数，默认空 |
| `from` | string | 是 | `home`→`homePage`、`overScreen`、`historyResult`，其他→`otherPage` |
| `pageExtraInfo` | string | 否 | 默认空 |
| `isStudentMode` | int | 是 | 固定 `1` |
| 公共参数 | string | 是 | §1.1（排除 `imei/imsi/oaid` 类字段） |
| `sign` | string | 是 | 签名核心值（32 hex） |
| `_t_` / `kakorrhaphiophobia` | string | 是 | 顶层独立字段（`sign` 内部再带一份） |

**构造规则**
1. 本地对图片做最小预处理：EXIF 方向校正 → 最长边降采样到 1440 → JPEG quality 90；
   **不做裁切/去倾斜**（`wt_common.prepare_image`）。
2. 计算 `picMD5 = md5(预处理后的 image).upper()`。
3. 业务字段 + 公共参数 + `nt=wifi` 组成 `k=v` 列表 → SIGN-KD-698 → `sign core`、`_t_`、`kakorrhaphiophobia`。
4. multipart 顺序：`image` 文件字段在前，其余文本字段在后（文本字段 `Content-Transfer-Encoding: 8bit`）。
5. 请求带 `Cookie: cuid=<CUID>`；URL 不带 query。

**响应字段**（`errNo=0` 的 `data`）

| 字段 | 类型 | 说明 |
|---|---|---|
| `sid` | string | 搜索会话 ID |
| `direct` | int | 是否直出 |
| `searchInfo.subjectId` / `subjectName` | int / string | 学科，例 `2 / 数学` |
| `picture.url` / `thumbnail` / `pid` / `width` / `height` | string/int | 回传的原图地址与尺寸 |
| `rotateAngle` | int | 服务端给出的旋转角（样本 `0`） |
| `validatedInfo` | object | `{appId, hitValidate, validateRule}`（样本 `scancode / 1 / "2"`） |
| `extInfo` | object | 例 `{englishBookTranslate:0, source:"k12"}` |
| `answers.count` | int | 匹配条数 |
| `answers.encryption` / `gzip` | int | 加密 / 压缩标志 |
| `answers.tids[]` | array | 每条结果的子 key（RC4 密文） |
| `answers.mainPageInfo[]` | array | 每条结果的正文 JSON 字符串，按 §2.5 两层解密 |

**解密**（`decode_single`，对应 §2.5）
- `encryption==1`：`tids[i]` → Base64 → RC4(基础 key) 得子 key；`mainPageInfo[i]` → Base64 → RC4(子 key) → 再 Base64 → RC4(基础 key)；`gzip==1` 再解压。
- `encode==1`：只做 Base64（+gzip），不做 RC4。

**实测样本**（2026-12-30，图片 `1 + 1 = ?`）

| 项 | 值 |
|---|---|
| `searchInfo.subjectName` | `数学` |
| `answers.count` | `2` |
| `picture.url` | `https://img10.cdnjtzy.com/zyb10_<32hex>.jpg` |
| `rotateAngle` | `0` |
| 解密后的文本 | `1. $1+1=2$`；另一条为 `【登录提醒】…非正式题目` |

**匿名行为**：匿名可完成握手、签名、搜题、解密；样本 `count=2` 里只有 1 条真实结果，
另 1 条是「请先在个人中心登录」提示，正式答案需带 `KDUSS`。脚本会标出登录提醒。

**错误码**：`5110 lack time param: _t_`（顶层少了 `_t_` 时实测）；`5103` 缺签名；`6` token 失效。

**备注**：页面级「旋转/摆正」不在客户端做；`wt_common.prepare_image` 只做 EXIF + 降采样 + 压缩。
证据：`preauthn1/kuaidui-books kuaidui/transport.py:56-135`、`kuaidui/codec.py:54-89`、本仓库 2026-12-30 实测。


---

### E-KD-04 大学版单题搜题

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://www.kuaiduizuoye.com/kdtools/collegesearch/singlesearch` |
| App / 版本 | 6.98.0（`vc=1690`） |
| 签名 | SIGN-KD-698；与 E-KD-03 相同，仅 `college=True` 切换路径 |
| 状态 | 🧩 源码 |

**备注**：其余字段与 E-KD-03 完全一致（`transport.py:19-20, 137`）。

---

### E-KD-05 发送短信验证码

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://passport.kuaiduizuoye.com/session/submit/tokengettokenv2` |
| App / 版本 | 6.98.0（`vc=1690`） |
| 鉴权 | `Cookie: cuid=<CUID>` |
| 签名 | SIGN-KD-698（走通用 `request(..., encrypted=False)`） |
| Content-Type | `application/x-www-form-urlencoded; charset=UTF-8` |
| 状态 | 🧩 源码（SMS HTTP 协议此前真实登录验证，2026-09 记录） |

**参数**

| 名称 | 位置 | 类型 | 必填 | 说明 |
|---|---|---|---|---|
| `phone` | body | string | 是 | 11 位中国大陆手机号；`+86` 前缀会去掉；其余格式直接报错 |

**备注**：不自动重发；返回 `data` 字符串时同样按 RC4 解码。证据：`kuaidui/auth.py:76-85`。

---

### E-KD-06 短信验证码登录

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://www.kuaiduizuoye.com/session/submit/tokenloginv2` |
| App / 版本 | 6.98.0（`vc=1690`） |
| 鉴权 | `Cookie: cuid=<CUID>` |
| 签名 | SIGN-KD-698 |
| 状态 | 🧩 源码（曾真实登录验证） |

**参数**

| 名称 | 位置 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|---|
| `phone` | body | string | 是 | — | 11 位大陆手机号 |
| `tokenCode` | body | string | 是 | — | 短信验证码（4-8 位数字） |
| `inviteCode` | body | string | 是 | 空串 | — |
| `idfa` | body | string | 是 | 空串 | — |
| `yongsterStatus` | body | int | 是 | `0` | — |

**响应字段**

| 字段 | 类型 | 说明 |
|---|---|---|
| `kduss` | string | 登录凭证，后续放进 `Cookie: KDUSS=` |
| `uid` / `userId` | int/string | `userinfov3` 校验用 |

**备注**：`kduss` 缺失即视为登录失败；不打印会话、不落日志。证据：`kuaidui/auth.py:87-92`。

---

### E-KD-07 登录态校验

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://www.kuaiduizuoye.com/kdcore/user/userinfov3` |
| App / 版本 | 6.98.0（`vc=1690`） |
| 鉴权 | `Cookie: cuid=<CUID>; KDUSS=<session>` |
| 签名 | SIGN-KD-698；业务参数整体 RC4 加密为 `data`（`encrypted=True`） |
| 状态 | 🧩 源码 |

**参数**（加密前）

| 名称 | 类型 | 必填 | 默认 |
|---|---|---|---|
| `getAchievement` | int | 是 | `0` |
| `isHitCoupon` | int | 是 | `0` |
| `scenePage` | string | 是 | `other` |

**响应**：`uid` 或 `userId` 非空即视为有效会话。证据：`kuaidui/auth.py:53-74, 94-97`。

---

### E-KD-08 整本答案单页（downloadanswer）

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://www.kuaiduizuoye.com/kdtools/book/downloadanswer` |
| App / 版本 | 6.98.0（`vc=1690`，主）；5.14.0（`vc=5140`）兼容 |
| 鉴权 | 匿名可用（**不要带登录态**；带 KDUSS 可能回 `errNo 909017 您没有权益，无法下载`） |
| 签名 | SIGN-KD-698（6.98.0）；5.14.0 用 SIGN-KD-514 |
| Content-Type | `application/x-www-form-urlencoded; charset=UTF-8` |
| 状态 | ✅ 实测（2026-12-30：页 0–18 全部取到直链，共 19 页） |

**参数（6.98.0）**

| 名称 | 位置 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|---|
| `bookId` | body | string(32hex) | 是 | — | 32 位小写 hex |
| `pageNo` | body | int | 是 | — | **0 基**页码；越界返回 `errNo 1` |
| 公共参数 | body | string | 是 | §1.1 | 与业务字段同层 |
| `nt` | body | string | 是 | `wifi` | — |
| `sign` | body | string | 是 | — | SIGN-KD-698；业务字段**直接进签名列表**，不加密、不放进 `data` |

**请求体形状**（v0.4.0 `kuaidui/api.py:82-128`）

```
&<common…>&bookId=<32hex>&pageNo=<n>&nt=wifi&sign=<core>&_t_=<秒>&kakorrhaphiophobia=<毫秒>
```

**响应**

| 字段 | 类型 | 说明 |
|---|---|---|
| `errNo` | int | `0` 成功；`1` 已到最后一页之后；`18` 软失败（可重试） |
| `data.imageUrl` | string | Base64(RC4(https 直链, 128 字符 key)) |
| 解密后 | string | `https://kd-book.cdnjtzy.com/scanimg/scan_<32hex>.jpg` |

**解密**（`kuaidui/books.py:46-60`）

```
key = CRYPTO-KD-RC4KEY(vc="1690", token)
url = rc4(base64.b64decode(imageUrl), key).decode("utf-8")
```

**固定向量 / 实测样本**

| 项 | 值 |
|---|---|
| `bookId` | `cee9bcf902dcb3ba990f58d7b7d82efe` |
| `pageNo=0` 解密后 | `https://kd-book.cdnjtzy.com/scanimg/scan_a2cfaff54abb31e355ab3dfdf63c751c.jpg` |
| `pageNo=18` 解密后 | `https://kd-book.cdnjtzy.com/scanimg/scan_14486cfc79757b75cc570b87fb53b132.jpg` |
| 页数探测 | 0–18 均成功，19 之后 `errNo 1` → 19 页；元信息 `answerCount=18`（首张为上传者署名页，客户端默认跳过） |

**错误码**

| 码 | 文案 | 含义 |
|---|---|---|
| `1` | — | 页码越界（正常终止条件） |
| `6` | `get antispam token fail` / `anti spam sign error` | token 失效或签名与字段不一致 |
| `18` | `网络悲剧啦，再努力试试～` | 软失败，重试 1–2 次 |
| `3` | — | 匿名会话过期，重新初始化即可 |
| `909017` | `您没有权益，无法下载` | **登录态账号无权益**；匿名请求不受影响 |

**5.14.0 备注**：旧版本同样走该接口，`bookId`/`pageNo` 同时出现在 query 与 body；
当时 `imageUrl` 由 `nativeGetKey` 派生 RC4 密钥，现已由 6.98.0 的 128 字符 key 统一（本节为准）。
证据：`preauthn1/kuaidui-books kuaidui/books.py:46-60`、`kuaidui/api.py:82-128`；
`junxi8686/kuaidui-downloader app/REVERSE.md:30-105, 743-768`。

---

### E-KD-09 整本答案结构（5.14.0）

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://www.kuaiduizuoye.com/kdtools/book/answeranalysis` |
| App / 版本 | 5.14.0 |
| 鉴权 | 无 |
| 签名 | 同 E-KD-08（同一 antispam 门槛） |
| 状态 | ⚠️ 部分 |

**参数**：`bookId`；`shumei`（数美设备指纹，估计可留空，未验证）。
**响应**：整本结构，`answers.count` 可作为权威页数（被 antispam 挡住，未拿到样本）。
证据：`junxi8686 app/REVERSE.md:314-336`。

---

### E-KD-10 网页端书籍页

| 项 | 值 |
|---|---|
| 方法 | `GET` |
| URL | `https://m.kuaiduizuoye.com/bookid<32hex>` |
| 鉴权 | 无 |
| 签名 | 无 |
| 状态 | ✅ 实测（2026-12-30 元信息；2026-11 网页端 20 本书复现） |

**说明**：`booksearch` 失效后，**书籍元信息从这里取**（v0.4.0 的默认路径）。页面数据在
`window.__NUXT__` 里，Nuxt 会把长字符串提成形参，解析时要先还原形参表与实参表；无 UA 请求回 `"OK"`。

**元信息字段**（`kuaidui/web.py:145-160`，实测样本）

| 字段 | 说明 |
|---|---|
| `isExist` | 0/1，书是否存在 |
| `isOnline` | 是否在线可读 |
| `bookType` | 书籍类型 |
| `bookId` | 32 位 hex |
| `name` | 书名，例：`2026年湘教考苑中考总复习初中语文全册课标版` |
| `subject` / `grade` / `term` / `version` | 学科 / 年级 / 学期 / 版本 |
| `cover` | 封面 URL |
| `doCount` | 使用/作答次数 |
| `upUname` | 上传者 |
| `answerCount` | 权威页数（样本 18；为 0 表示未上传答案，不代表请求失败） |
| `hasAnswer` | 是否有答案 |

**能力边界**：网页只下发**前 3 页**答案原图（`oriAnswers` 恒 3 条）；整本图片必须走 E-KD-08。
图片 CDN 缩放参数：`?x-oss-process=image/resize,w_<宽度>`。
证据：`preauthn1/kuaidui-books kuaidui/web.py:39-160`；`junxi8686/kuaidui-downloader README.md:15-70`。

---

### E-KD-11 Frida 桥（可选）

| 项 | 值 |
|---|---|
| 方法 | `GET` / `POST` |
| URL | `http://127.0.0.1:8710` |
| 鉴权 | 本地 |
| 状态 | 🧩 源码（`app/kd_bridge_server.py`、`app/kd_bridge.js`） |

| 方法 | 路径 | 请求 | 响应 |
|---|---|---|---|
| GET | `/health` | — | `{"ok":true,"ready":bool,"cuid":"…"}` |
| POST | `/init` | `{}` | `{"ok":true,"ready":bool}` 触发一次 antispam 握手 |
| POST | `/sign` | `{"pairs":["bookId=…","pageNo=0","appId=scancode"]}` | `{"ok":true,"sign":"<core>&_t_=…&kakorrhaphiophobia=…"}` |
| POST | `/sign_raw` | `{"param":"<base64>"}` | `{"ok":true,"sign":"<32hex>"}`（等价 `nativeGetSign`） |
| GET/POST | `/secret` | — | `{"ok":true,"secret_md5":"<32hex>"}` |
| POST | `/downloadanswer` | `{"bookId":"…","pageNo":0}` | `{"ok":true,"imageUrl":"…"}` |

**一次性取 `md5(SECRET)` 后离线**：`sign_core = md5("8&%d*[" + md5hex(SECRET) + "]@" + paramString)`，
公式只用到 `md5(SECRET)`；真机样本中 `SECRET = "3QJPbGFFQJ"`、`md5hex = 16da319cadec25d7897de248f446502f`
（**仅作向量，不是通用凭据**，随服务端令牌变化）。证据：`app/REVERSE.md:599-693, 743-757`。

---

## 4. 错误码总表（快对）

| 码 | 文案 | 出处 |
|---|---|---|
| `0` | 成功 | — |
| `6` | `get antispam token fail` / `antispam sign error` | 无 token / 网关签名错 |
| `1` | — | `downloadanswer` 页码越界（正常终止） |
| `3` | — | 匿名会话过期，重新初始化 |
| `7` | `antispam data error` | `signA` 解码失败 |
| `18` | `网络悲剧啦，再努力试试～` | `booksearch` 恒 18；软失败可重试 |
| `4000` | `need encrypted data` | `booksearch` 缺 `data` |
| `909017` | `您没有权益，无法下载` | `downloadanswer` 带登录态但账号无权益；匿名不受影响 |
| `5103` | `user params lack sign key words` | 缺 `sign` |
| `5109` | `cuid is empty` | 缺 `cuid` |
| `5110` | `lack time param: _t_` | 缺 `_t_` |
| `5112` | `client time too old` | `kakorrhaphiophobia` 用成了 epoch 毫秒 |
| `5115` | `antispam not register appId` | `appId` 非 `scancode` |

---

## 5. 卡点与未解

| 项 | 现状 | 已排除 |
|---|---|---|
| `nativeGetKey`（5.14.0 响应 RC4 密钥） | ✅ 6.98.0 已由 128 字符 key 取代 | 1152 个 `.rodata` 候选、150MB 堆内存字符串、md5/原文+salt+vc 组合全部不中 |
| `booksearch` 元信息 | ❌ 服务端失效 | 上游 0.4.0 穷举编码/字段集/签名变体/顺序/头/版本，全部 `errNo 18`；同签名打其他接口正常 → **不是缺参数** |
| 书籍元信息替代 | ✅ E-KD-10 移动端详情页（无签名） | — |
| 整本答案 | ✅ E-KD-08 `downloadanswer` 匿名逐页 | 2026-12-30 实测 0–18 页共 19 页 |
| 单题搜题匹配正确性 | ⚠️ 未验收 | 源码作者的 README 明确标注 |
| 5.14.0 `nativeSetToken` | ✅ 已解（6.98.0 等价实现） | 10 字节 token 来自 `signB[12:22]`，不是算出来的 |

**绕开 RC4 的落地路径**（5.14.0）：让 App 自己解密 `imageUrl`，抓它访问
`https://kd-book.cdnjtzy.com/scanimg/scan_*.jpg` 的明文 GET（mitmproxy + 翻页收割，`kd_harvest.py`）。
证据：`app/REVERSE.md:804-822`。

---

## 6. 复验记录

| 日期 | 项 | 结果 |
|---|---|---|
| 2026-12-30 | 短信登录（`18674211622`）→ `kduss`（len 64）→ 会话校验 `E-KD-07` | ✅ `check_session=True`；存档复用后同样通过 |
| 2026-12-30 | 6.98.0 `booksearch`（E-KD-02，**带 KDUSS**） | ❌ 仍 `errNo 18`（`网络悲剧啦，再努力试试～`），与是否登录无关 |
| 2026-12-30 | 6.98.0 单题搜题（E-KD-03，匿名，1+1=? 图） | ✅ `subject=数学`、`count=2`、`rotateAngle=0`；解密文本含 `1. $1+1=2$`，另一条为登录提醒 |
| 2026-12-30 | 6.98.0 `downloadanswer`（E-KD-08，匿名） | ✅ 页 0–18 全部返回 CDN 直链；页数探测 19；`page 19 → errNo 1` |
| 2026-12-30 | 6.98.0 `downloadanswer`（带 KDUSS） | ⚠️ `errNo 909017 您没有权益，无法下载`（登录态账号无权益；匿名正常） |
| 2026-12-30 | 上游 v0.4.0（commit `6dc7678`）复跑 | ✅ 网页元信息 `name=2026年湘教考苑…`、`answerCount=18`；`downloadanswer` 页 0 直链；页数 19 |
| 2026-12-30 | 发送短信频率 | ⚠️ 短时间重复发送返回 `errNo 21028 发送频率过快，请稍后再试`；验证码 5 分钟有效、用后即废（`21026 验证码已被使用`） |
| 2026-12-27 | 6.98.0 匿名 `initialize()`（E-KD-01 + SIGN-KD-INIT） | ✅ 成功，`vc=1690`，token 长度 10 |
| 2026-12-27 | 6.98.0 `booksearch`（E-KD-02，无 KDUSS） | ⚠️ `errNo 18`（重试一次同样） |
| 2026-11-21 | 5.14.0 真机抓包：签名公式、`_t_`、`kakorrhaphiophobia` | ✅ 与真机请求逐字节一致 |
| 2026-09-22 | 6.98.0 登录后书籍查询 161 条资源 | ✅（来源仓库私有环境） |

实测脚本：[`scripts/live_kuaidui.py`](../../scripts/live_kuaidui.py)。用法见 [scripts/README.md](../../scripts/README.md)。
