# 作业精灵（Zuoye Jingling）协议文档

> 产品：作业精灵（`com.pcncn.jj`）· 后端 `handler.1010pic.com` · **v5 App API**（主）+ 2020 年微信小程序 API（备查）
> 复验日期：2026-12-27 · 文档标准：[../STANDARD.md](../STANDARD.md)
> 本文件独立成册，不依赖其他子目录。

---

## 0. 速查

| 项 | 值 |
|---|---|
| Host | `http://handler.1010pic.com`（v5 仍走 HTTP） |
| 主 API 前缀 | `/api/v5` |
| 签名 | `SIGN-ZYJL-V5`：`md5(url + KEY + uuid + time)` |
| 签名 KEY | `HSud8%tdFe9k@we5a-a9H&d3*i)k_@dYK9$b1!%eR7kFg8R9#21Hd9@1T` |
| 响应加密 | AES-128-CBC / PKCS5 / Base64；key `dGskdP(@6Ty2Ks*9`，IV `7632870983764590` |
| 公共头 | `VERA: 796`、`UUID`、`SIGN`、`TIME`、`CHANNEL: xiaomi`、`SDKVERSION: 27` |
| 鉴权 | `Cookie: WrQz_f8d5_saltkey=…; WrQz_f8d5_auth=…`（登录后；搜索 v3 / 答案接口需要） |
| 2026-12-27 状态 | 书目详情 ✅、分组搜索 ✅；`onlybook/v3` 与 `answer_v2` 返回 `code=1 请先登录` |

### 0.1 端点索引

