# 作业帮（Zuoyebang）协议文档

> 产品：作业帮（`com.baidu.homework`）· 主版本 **14.53.0**（`vc=2810`）· 交叉参考 14.47.2（`vc=2740`）/ 14.21.0
> 复验日期：2026-12-27 · 文档标准：[../STANDARD.md](../STANDARD.md)
> 同目录的快对文档：[01-kuaidui.md](01-kuaidui.md)

---

## 0. 速查

| 项 | 值 |
|---|---|
| 搜题 Host | `https://aisearch.zuoyebang.com` |
| 握手 Host | `https://pluto.zuoyebang.com` |
| 设备注册 | `https://resourceserver.zybang.com` |
| 账号 | `https://passport.zybang.com`、`https://napi.zybang.com` |
| 实验/配置 | `https://abtest.zuoyebang.com`、`napi.zybang.com/napiv2/stat/appconfig` |
| 原生库 | `lib/armeabi-v7a/libbaseutil.so`（导出 `nativeInitBaseUtil` / `nativeSetToken` / `nativeGetSign` / `nativeGetKey` / `nativeGetRandom`） |
| 协议栈 | antispam 握手（变体 DES）→ 请求签名（MD5 拼串）→ RC4 响应解密 |
| 与快对的关系 | 同一个 `libbaseutil.so` 家族、同一套 `8&%d*` 前缀与变体 DES；差异见 §1.4 |
| App 公共参数 | `token=1_XPXQH3c5HRPtFHkSwi3sCCURmT25QfxM`、`vc=2810`、`vcname=14.53.0`、`appId=homework`、`channel=official`（14.53.0） |

### 0.1 版本与端点索引

