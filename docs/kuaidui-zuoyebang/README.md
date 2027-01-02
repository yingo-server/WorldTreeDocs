# 快对 · 作业帮 协议文档

> 世界树第一个枝干：`libbaseutil.so` 签名家族。两个产品同源，放在一起对照；作业精灵不在此目录，见
> [`../zuoyejingling/`](../zuoyejingling/README.md)。

## 文档地图

| 文件 | 内容 |
|---|---|
| [01-kuaidui.md](01-kuaidui.md) | 快对 6.98.0（主）/ 5.14.0：公共参数、请求头、握手、签名、RC4 密钥、11 个端点卡片、错误码、卡点 |
| [02-zuoyebang.md](02-zuoyebang.md) | 作业帮 14.53.0（主）/ 14.47.2 / 14.21.0：公共参数、请求头、握手、签名、响应解密、12 个端点卡片、错误码 |
| [03-signatures.md](03-signatures.md) | 算法登记表、6 个签名块、变体 DES 与 wire 编码、RC4 密钥派生、固定向量、排错清单 |
| [04-sources.md](04-sources.md) | 5 个上游仓库的最后提交、关键文件行号、引用边界、本仓库 2026-12-27 自测记录 |
| [`scripts/single_search.py`](../../scripts/single_search.py) | 单题搜题聚合：同一张图问作业帮 + 快对，输出统一 JSON |
| [`scripts/live_kuaidui.py`](../../scripts/live_kuaidui.py) | 快对实测：初始化、短信登录、会话校验、书籍答案（支持登录存档复用） |
| [`scripts/live_zuoyebang.py`](../../scripts/live_zuoyebang.py) | 作业帮实测：握手、搜题、短信登录、续期、用户信息（支持登录存档复用） |
| [`scripts/README.md`](../../scripts/README.md) | 三个实测脚本的用法与 2026-12-30 结果 |

## 产品对照

| 项 | 快对 | 作业帮 |
|---|---|---|
| 包名 | `com.kuaiduizuoye.scan` | `com.baidu.homework` |
| 主版本 / vc | 6.98.0 / `1690` | 14.53.0 / `2810` |
| 历史版本 | 5.14.0 / `5140`（样本 `660`） | 14.47.2 / `2740`；14.21.0 |
| 握手 | `POST www.kuaiduizuoye.com/napi/user/antispam` | `POST pluto.zuoyebang.com/pluto/app/antispam` |
| 核心业务 | `POST /search/submit/booksearch`（书籍答案，RC4 `data`） | `POST aisearch.zuoyebang.com/search/submit/single`（单题拍照） |
| 签名公式 | 相同：`H("8&%d*["+H(token)+"]@"+B64(sort(join(k=v))))` | 同左 |
| RC4 基础密钥 | `CRYPTO-KD-RC4KEY`（`vc=1690`） | `CRYPTO-ZYB-KEY`（`vc=2810`） |
| 证书 MD5 | `2fb53de6d38eff7109f19d68e047123b` | `0f3c509eef614432e414ce9d37f00c80` |
| 2026-12-30 状态 | 握手 ✅、单题搜题 ✅（匿名 1 条真实 + 登录提醒）、整本答案 ✅；`booksearch` ❌ | 握手 + 单题搜题 ✅、登录链 ✅ |

## 快速开始

```text
1. 选产品 → 读 0X 文档 §1（公共参数）与 §2（加密签名）
2. 握手：
   作业帮：SIGN-ZYB-INIT → 拿 token → CRYPTO-ZYB-KEY 派生 128 字符 key
   快对：  SIGN-KD-INIT  → 拿 token → CRYPTO-KD-RC4KEY 派生 128 字符 key
3. 构造业务参数 → SIGN-*-1453 / SIGN-KD-698 签名 → 发请求
4. 响应：errNo=0 → 按 CRYPTO-*-RC4 解 answers / data 字段
5. 排错查 03-signatures.md §6
```

## 状态说明

- 本文档只描述「协议怎么走」，**不收录**账号、Cookie、token 或答案内容；文中出现的 token
  `ABCDEFGHIJ`、`rsbV4048PW` 均为固定向量示例，不是可用凭据。
- `✅ 实测` 指 2026-12-27 本机或来源仓库在标注日期真实跑通；`🧩 源码` 指只在反编译/源码中读到。
- 上游仓库的源码只读引用，未复制代码；具体行号见 [04-sources.md](04-sources.md)。