| 编号 | 方法 | Path | 鉴权 | 状态 |
|---|---|---|---|---|
| [E-ZYJL-01](#e-zyjl-01-书目详情) | GET | `/api/v5/book/detail/{bookId}` | 无 | ✅ 实测 2026-12-27 |
| [E-ZYJL-02](#e-zyjl-02-分组搜索) | GET | `/api/v5/search/onlybookgroupby?word=&groupby=` | 无 | ✅ 实测 2026-12-27 |
| [E-ZYJL-03](#e-zyjl-03-书名搜索) | GET | `/api/v5/search/onlybook/v3?page=&word=` | Cookie | ⚠️ 2026-12-27 `code 1 请先登录` |
| [E-ZYJL-04](#e-zyjl-04-答案列表) | GET | `/api/v5/book/answer_v2/{id}/{page}` | Cookie | ⚠️ 2026-12-27 `code 1 请先登录` |
| [E-ZYJL-05](#e-zyjl-05-功能列表源码推测) | GET | `/api/v5/book/funcs/{id}` | — | 🧩 源码注释 |
| [E-ZYJL-06](#e-zyjl-06-微信小程序配置2020) | GET | `/api/weixin/config/zyjl` | 无 | 🧩 源码（2020） |
| [E-ZYJL-07](#e-zyjl-07-微信小程序搜索2020) | GET | `/api/weixin/search/onlybook?word=` | 无 | 🧩 源码（2020） |
| [E-ZYJL-08](#e-zyjl-08-微信小程序书目详情2020) | GET | `/api/weixin/book/detail/{id}` | 无 | 🧩 源码（2020） |
| [E-ZYJL-09](#e-zyjl-09-微信小程序答案2020) | GET | `/api/weixin/book/answer/{id}` | 无 | 🧩 源码（2020） |

---

## 1. 公共约定

### 1.1 请求头（v5）

| 头 | 值 | 说明 |
|---|---|---|
| `VERA` | `796` | App 版本号（`NewUtil.java:18`） |
| `UUID` | 32 位小写 hex | 每次请求随机生成（`NewUtil.getUUID()`） |
| `SIGN` | 32 位小写 hex | 见 §2.1 |
| `TIME` | 秒级 Unix 时间戳 | **秒**，不是毫秒（`System.currentTimeMillis()/1000`） |
| `CHANNEL` | `xiaomi` | 渠道 |
| `SDKVERSION` | `27` | — |
| `User-Agent` | `okhttp/3.8.1` | — |
| `Host` | `handler.1010pic.com` | — |
| `Cookie` | `WrQz_f8d5_saltkey=…; WrQz_f8d5_auth=…` | 仅登录接口需要（来源仓库的 Cookie 已失效且属个人凭据，不收录） |

### 1.2 响应外壳

所有接口返回 **Base64 文本**，解密后是 JSON：

```json
{"code": 0, "msg": "成功", "result": ...}
```

| 字段 | 类型 | 说明 |
|---|---|---|
| `code` | int | `0` 成功；`1` 表示失败（如「请先登录」） |
| `msg` | string | 中文提示（UTF-8，可能被 `\uXXXX` 转义） |
| `result` | object / array / string | 业务数据；失败时多为 `""` |

---

## 2. 签名与加密

### 2.1 SIGN-ZYJL-V5 请求签名

| 项 | 值 |
|---|---|
| 适用范围 | `/api/v5/*` 全部接口 |
| 状态 | ✅ 实测（2026-12-27：详情、分组搜索） |
| 证据 | `hewguo/newzyjl src/main/java/com/zyjl/util/NewUtil.java:53-115` |

**输入**

1. `url`：**最终请求的完整 URL**，含 scheme、host、path 与 query（query 必须与线上发送的字节一致，含 percent-encoding）；
2. `key`：固定盐 `HSud8%tdFe9k@we5a-a9H&d3*i)k_@dYK9$b1!%eR7kFg8R9#21Hd9@1T`；
3. `uuid`：本次请求的 `UUID` 头（32 位小写 hex）；
4. `time`：本次请求的 `TIME` 头（秒级 epoch）。

**步骤**

```
sign = md5hex( url + key + uuid + str(time) )      # 小写 hex
```

**注意**
- 拼接顺序是 `url` → `key` → `uuid` → `time`，**没有分隔符**；
- `uuid` 放在 `key` 与 `time` 之间（`NewUtil.java:52-55`：`url + key + uuid + currentTime`）；
- query 里的 `word` 若含中文，签名用的 URL 必须用发送时的编码形态；实测用
  `urllib.parse.urlencode` 后的 URL 签名可通过；
- 源码 `NewUtil.java:89` 的示例用未编码中文也能算出签名，说明实现里以实际发送的请求行为准；
  稳妥做法：**先确定最终 URL 字符串，再用它签名**。

**固定向量**

| 输入 | 期望输出 |
|---|---|
| `url=http://handler.1010pic.com/api/v5/book/detail/00006060210000000010`，`uuid=0123456789abcdef0123456789abcdef`，`time=1795248841` | `5cec3a2a966382415aa39d3655b6b67f` |
| `url=http://handler.1010pic.com/api/v5/search/onlybook/v3?page=1&word=%E5%AE%9E%E9%AA%8C%E7%8F%AD`，同 uuid/time | `bed41f304872c2e807d1061dc6a28a1e` |

**失效条件**：`TIME` 偏差过大或 `UUID` 重复可能被拒（未实测出具体错误码）；`SIGN` 错返回加密的失败 JSON。

### 2.2 CRYPTO-ZYJL-AES 响应解密

| 项 | 值 |
|---|---|
| 用途 | 解密所有 `/api/v5/*` 响应 |
| 算法 | AES-128-CBC / PKCS5Padding |
| Key | `dGskdP(@6Ty2Ks*9`（16 字节 ASCII） |
| IV | `7632870983764590`（16 字节 ASCII） |
| 输入 | 响应体 Base64 文本（Java `Base64.decode`） |
| 输出 | UTF-8 JSON |
| 状态 | ✅ 实测（2026-12-27） |
| 证据 | `hewguo/newzyjl src/main/java/com/zyjl/util/AES.java:36-62, 93-96` |

**固定向量**（明文 `{"code":0,"msg":"成功","result":{"x":1}}`，PKCS7 填充）：

```
jLiUPLilf5GyCyuIhaGYIBMVhAWgfaNxBDxenjJyBYR1a2Xh736GY0Z8GQdcuWI4
```

> `AES.java` 里另有 `AES/ECB/PKCS5Padding` 的 `encrypt/decrypt` 与 RSA 公钥，但响应链路用的是
> `decryptMsg → decryptCBC(str, "dGskdP(@6Ty2Ks*9")`（`AES.java:93-96`）。

**最小 Python 参考**

```python
import base64, hashlib, uuid, time, urllib.parse, urllib.request
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

KEY = b"dGskdP(@6Ty2Ks*9"
IV = b"7632870983764590"
SIGN_KEY = "HSud8%tdFe9k@we5a-a9H&d3*i)k_@dYK9$b1!%eR7kFg8R9#21Hd9@1T"

def call(path, login_cookie=None):
    url = "http://handler.1010pic.com" + path
    u = uuid.uuid4().hex
    t = int(time.time())
    sign = hashlib.md5((url + SIGN_KEY + u + str(t)).encode()).hexdigest()
    headers = {
        "VERA": "796", "UUID": u, "SIGN": sign, "TIME": str(t),
        "CHANNEL": "xiaomi", "SDKVERSION": "27", "User-Agent": "okhttp/3.8.1",
    }
    if login_cookie:
        headers["Cookie"] = login_cookie
    raw = urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20).read()
    dec = Cipher(algorithms.AES(KEY), modes.CBC(IV)).decryptor()
    data = dec.update(base64.b64decode(raw)) + dec.finalize()
    return data[:-data[-1]].decode("utf-8")   # JSON
```

---

## 3. 端点卡片

### E-ZYJL-01 书目详情

| 项 | 值 |
|---|---|
| 方法 | `GET` |
| URL | `http://handler.1010pic.com/api/v5/book/detail/{bookId}` |
| App / 版本 | 作业精灵 App（`VERA: 796`） |
| 鉴权 | 无 |
| 签名 | SIGN-ZYJL-V5 |
| 状态 | ✅ 实测（2026-12-27，`bookId=00006060210000000010`） |

**参数**

| 名称 | 位置 | 类型 | 必填 | 说明 |
|---|---|---|---|---|
| `bookId` | path | string | 是 | 20 位数字 / 字母组合的书目唯一 ID（示例 `00006060210000000010`） |

**请求示例**

```bash
URL='http://handler.1010pic.com/api/v5/book/detail/00006060210000000010'
UUID=$(python3 -c 'import uuid;print(uuid.uuid4().hex)')
TIME=$(date +%s)
KEY='HSud8%tdFe9k@we5a-a9H&d3*i)k_@dYK9$b1!%eR7kFg8R9#21Hd9@1T'
SIGN=$(python3 -c 'import hashlib,sys;print(hashlib.md5((sys.argv[1]+sys.argv[2]+sys.argv[3]+sys.argv[4]).encode()).hexdigest())' "$URL" "$KEY" "$UUID" "$TIME")
curl -s "$URL" -H "VERA: 796" -H "UUID: $UUID" -H "SIGN: $SIGN" -H "TIME: $TIME" \
  -H 'CHANNEL: xiaomi' -H 'SDKVERSION: 27' -H 'User-Agent: okhttp/3.8.1'
# 返回 Base64，按 CRYPTO-ZYJL-AES 解密
```

**响应字段**（`result`，2026-12-27 实测解密后）

| 字段 | 类型 | 说明 |
|---|---|---|
| `onlyid` | string | 与请求的 `bookId` 相同 |
| `info.bookname` | string | 书名，例：`实验班提优训练六年级数学苏教版` |
| `info.cover_big` | string | 大封面 URL |
| `info.cover` | string | 小封面 URL（带 `x-oss-process` 缩放参数） |
| `info.grade_name` | string | 年级，例：`六年级` |
| `info.subject_name` | string | 学科，例：`数学` |
| `info.version_name` | string | 版本，例：`苏教版` |
| `books[]` | array | 按年份分卷：`{year, volumes[]}` |
| `books[].volumes[]` | array | 分册：`{id, id2, cover_big, cover, volumes_name, has_content, need_jiexi, volumes_id}` |
| `qq` | string | 客服 QQ（样本为空串） |
| `showbtn` / `showbtn_share` | int | 0/1 开关 |
| `need_login` | int | 1 表示查看答案需要登录（样本为 1） |

**错误码**：`code=1`，`msg` 为中文提示（如 `请先登录`）；其他错误原样展示。

**备注**：`volumes[].id` 用于后续答案接口；`has_content=1` 表示该册有内容；
`need_jiexi=0` 表示无需解析。证据：`NewUtil.java:101-125`；实测响应字段见 [02-sources.md](02-sources.md)。

---

### E-ZYJL-02 分组搜索

| 项 | 值 |
|---|---|
| 方法 | `GET` |
| URL | `http://handler.1010pic.com/api/v5/search/onlybookgroupby?word={word}&groupby={groupby}` |
| App / 版本 | `VERA: 796` |
| 鉴权 | 无 |
| 签名 | SIGN-ZYJL-V5 |
| 状态 | ✅ 实测（2026-12-27，`word=实验班&groupby=grade`） |

**参数**

| 名称 | 位置 | 类型 | 必填 | 说明 |
|---|---|---|---|---|
| `word` | query | string | 是 | 书名关键词，UTF-8 percent-encoding |
| `groupby` | query | enum | 是 | `grade`（年级）/ `subject`（学科）/ `version`（版本） |

**请求示例**

```bash
URL="http://handler.1010pic.com/api/v5/search/onlybookgroupby?word=%E5%AE%9E%E9%AA%8C%E7%8F%AD&groupby=grade"
# 其余头与签名同 E-ZYJL-01（SIGN = md5(URL + KEY + UUID + TIME)）
```

**响应字段**（`result`，2026-12-27 实测）

| 字段 | 类型 | 说明 |
|---|---|---|
| `result[]` | array | `{id, name, count}`，例：`{"id":1,"name":"一年级","count":48}` |
| `id` | int | 分组 ID，回传给 E-ZYJL-03 的 `strWhere`（形如 `&grade=1` / `&subject=…`） |
| `name` | string | 分组名 |
| `count` | int | 该分组下的书目数量 |

**备注**：`onlybook/v3` 的 `strWhere` 参数在原实现里是把 `groupby` 选中的条件拼到 `word` 后
（`NewUtil.java:53-88` 的 `bookname + strWhere`）；具体拼接键名以抓包为准。证据：`NewUtil.java:79-99`、实测。

---

### E-ZYJL-03 书名搜索

| 项 | 值 |
|---|---|
| 方法 | `GET` |
| URL | `http://handler.1010pic.com/api/v5/search/onlybook/v3?page={page}&word={word}` |
| App / 版本 | `VERA: 796` |
| 鉴权 | `Cookie: WrQz_f8d5_saltkey=…; WrQz_f8d5_auth=…` |
| 签名 | SIGN-ZYJL-V5 |
| 状态 | ⚠️ 部分：2026-12-27 匿名实测返回 `{"code":1,"msg":"请先登录","result":""}` |

**参数**

| 名称 | 位置 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|---|
| `page` | query | int | 是 | `1` | 页码，从 1 开始 |
| `word` | query | string | 是 | — | 书名关键词 |
| `strWhere` | query 追加 | string | 否 | — | 分组条件，拼在 `word` 后（见 E-ZYJL-02 备注） |

**响应字段**（来源源码的解析模型，未实测到成功样本）

| 字段 | 类型 | 说明 |
|---|---|---|
| `result.lists[]` | array | 书目列表；映射类 `NewBookInfo`（`NewBookInfo.java`） |
| `result.count` / `total` | int | 总数（以实际返回为准） |

**备注**：2026-12-27 起匿名不可用；登录 Cookie 来自 App 内微信登录/账号登录抓包，文档不收录。
证据：`NewUtil.java:53-88`。

---

### E-ZYJL-04 答案列表

| 项 | 值 |
|---|---|
| 方法 | `GET` |
| URL | `http://handler.1010pic.com/api/v5/book/answer_v2/{id}/{page}` |
| App / 版本 | `VERA: 796` |
| 鉴权 | Cookie |
| 签名 | SIGN-ZYJL-V5 |
| 状态 | ⚠️ 部分：2026-12-27 匿名 `code 1 请先登录` |

**参数**

| 名称 | 位置 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|---|
| `id` | path | string | 是 | — | 分册 `volumes[].id`（E-ZYJL-01） |
| `page` | path | int | 是 | `0` | 页索引，源码示例为 `0` |

**响应字段**：`result` 为答案页列表（图片 URL / 结构化内容，随版本变化）。
**备注**：`getAnswer("344435")` 示例调用 `answer_v2/344435/0`（`NewUtil.java:127-153`）；另一个
`/api/v5/book/funcs/{id}` 在注释里出现，未采用。证据：`NewUtil.java:127-153`。

---

### E-ZYJL-05 功能列表（源码推测）

| 项 | 值 |
|---|---|
| 方法 | `GET` |
| URL | `http://handler.1010pic.com/api/v5/book/funcs/{id}` |
| 鉴权 | Cookie |
| 签名 | SIGN-ZYJL-V5 |
| 状态 | 🧩 源码（`NewUtil.java:137` 注释，未启用） |

**说明**：只出现在注释里，作为「答案接口的替代路径」被提到；没有成功样本，不建议作为主路径。

---

### E-ZYJL-06 微信小程序配置（2020）

| 项 | 值 |
|---|---|
| 方法 | `GET` |
| URL | `https://handler.1010pic.com/api/weixin/config/zyjl` |
| 版本 | 微信小程序 `wx_zyjl`（`wx2189ba2d1d89d758`） |
| 鉴权 | 无 |
| 签名 | SIGN-ZYJL-WX（见 §2.3） |
| 状态 | 🧩 源码（2020 年，`Util.java:57-103`） |

**响应字段**

| 字段 | 类型 | 说明 |
|---|---|---|
| `code` | int | `0` 成功 |
| `result.u` | string | 会话 uuid，后续放进 `uuid` 头 |

---

### E-ZYJL-07 微信小程序搜索（2020）

| 项 | 值 |
|---|---|
| 方法 | `GET` |
| URL | `https://handler.1010pic.com/api/weixin/search/onlybook?word={word}` |
| 参数 | `word`（URL 编码）、`strWhere`（可选，直接追加） |
| 签名 | SIGN-ZYJL-WX |
| 状态 | 🧩 源码 |

**备注**：另有 `/api/weixin/search/onlybookgroupby?word={word}&groupby={grade|subject|version}`
（`Util.java:200-240`）。响应为明文 JSON（未经过 v5 的 AES 外壳）。

---

### E-ZYJL-08 微信小程序书目详情（2020）

| 项 | 值 |
|---|---|
| 方法 | `GET` |
| URL | `https://handler.1010pic.com/api/weixin/book/detail/{bookid}` |
| 签名 | SIGN-ZYJL-WX |
| 状态 | 🧩 源码 |

---

### E-ZYJL-09 微信小程序答案（2020）

| 项 | 值 |
|---|---|
| 方法 | `GET` |
| URL | `https://handler.1010pic.com/api/weixin/book/answer/{id}` |
| 签名 | SIGN-ZYJL-WX |
| 状态 | 🧩 源码 |

---

### 2.3 SIGN-ZYJL-WX 微信小程序签名（2020，备查）

| 项 | 值 |
|---|---|
| 状态 | 🧩 源码 |
| 证据 | `hewguo/newzyjl src/main/java/com/zyjl/util/Util.java:10-15, 57-103`、`resources/md5.js` |

**输入**：`APIURL = "/api/weixin"`、`SIGN = "wxghy56@ue7y$r"`、`time`（**毫秒**）、请求 path（含 `/api/weixin` 前缀与 query）。

```
sign = md5hex("/api/weixin" + path_after_host + "wxghy56@ue7y$r" + str(time_ms))
```

**请求头**

| 头 | 值 |
|---|---|
| `charset` | `utf-8` |
| `referer` | `https://servicewechat.com/wx2189ba2d1d89d758/7/page-frame.html` |
| `appname` | `wx_zyjl` |
| `sign` | 见上 |
| `uuid` | 来自 E-ZYJL-06 的 `result.u`（`getUUID()`） |
| `model` | `MI PAD 4\|600\|912\|Android 8.1.0\|6.7.3` |
| `content-type` | `application/json` |
| `time` | 毫秒时间戳 |
| `Host` | `handler.1010pic.com` |
| `User-Agent` | 微信内置浏览器 UA（`MicroMessenger/6.7.3… Process/appbrand2`） |

**固定向量**（`md5.js` 注释旁证，`Util.java:285-295`）：

| 输入 | 期望输出 |
|---|---|
| `/api/weixin/config/zyjl` + `wxghy56@ue7y$r` + `1577259798934` | `336b928c6baaa9c924f4ba749d58ee27` |

---

## 4. 错误码

| 码 | 文案 | 含义 |
|---|---|---|
| `0` | `成功` | 正常 |
| `1` | `请先登录` | 需要 Cookie（E-ZYJL-03 / E-ZYJL-04） |

---

## 5. 卡点与未解

| 项 | 现状 |
|---|---|
| 搜索 v3 匿名 | ⚠️ `code 1 请先登录`（2026-12-27）；需登录 Cookie |
| 答案接口 | ⚠️ 需登录 Cookie；成功响应结构未采集 |
| `strWhere` 拼接键名 | 原源码只给了 `bookname + strWhere` 的形状；分组条件的具体参数名需抓包确认 |
| 微信小程序 API | 🧩 2020 年源码，2026-12-27 未复验；大概率已下线或改版 |
| App 版本对应 | 来源项目的 `VERA=796` 为 2020 年版本号；新版本 App 的 `VERA` 需按 APK 更新 |

---

## 6. 复验记录

| 日期 | 项 | 结果 |
|---|---|---|
| 2026-12-27 | E-ZYJL-01 `book/detail/00006060210000000010` | ✅ `code=0`，书名「实验班提优训练六年级数学苏教版」，5 个年份分卷 |
| 2026-12-27 | E-ZYJL-02 `onlybookgroupby?word=实验班&groupby=grade` | ✅ `code=0`，返回年级分组与数量 |
| 2026-12-27 | E-ZYJL-03 `onlybook/v3?page=1&word=实验班` | ⚠️ `code=1 请先登录` |
| 2026-12-27 | E-ZYJL-04 `answer_v2/344435/0` | ⚠️ `code=1 请先登录` |
| 2026-12-27 | `/api/v5/app/config`（探测） | ❌ HTTP 404（未收录为端点） |
| 2026-12-30 | 用 `scripts/live_zuoyejingling.py` 复跑 01/02/03/04 | 与 12-27 一致：01 ✅、02 ✅（11 组）、03/04 ⚠️ `请先登录` |

实测脚本：[`scripts/live_zuoyejingling.py`](../../scripts/live_zuoyejingling.py)。登录 Cookie 通过 `--cookie` 传入（抓包获取，勿提交）。