| 编号 | 方法 | Host + Path | 鉴权 | 状态 |
|---|---|---|---|---|
| [E-ZYB-01](#e-zyb-01-antispam-握手) | POST | `pluto.zuoyebang.com/pluto/app/antispam` | 无 | ✅ 实测 2026-12-27 |
| [E-ZYB-02](#e-zyb-02-单题图片搜题) | POST | `aisearch.zuoyebang.com/search/submit/single` | 无（设备 token 即可） | ✅ 实测 2026-12-27 |
| [E-ZYB-03](#e-zyb-03-整页搜题whole) | POST | `aisearch.zuoyebang.com/search/submit/whole` | 无 | 🧩 源码（Folio） |
| [E-ZYB-04](#e-zyb-04-设备注册) | POST | `resourceserver.zybang.com/userident/user/getdid` | 无 | 🧩 源码（Folio） |
| [E-ZYB-05](#e-zyb-05-手机号状态) | POST | `passport.zybang.com/session/submit/checkphonestatus` | 无 | ✅ 实测 2026-12-30 |
| [E-ZYB-06](#e-zyb-06-发送短信) | POST | `passport.zybang.com/session/submit/tokenlogintoken` | 无 | ✅ 实测 2026-12-30 |
| [E-ZYB-07](#e-zyb-07-短信登录) | POST | `passport.zybang.com/session/submit/tokenlogin` | 无 | ✅ 实测 2026-12-30 |
| [E-ZYB-08](#e-zyb-08-登录续期) | POST | `passport.zybang.com/session/submit/relogin` | `Cookie: ZYBUSS` | ✅ 实测 2026-12-30 |
| [E-ZYB-09](#e-zyb-09-用户信息) | POST | `napi.zybang.com/napi/user/userinfo` | `Cookie: ZYBUSS` | ✅ 实测 2026-12-30 |
| [E-ZYB-10](#e-zyb-10-搜题实验配置) | POST | `napi.zybang.com/napiv2/stat/appconfig` | 无 | 🧩 源码（Folio） |
| [E-ZYB-11](#e-zyb-11-实验分流) | POST | `abtest.zuoyebang.com/abengine/api/client` | 无 | 🧩 源码（Folio） |
| [E-ZYB-12](#e-zyb-12-unidbg-签名服务第三方) | GET | `http://127.0.0.1:<port>/api/baseutil/*` | 本地 | 🧩 源码（tiamix） |

---

## 1. 公共参数、请求头与指纹

### 1.1 14.53.0 公共参数（`frs0n/zyb-search-api src/zyb_search_api/client.py:187-201`）

| 名称 | 示例 | 说明 |
|---|---|---|
| `cuid` | `UUID4 大写 hex + "\|0"` | 客户端实例 ID |
| `channel` | `official` | 14.53.0 样本值；14.47.2 为 `bb` |
| `token` | `1_XPXQH3c5HRPtFHkSwi3sCCURmT25QfxM` | APK 公共常量 |
| `vc` | `2810` | versionCode，进 `nativeGetKey` |
| `vcname` | `14.53.0` | — |
| `os` | `android` | — |
| `sdk` | `31` | — |
| `device` | `Pixel 6` | 可任意 |
| `pkgName` | `com.baidu.homework` | — |
| `appId` | `homework` | — |
| `androidVersion` | `12` | — |

### 1.2 请求头（14.53.0，`client.py:35-104`）

| 头 | 值 |
|---|---|
| `User-Agent` | `Mozilla/5.0 (Linux; Android 12; Pixel 6) zyb/14.53.0` |
| `Content-Type` | `application/x-www-form-urlencoded; charset=UTF-8`（握手） / `multipart/form-data; boundary=…`（搜题） |
| `X-Wap-Proxy-Cookie` | `none` |

14.47.2（Folio）另外带（`Folio …/ZybProtocol.kt:31-46`）：

| 头 | 值 |
|---|---|
| `zyb-cuid` | `cuid` |
| `zyb-did` | 设备 ID（`/userident/user/getdid` 返回） |
| `zyb-adid` | 设备 profile 里的 `adid` |
| `na__zyb_source__` | `homework` |
| `X-Zyb-Trace-Id` | `<md5(uuid)[:16]>:<同前>:0:1` |
| `X-Zyb-Trace-T` | 毫秒时间戳 |
| `Cookie` | `ZYBUSS=<session>`（登录后） |
| `Dp-Ticket` | 设备票据，可空 |

### 1.3 14.53.0 搜题业务参数（`client.py:216-246`）

`ref=2`、`logid=-1`、`bookId=0`、`isFirst=0`、`picMD5=<图片 MD5 小写>`、`thirdChannel=""`、
`wholeExtraInfo=""`、`userType=0`、`shouldDetectMulti=0`、`referer=0`、`isNewFePage=0`、`ext=""`、
`extraMsg=""`、`college=""`、`gradeId=0`、`sessionID=<uuid4 hex>`、`feSkin=1`、`aiTabStatus=""`、
`upspeed=""`、`dwspeed=""`、`etid=""`、`abtest=""`、`refererSid=""`、`firstActTime=<epoch 毫秒>`、
`isMultiImage=0`、`_t_=<秒>`、`kakorrhaphiophobia=<monotonic 毫秒>`。

14.47.2（Folio）的拍照字段（`ZybProtocol.kt:49-69`）：`picMD5` 为**大写**、`isMultiAnswer=1`、
`gradeId`、`sessionID`（`cuid + 毫秒 + 随机 int`）、`firstActTime`（设备首次激活时间，取自 `deviceJson`）、
`referer=""`、`ref=0`（拍照）/`1`（相册）、`imgCorrection=2`、`preSid=""`、`refererSid=""`、
`extraMsg={"searchTag":0}`、`feSkin=1`、`queryht=""`、`etid=""`、`abtest`、`upspeed=""`、`dwspeed=""`、
`g3flag=""`、`guideImage=""`、`metric={"imageSize":<字节数>}`。

### 1.4 与快对的差异

| 项 | 作业帮 14.53.0 | 快对 6.98.0 |
|---|---|---|
| 握手路径 | `/pluto/app/antispam`（host `pluto.zuoyebang.com`） | `/napi/user/antispam`（host `www.kuaiduizuoye.com`） |
| 搜题路径 | `/search/submit/single`、`/search/submit/whole` | `/picsearch/submit/singlesearch` |
| `signA` 明文 | `8&%d*##nonce##md5(cert_hex)##cuid` | 完全相同 |
| `signB` 解密 key | `nonce[:5] + "#G4"` | 完全相同 |
| 证书 MD5 | `0f3c509eef614432e414ce9d37f00c80`（作业帮证书） | `2fb53de6d38eff7109f19d68e047123b`（快对证书） |
| 签名输入里的时间 | `_t_` 秒、`kakorrhaphiophobia` 取 `monotonic` 毫秒 | `_t_` 秒、`kakorrhaphiophobia` 取初始化时 `elapsedRealtime` 毫秒 |
| 业务参数编码 | 直接放 multipart 文本字段 | `booksearch` 先 RC4 成 `data` |
| `picMD5` | 14.53.0 小写 / 14.47.2 大写 | 大写 |

---

## 2. 加密与签名

### 2.1 CRYPTO-ZYB-DES 变体 DES

| 项 | 值 |
|---|---|
| 用途 | `signA` 加密、`signB` 解密 |
| 算法 | DES 形状，**LSB-first bit 展开**、**PC2[35]=46**、**非 PKCS#7 填充** |
| 密钥 | `signA`：`@fG2SuLA`；`signB`：`challenge[:5] + "#G4"` |
| 填充 | 补 `0x00`×(n-1) + 末字节 `n` |
| wire 编码 | 每字节 → 反转 8 bit → 拆高/低半字节 → 各格式化为 2 位 hex（每字节 4 字符） |
| 状态 | ✅ 实测（握手 + 搜题，2026-12-27）；已与 ARM `.so` 原生函数逐字节差分验证 |
| 证据 | `frs0n/zyb-search-api src/zyb_search_api/protocol.py:14-135`；`docs/reverse-engineering-report.md:35-80` |

**三处与标准 DES 的差异**（`docs/reverse-engineering-report.md:47-58`）：

1. 字节展开为 bit 时按**低位到高位**；
2. `PC2` 表索引 35 的值为 `46`（标准 DES 为 `47`）；
3. 填充为若干 `00` 加最后一个填充长度字节。

### 2.2 SIGN-ZYB-1453 作业帮 14.53.0 请求签名

| 项 | 值 |
|---|---|
| 适用范围 | 作业帮 14.53.0（`vc=2810`）搜题接口 |
| 状态 | ✅ 实测（2026-12-27） |
| 证据 | `frs0n/zyb-search-api src/zyb_search_api/client.py:203-275`、`protocol.py:166-187` |

**输入**：搜索参数（公共 + 业务 + `_t_` + `kakorrhaphiophobia`），**不包含 `sign` 自身**。

**步骤**

1. 每个参数转成 `key=value` 字符串，按**整个字符串字典序**排序；
2. **无分隔符**拼接；
3. UTF-8 → 标准 Base64（带 `=`）；
4. `sign = md5hex("8&%d*[" + md5hex(session_token) + "]@" + base64Payload)`（小写 hex）；
5. `sign` 作为普通表单字段放进 multipart 参数集。

**注意**：是「先排序拼接、再整体 Base64」，不是「先 Base64 每个值」。

**固定向量**（`docs/reverse-engineering-report.md:85-89`）：

| 输入 | 期望输出 |
|---|---|
| `session_token="rsbV4048PW"`，`payload="YWJj"` | `12ca66351c37c5fe0e0314c7e4689d33` |

**错误码**：`_t_` 缺失 → `errNo 5110 / lack time param: _t_`；有 `_t_` 无签名 → `errNo 5103 / user params lack sign key words`。

### 2.3 SIGN-ZYB-INIT 握手（14.53.0）

| 项 | 值 |
|---|---|
| 状态 | ✅ 实测（2026-12-27） |
| 证据 | `docs/reverse-engineering-report.md:35-77`、`protocol.py:137-165` |

**signA**

```
challenge = 10 位 A-Za-z0-9 随机
明文 = "8&%d*##" + challenge + "##" + md5hex(certDER.hex()) + "##" + cuid
signA = encode_wire(变体DES_encrypt(明文, "@fG2SuLA"))
```

- 作业帮证书 DER 的 hex 的 MD5：`0f3c509eef614432e414ce9d37f00c80`（14.53.0 样本）；
- 请求：`POST https://pluto.zuoyebang.com/pluto/app/antispam`，表单 `data=signA` + 公共参数。

**signB**

```
key = challenge[:5] + "#G4"
b = 变体DES_decrypt(decode_wire(signB), key)
challenge 必须等于 b[:10]；session_token = b[12:22]（10 字节 ASCII）
```

**固定向量**（原生差分，`docs/reverse-engineering-report.md:73-76`）：

| 输入 | 期望输出 |
|---|---|
| `challenge` 取随机值，`cuid` 任意，证书为作业帮 14.53.0 证书 | `md5(cert_hex)=0f3c509eef614432e414ce9d37f00c80` |

### 2.4 SIGN-ZYB-KEY 128 字符 RC4 基础密钥（14.53.0）

| 项 | 值 |
|---|---|
| 状态 | ✅ 已与原生逐字节差分 |
| 证据 | `protocol.py:170-187`、`docs/reverse-engineering-report.md:91-107` |

```
A = md5hex("@#AIjd83#@6B")
B = md5hex(versionCode)                    # "2810"
C = md5hex("[" + token + "]@")，交换前 15 对首尾字符（中间 C[15]、C[16] 不动）
X = A + B + C；交换 X 首尾各 3 个字符
Y = X + md5hex(X)；交换 Y 前后 60 对字符 → 128 字符
```

**固定向量**（`vc=2810`, token=`rsbV4048PW`）：

```
70d9aac75172a49edb6063a473c01bb16a55a8e808bc17c8ab697e8cc07341befe888bff7cd3cab59f063880ae27736631cd22941af1d9898bc5ba70303e7918
```

与快对 `CRYPTO-KD-RC4KEY` 公式相同，仅 `vc` 与 token 不同。

### 2.5 CRYPTO-ZYB-RC4 响应解密（14.53.0）

| 项 | 值 |
|---|---|
| 状态 | ✅ 实测（2026-12-27） |
| 证据 | `client.py:105-167`、`docs/reverse-engineering-report.md:109-124` |

当 `data.answers.encryption == 1`：

1. `tids[i]` Base64 解码 → 以 128 字符基础 key 做 RC4 → 第 i 条子 key；
2. `mainPageInfo[i]` Base64 → 以子 key 做 RC4 → 得到另一层 Base64 文本；
3. 再 Base64 解码 → 以基础 key 做 RC4；
4. 若 `answers.gzip == 1`，Gzip 解压，再解析 JSON；
5. `commonPageInfo`：Base64 → 基础 key RC4 →（可选 Gzip）→ JSON；
6. 解密后的 JSON 仍可能嵌套 JSON 字符串，递归解析。

---

## 3. 端点卡片

### E-ZYB-01 antispam 握手

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://pluto.zuoyebang.com/pluto/app/antispam` |
| App / 版本 | `com.baidu.homework` / 14.53.0（`vc=2810`） |
| 鉴权 | 无 |
| 签名 | 无；`data` 是 `signA` |
| Content-Type | `application/x-www-form-urlencoded; charset=UTF-8` |
| 状态 | ✅ 实测（2026-12-27） |

**参数**

| 名称 | 位置 | 类型 | 必填 | 说明 |
|---|---|---|---|---|
| `data` | body | string | 是 | `signA`（SIGN-ZYB-INIT） |
| 公共参数（§1.1） | body | string | 是 | 与 `data` 同表单 |

**请求示例**

```bash
curl -X POST 'https://pluto.zuoyebang.com/pluto/app/antispam' \
  -H 'User-Agent: Mozilla/5.0 (Linux; Android 12; Pixel 6) zyb/14.53.0' \
  -H 'X-Wap-Proxy-Cookie: none' \
  -H 'Content-Type: application/x-www-form-urlencoded; charset=UTF-8' \
  --data-urlencode 'data=<signA>' --data-urlencode 'cuid=<CUID>' -d 'channel=official&token=...&vc=2810&vcname=14.53.0&os=android&sdk=31&device=Pixel+6&pkgName=com.baidu.homework&appId=homework&androidVersion=12'
```

**响应字段**

| 字段 | 类型 | 说明 |
|---|---|---|
| `errNo` | int | `0` 成功 |
| `data.data` | string | `signB`（wire 编码） |
| `errstr` | string | 错误文案 |

**备注**：`errNo != 0` 时把整个 JSON 打印出来（`client.py:210-212`）。

---

### E-ZYB-02 单题图片搜题

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://aisearch.zuoyebang.com/search/submit/single` |
| App / 版本 | 14.53.0（`vc=2810`） |
| 鉴权 | 无（只要握手拿到的 session_token） |
| 签名 | SIGN-ZYB-1453 |
| Content-Type | `multipart/form-data; boundary=----zyb-client-<hex>` |
| 状态 | ✅ 实测（2026-12-27：`subject=数学`、`matchCount=2`、答案含 `1+1=2`） |

**参数**

| 名称 | 位置 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|---|
| `image` | multipart | binary | 是 | — | 文件字段名 `image`，文件名 `image`；`Content-Type: application/octet-stream` |
| §1.1 公共参数 | multipart | string | 是 | — | `channel=official`、`vc=2810` 等 |
| §1.3 业务参数 | multipart | string | 是 | — | 含 `picMD5`、`sessionID`、`firstActTime`、`_t_`、`kakorrhaphiophobia` |
| `sign` | multipart | string | 是 | — | SIGN-ZYB-1453 |

**响应字段**

| 字段 | 类型 | 说明 |
|---|---|---|
| `errNo` | int | `0` 成功 |
| `data.sid` | string | 会话 ID |
| `data.searchInfo.subjectName` | string | 学科 |
| `data.answers.count` | int | 匹配条数 |
| `data.picture.url` | string | 题目图片 |
| `data.answers.encryption` / `gzip` | int | 是否加密 / 是否 gzip |
| `data.answers.mainPageInfo[]` / `commonPageInfo` | array/string | 加密载荷，按 §2.5 解密 |
| `data.answers.tids[]` | array | 每条答案的子 key 密文 |

**错误码**

| 码 | 文案 | 含义 |
|---|---|---|
| `5110` | `lack time param: _t_` | 缺 `_t_` |
| `5103` | `user params lack sign key words` | 缺 `sign` |

**图片预处理：本地做什么、服务端做什么**

| 步骤 | 本地（客户端） | 证据 |
|---|---|---|
| EXIF 方向校正 | ✅ 8 种 orientation 全处理（相册先旋转再采样；拍照先采样再旋转） | `Folio SearchImageProcessor.kt:30-90, 120-140` |
| 缩放 | ✅ 最长边按 1440 目标取 `inSampleSize` 降采样 | `:95-101` |
| 压缩 | ✅ JPEG quality 90（相册路径先 JPEG100 再采样） | `:30-80` |
| 裁切 / 透视 / 去倾斜 | ❌ 客户端不做（注释 “without extra crops”，代码无变换） | `:10-16` |
| 几何校正 | ✅ 由服务端按 `imgCorrection=2` 处理 | `ZybProtocol.kt:60` |
| 体积上报 | `metric={"imageSize":<压缩后字节数>}` | `ZybProtocol.kt:68` |

因此“扁平化/工整化”不在客户端发生：客户端只负责方向、缩放与压缩，校正参数随请求交给服务端。
`data.picture.url` 回传的是上传原图（实测尺寸 640×240 与原图一致，无可见变换）。

**答案提取**（本仓库脚本 `collect_texts`）：解密后 `mainPageInfo` 是**嵌套 JSON 字符串数组**
（`[ [{...}] ]`），先递归 `json.loads` 再取 `answer_list[].text_list[].unit_list[].text`，
去掉 HTML 标签；同时保留 `commonPageInfo`。

**实测样本**（2026-12-30，1+1=? 图）

| 项 | 值 |
|---|---|
| 学科 / 条数 | `数学` / `2` |
| 解密文本 | `1. $1+1=2$`；`1. $\displaylines{1+1=2 …}$`；另含一条 `【登录提醒】…` |
| `picture.url` | `https://image10-zyb.cdnjtzy.com/zyb10_<32hex>.jpg` |
| 超时/软错 | `errNo 18` 可重试；脚本对 `errNo != 0` 原样打印 |

**备注**：本地 HTTP 封装见 `frs0n/zyb-search-api src/zyb_search_api/api.py`（`/v1/search`、
`/healthz`、`/openapi.json`；请求体上限 15 MiB、图片解码上限 12 MiB）。

---

### E-ZYB-03 整页搜题（whole）

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://aisearch.zuoyebang.com/search/submit/whole` |
| App / 版本 | 14.47.2（`vc=2740`，Folio） |
| 鉴权 | 无 |
| 签名 | SIGN-ZYB-1453 同构（`ZybCrypto.computeSign`） |
| Content-Type | `multipart/form-data`（带 `image`） |
| 状态 | 🧩 源码（`Folio …/ZybApi.kt:163-179`） |

**说明**：字段同 §1.3 的 14.47.2 版；响应由 `decodeSearch` 解 `tids` / `angles` / `locs` /
`mainPageInfo` / `commonPageInfo`；`encode==1` 时不做 RC4，`encryption==1` 时用 `tids[i]` 当子 key。
需要先用 E-ZYB-10 取 `searchAbKeys.whole`，再用 E-ZYB-11 取实验值，拼成 `abtest` JSON。
**证据**：`ZybApi.kt:163-243`、`ZybCrypto.kt:61-89`。

---

### E-ZYB-04 设备注册

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://resourceserver.zybang.com/userident/user/getdid` |
| App / 版本 | 14.47.2（Folio） |
| 签名 | 需要（`php 参数` + SIGN-ZYB-1453） |
| 状态 | 🧩 源码（`ZybApi.kt:44-49`） |

**参数**

| 名称 | 位置 | 类型 | 必填 | 说明 |
|---|---|---|---|---|
| `param` | body | string | 是 | 设备注册链加密串（由 `DeviceIdentity` 生成） |

**响应**：`data.did`（非空即成功）。**证据**：`ZybApi.kt:44-49`、`DeviceIdentity.kt`。

---

### E-ZYB-05 手机号状态

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://passport.zybang.com/session/submit/checkphonestatus` |
| App / 版本 | 14.47.2（Folio） |
| 签名 | 需要 |
| 状态 | ✅ 实测（2026-12-30）+ 🧩 源码（`ZybApi.kt:51-52`） |

**参数**：`phone`（`ZybCrypto.encodePhone` 自定义字母表 Base64，`ZybCrypto.kt:16,54-59`）。
**响应**：`data` 为状态对象。

---

### E-ZYB-06 发送短信

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://passport.zybang.com/session/submit/tokenlogintoken` |
| App / 版本 | 14.47.2（Folio） |
| 签名 | 需要 |
| 状态 | ✅ 实测（2026-12-30）+ 🧩 源码（`ZybApi.kt:54-58`） |

**参数**

| 名称 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `phone` | string | 是 | — | `encodePhone(phone)` |
| `division` | string | 是 | `1` | — |
| `type` | string | 是 | `""` | — |
| `channelType` | string | 是 | `1` | — |
| `ticket` | string | 是 | — | 图形验证票据 |
| `randstr` | string | 是 | — | 图形验证串 |

---

### E-ZYB-07 短信登录

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://passport.zybang.com/session/submit/tokenlogin` |
| App / 版本 | 14.47.2（Folio） |
| 签名 | 需要 |
| 状态 | ✅ 实测（2026-12-30）+ 🧩 源码（`ZybApi.kt:60-68`） |

**参数**：`phone`（编码后）、`randtoken`（验证码）、`division=1`、`fr=""`、`ticket=""`、
`randstr=""`、`yongsterStatus=0`。
**响应**：`data.zybuss` → 后续作为 `Cookie: ZYBUSS=`。

---

### E-ZYB-08 登录续期

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://passport.zybang.com/session/submit/relogin` |
| App / 版本 | 14.47.2（Folio） |
| 鉴权 | `Cookie: ZYBUSS` |
| 签名 | 需要 |
| 状态 | ✅ 实测（2026-12-30）+ 🧩 源码（`ZybApi.kt:70-74`） |

**响应**：`data.zybuss`（新的登录凭证）。无 ZYBUSS 时客户端直接报 `ApiException(3, "请先登录")`。

---

### E-ZYB-09 用户信息

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://napi.zybang.com/napi/user/userinfo` |
| App / 版本 | 14.47.2（Folio） |
| 鉴权 | `Cookie: ZYBUSS` |
| 签名 | 需要 |
| 状态 | ✅ 实测（2026-12-30）+ 🧩 源码（`ZybApi.kt:76-77`） |

**响应**：`data.user.uid` 等字段，供 E-ZYB-11 使用。

---

### E-ZYB-10 搜题实验配置

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://napi.zybang.com/napiv2/stat/appconfig` |
| App / 版本 | 14.47.2（Folio） |
| 签名 | 需要 |
| 状态 | 🧩 源码（`ZybApi.kt:80-98`） |

**参数**：`grade`、`phoneType`（按品牌映射：`huawei`/`xiaomi`/`oppo`/`vivo`/`meizu`/`other`）、
`currentVersion=0`、`isNewUser=1`、`uninstallNewUser=exp1`、`abKVs={}`、`userHasShowPet=0`。
**响应**：`data.searchAbKeys.whole`（实验 key 数组）。

---

### E-ZYB-11 实验分流

| 项 | 值 |
|---|---|
| 方法 | `POST` |
| URL | `https://abtest.zuoyebang.com/abengine/api/client` |
| App / 版本 | 14.47.2（Folio） |
| 签名 | 需要 |
| 状态 | 🧩 源码（`ZybApi.kt:99-121`） |

**参数**：`cuid`、`appId=homework`、`userid`、`params=[]`、`lastGetTime=""`、`etag=""`、
`os=android`、`v=1`、`requestType=launch`。
**响应**：`data.ab[]`，每项 `{key, value}`；按 E-ZYB-10 的 `whole` 列表组装成 `abtest` JSON。

---

### E-ZYB-12 unidbg 签名服务（第三方）

| 项 | 值 |
|---|---|
| 方法 | `GET` |
| URL | `http://127.0.0.1:<port>/api/baseutil/<method>` |
| 版本 | 作业帮 14.21.0（`tiamix/zyb-sign-server`） |
| 状态 | 🧩 源码 |

| 路径 | 参数 | 返回 |
|---|---|---|
| `/nativeInitBaseUtil` | `cuid` | `signA` |
| `/nativeSetToken` | `cuid, signA, signB` | `bool` |
| `/nativeGetRandom` | `cuid` | 随机串 |
| `/nativeGetSign` | `payload, cuid` | 32 位签名 |
| `/nativeGetKey` | `cuid`（版本取服务端常量） | 128 字符 RC4 key |

**说明**：unidbg 加载 `lib/armeabi-v7a/libbaseutil.so`，按 cuid 缓存 `BaseUtilService` 实例。
适合在 App 升级后快速核对 native 输出，不替代纯算法实现。

---

## 4. 错误码总表（作业帮）

| 码 | 文案 / 含义 | 出处 |
|---|---|---|
| `3` | 登录状态已失效 | `ZybApi.kt:205-208` |
| `6` | 签名会话已失效 | `ZybApi.kt:205-208` |
| `99` | 账号在别处登录 | `ZybApi.kt:205-208` |
| `822001` | 未找到题目 | `ZybApi.kt:205-208` |
| `5103` | `user params lack sign key words` | 搜题无签名 |
| `5110` | `lack time param: _t_` | 搜题缺 `_t_` |

---

## 5. 卡点与注意

| 项 | 说明 |
|---|---|
| 版本绑定 | 14.53.0 与 14.47.2 的 `channel`、部分业务字段不同；签名公式相同，但不要混用字段集 |
| `picMD5` 大小写 | 14.53.0 小写，14.47.2 大写，服务端都接受，按版本对齐最稳 |
| `firstActTime` | 14.53.0 取当前毫秒；14.47.2 取设备身份里的首次激活时间 |
| `sessionID` | 14.53.0 为 uuid4 hex；14.47.2 为 `cuid + 当前毫秒 + 随机 int` |
| 登录/图形验证 | Folio 只写到短信流程，图形验证票据 `ticket/randstr` 由验证码服务提供 |
| 旧版本 | 14.21.0 可由 unidbg 跑 native，但业务字段以 14.53.0 / 14.47.2 为主 |

---

## 6. 复验记录

| 日期 | 项 | 结果 |
|---|---|---|
| 2026-12-30 | 14.53.0 单题搜题（生成 1+1=? 图，经本地 EXIF/1440/JPEG90 预处理） | ✅ `subject=数学`、`count=2`、解密出 `1. $1+1=2$` 与 `displaylines` 版式；`picture.url` 尺寸与原图一致 |
| 2026-12-30 | 14.47.2 短信登录全链路：E-ZYB-05 → 06 → 07 → 08 → 09（手机号 `18674211622`） | ✅ 手机号状态 `errNo=0`；短信到达；`ZYBUSS` len 64；续期 `errNo=0`；用户信息 `errNo=0`（`user/medalList/vip/schoolStatus/vipStatus/…`） |
| 2026-12-30 | 登录存档复用（`--session`） | ✅ 直接读 `ZYBUSS` 后复验续期 + 用户信息，无需重发短信 |
| 2026-12-27 | 14.53.0 单题搜题（E-ZYB-01 + E-ZYB-02），样本 `samples/test-question.jpg` | ✅ `errNo=0`，数学，2 条匹配，答案 `1+1=2` |
| 2026-09-18 | 14.53.0 单题搜题全链路 | ✅ 来源仓库实跑记录 |
| 2026-10-11 | 14.47.2 客户端源码（Folio）登录/整页搜题/设备注册 | 🧩 仅源码，未见运行记录 |
| 2026-05-11 | 14.21.0 unidbg 签名服务 | 🧩 源码 + 单元测试 |

实测脚本：[`scripts/live_zuoyebang.py`](../../scripts/live_zuoyebang.py)。用法见 [scripts/README.md](../../scripts/README.md)。
