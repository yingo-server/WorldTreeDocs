# 实测脚本

三个脚本分别对应三份协议文档，全部只依赖 Python 标准库（作业精灵额外用 AES 库）。
默认不写入任何凭据；登录态存到本地文件后由 `--session` 复用。

| 脚本 | 对应文档 | 覆盖端点 | 依赖 |
|---|---|---|---|
| [`live_kuaidui.py`](live_kuaidui.py) | [docs/kuaidui-zuoyebang/01-kuaidui.md](../docs/kuaidui-zuoyebang/01-kuaidui.md) | E-KD-01 初始化、E-KD-05 发短信、E-KD-06 登录、E-KD-07 会话校验、E-KD-02 书籍答案 | 标准库 |
| [`live_zuoyebang.py`](live_zuoyebang.py) | [docs/kuaidui-zuoyebang/02-zuoyebang.md](../docs/kuaidui-zuoyebang/02-zuoyebang.md) | E-ZYB-01 握手、E-ZYB-02 搜题、E-ZYB-05 手机号状态、E-ZYB-06 发短信、E-ZYB-07 登录、E-ZYB-08 续期、E-ZYB-09 用户信息 | 标准库；搜题默认图用 Pillow（可 `--image` 替代） |
| [`live_zuoyejingling.py`](live_zuoyejingling.py) | [docs/zuoyejingling/01-zuoyejingling.md](../docs/zuoyejingling/01-zuoyejingling.md) | E-ZYJL-01 详情、E-ZYJL-02 分组、E-ZYJL-03 搜索、E-ZYJL-04 答案 | 标准库 + `cryptography`（或 `pycryptodome`） |
| [`wt_common.py`](wt_common.py) | 三份文档的签名 / 加密章节 | 变体 DES、wire 编解码、请求签名、RC4 key、RC4、SMS inbox 读取 | 标准库 |

`assets/` 里是两份**公开签名证书**的 hex（快对 / 作业帮各一份），用于 `signA` 的
`md5(cert_hex)`；不是私钥，也不含用户信息。

## 用法

### 快对

```bash
# 仅初始化
python3 scripts/live_kuaidui.py

# 发短信 + 自动从 SMS webhook 取验证码 + 登录 + 存档
python3 scripts/live_kuaidui.py --send-sms --phone 18674211622 \
  --sms-url http://server.344977.xyz:3008/ --sms-user tester --sms-pass '<pass>' \
  --session /tmp/kd_session.json

# 手动给验证码
python3 scripts/live_kuaidui.py --send-sms --phone 18674211622 --code 1234 --session /tmp/kd_session.json

# 整本答案：匿名取第 N 页 + 页数探测
python3 scripts/live_kuaidui.py --book <32hex> --page 0 --count

# 复用登录存档（不重新登录），并测会话
python3 scripts/live_kuaidui.py --session /tmp/kd_session.json --book <32hex>
```

> 注意：`downloadanswer` 请**匿名**调用。带登录态（KDUSS）且账号无权益时返回
> `errNo 909017 您没有权益，无法下载`；匿名请求正常。`--session` 只用于验证登录态本身。

### 作业帮

```bash
# 握手 + 搜题
python3 scripts/live_zuoyebang.py

# 发短信 + 自动取验证码 + 登录 + 续期 + 用户信息 + 存档
python3 scripts/live_zuoyebang.py --no-search --send-sms --phone 18674211622 \
  --sms-url http://server.344977.xyz:3008/ --sms-user tester --sms-pass '<pass>' \
  --session /tmp/zyb_session.json

# 复用登录存档
python3 scripts/live_zuoyebang.py --no-search --session /tmp/zyb_session.json

# 手动给验证码
python3 scripts/live_zuoyebang.py --no-search --phone 18674211622 --code 1234 --session /tmp/zyb_session.json
```

### 单题搜题（聚合）

```bash
python3 scripts/single_search.py                            # 默认 1+1=? 测试图
python3 scripts/single_search.py --image question.jpg --out result.json
python3 scripts/single_search.py --products zuoyebang       # 只问作业帮
python3 scripts/single_search.py --products kuaidui         # 只问快对
```

- 同一张图先做本地预处理（EXIF 方向 + 最长边 1440 + JPEG90），再分别走：
  作业帮 `antispam → /search/submit/single`；快对 `antispam → /picsearch/submit/singlesearch`。
- 输出统一结构：`{image:{sha256, rawBytes, preparedBytes}, results:[{product, ok, subject, count, picture, answerTexts}]}`。
- 2026-12-30 实测：作业帮 ✅ 数学 / count=2 / `1. $1+1=2$`、版式版；快对 ✅ 数学 / count=2 /
  `1. $1+1=2$` + 一条「登录提醒」（快对匿名只放 1 条真实结果，正式答案需 KDUSS）。

### 作业精灵

```bash
python3 scripts/live_zuoyejingling.py
python3 scripts/live_zuoyejingling.py --book 00006060210000000010 --word 实验班
# 登录后（Cookie 从 App 抓包获取，勿提交）
python3 scripts/live_zuoyejingling.py --cookie 'WrQz_f8d5_saltkey=…; WrQz_f8d5_auth=…'
```

## 登录态存档约定

- 快对：`{common, token, kakor, kduss}`；`--session` 写 `0600` 权限文件（脚本用 `write_text`，建议放到 `/tmp` 或权限 600 的目录）。
- 作业帮：`{cuid, token, kakor, zybuss}`；`--session` 同上。
- 存档文件**不要提交到 Git**（见仓库 `.gitignore` 的 `*.session.json`）。
- 快对 `KDUSS`、作业帮 `ZYBUSS` 有效期由服务端决定；失效时重新走短信登录即可。

## 2026-12-30 实测结果

| 脚本 | 结果 |
|---|---|
| `live_zuoyebang.py` | 握手 ✅、搜题 ✅（数学 / 2 条 / 解密 2 页）、手机号状态 ✅、短信登录 ✅（ZYBUSS 64）、续期 ✅、用户信息 ✅、存档复用 ✅ |
| `live_kuaidui.py` | 初始化 ✅；`booksearch` ❌ `errNo 18`（上游 0.4.0 穷举确认服务端失效，非缺参数）；`downloadanswer` 匿名 ✅ 0–18 页共 19 页、19 之后 `errNo 1`；带 KDUSS ⚠️ `errNo 909017`；存档复用 + 会话校验 ✅；短信发送曾触发 `21028 发送频率过快` |
| `live_zuoyejingling.py` | 书目详情 ✅、分组搜索 ✅（11 组）、书名搜索 / 答案 ⚠️ `code=1 请先登录` |
| `single_search.py` | 作业帮 ✅（数学 / 2 条 / 解密出答案）、快对 ✅（数学 / 2 条 / 含登录提醒） |

## 注意

- 脚本不会绕过登录、不会购买内容、不会保存验证码；验证码从自建 SMS webhook 读取，只在内存里使用。
- SMS 服务需要 HTTP Basic 认证；账号密码通过命令行参数传入，脚本不落盘、不打印。
- 服务端随时可能改版；报错原文会原样打印，便于对照文档的「复验记录」。
