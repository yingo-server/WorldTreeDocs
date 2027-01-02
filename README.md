# WorldTreeDocs · 世界树

[![license: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-blue.svg)](LICENSE)

学习类 App 的 HTTP 协议逆向文档。名字来自《原神》须弥的**世界树（Irminsul）**——它记录提瓦特的一切知识与记忆，
地脉的枝干各自成册，这里借它来放两棵互补的「知识树」：

| 子目录 | 覆盖产品 | 性质 |
|---|---|---|
| [`docs/kuaidui-zuoyebang/`](docs/kuaidui-zuoyebang/README.md) | **快对**（`com.kuaiduizuoye.scan`）· **作业帮**（`com.baidu.homework`） | 同一套 `libbaseutil.so` 签名家族：antispam 握手、nativeGetSign、nativeGetKey、RC4 响应解密 |
| [`docs/zuoyejingling/`](docs/zuoyejingling/README.md) | **作业精灵**（`com.pcncn.jj`） | `handler.1010pic.com` v5 API：MD5(url+key+uuid+time) 签名 + AES-CBC 响应 |

两份子文档**互相独立**：各自的 README 是入口，各自的 `sources.md` 记来源，不依赖另一边的任何章节。

> ⚠️ 仅供协议学习与研究。不收录账号、Cookie、签名 token，不搬运题目答案内容。读前请看 [DISCLAIMER.md](DISCLAIMER.md)。

```
2 个子目录 · 2 份独立文档 · 6 个上游源码仓库
3 套签名体系（KD / ZYB / ZYJL）
2026-12-27：作业帮搜题、快对 antispam 初始化、作业精灵书目详情均实测通过
```

## 这里有什么

- **统一的端点卡片**：方法 / URL / 鉴权 / 签名 / 参数表（必填、类型、默认、说明）/ 响应字段 /
  错误码 / 证据出处 / 实测状态。模板见 [`docs/STANDARD.md`](docs/STANDARD.md)。
- **统一的签名块**：输入、排序规则、拼接、编码、摘要、公式、固定向量、失效条件，一项不缺。
  这是相对 [`GoldHouseDocs`](https://github.com/yingo-server/GoldHouseDocs) 更标准的部分。
- **每篇文档都有对应实测脚本**：[`scripts/`](scripts/README.md)
  - `live_kuaidui.py`（快对：初始化 / 短信登录 / 会话校验 / 书籍答案）
  - `live_zuoyebang.py`（作业帮：握手 / 搜题 / 短信登录 / 续期 / 用户信息）
  - `live_zuoyejingling.py`（作业精灵：详情 / 分组 / 搜索 / 答案）
  - `single_search.py`（单题搜题聚合：同一张图问作业帮 + 快对，统一输出答案文本）
  - 三个脚本都支持 `--session` 存档并复用登录态；2026-12-30 已实测快对与作业帮的短信登录。
- **所有结论都带证据等级**：`✅ 实测`、`🧩 源码`、`⚠️ 部分`、`❌ 失效`，并标注来源仓库 + `file:line`。
- **2026-12-27 复验**（本机实跑）：
  - 作业帮 14.53.0：`samples/test-question.jpg` 走完握手 → 签名 → 搜索 → 多层 RC4 解密，返回
    `subject=数学`、`2` 条匹配、`1+1=2`。
  - 快对 6.98.0：匿名握手成功；`/kdtools/book/downloadanswer` 匿名取到整本 0–18 页共 19 页直链；
    移动端详情页拿到元信息；`/search/submit/booksearch` 恒 `errNo 18`（上游 v0.4.0 穷举确认服务端失效，**不是缺参数**）。
  - 作业精灵：`/api/v5/book/detail/{id}` 与 `/api/v5/search/onlybookgroupby` 解密后 `code=0`；
    `/api/v5/search/onlybook/v3`、`/api/v5/book/answer_v2/{id}/0` 返回 `code=1 请先登录`。
- **快速导航**：
  - [文档标准](docs/STANDARD.md)
  - [快对 / 作业帮 总览](docs/kuaidui-zuoyebang/README.md)
    - [快对协议](docs/kuaidui-zuoyebang/01-kuaidui.md) · [作业帮协议](docs/kuaidui-zuoyebang/02-zuoyebang.md)
    - [签名算法与固定向量](docs/kuaidui-zuoyebang/03-signatures.md) · [来源](docs/kuaidui-zuoyebang/04-sources.md)
  - [作业精灵 总览](docs/zuoyejingling/README.md)
    - [作业精灵协议](docs/zuoyejingling/01-zuoyejingling.md) · [来源](docs/zuoyejingling/02-sources.md)

## 上游源码（只读引用，不复制其代码）

| 仓库 | 最后提交 | 本仓库用它覆盖 |
|---|---|---|
| [frs0n/zyb-search-api](https://github.com/frs0n/zyb-search-api) | 2026-09-18 | 作业帮 14.53.0 单题搜题完整协议（纯 Python） |
| [Ujhhgtg/Folio](https://github.com/Ujhhgtg/Folio) | 2026-10-11 | 作业帮 14.47.2 第三方客户端：登录、设备注册、整页搜题、实验配置 |
| [tiamix/zyb-sign-server](https://github.com/tiamix/zyb-sign-server) | 2026-05-11 | 作业帮 14.21.0 unidbg 签名服务 |
| [junxi8686/kuaidui-downloader](https://github.com/junxi8686/kuaidui-downloader) | 2026-11-21 | 快对 5.14.0 整本答案接口、native 偏移、Frida 桥、网页端字段 |
| [preauthn1/kuaidui-books](https://github.com/preauthn1/kuaidui-books) | 2026-09-22 | 快对 6.98.0 初始化、签名、RC4 密钥派生、书籍答案接口 |
| [hewguo/newzyjl](https://github.com/hewguo/newzyjl) | 2021-04-04 | 作业精灵 v5 API 与签名（2026-12-27 复验仍在线） |

声明：本仓库**不包含** APK、`.so`、证书私钥、Cookie、手机号、验证码、真实设备标识或题目答案图片。
文中出现的 `cuid`、token、签名示例均为公开样本或一次性随机值。

## 与 GoldHouseDocs 的关系

`GoldHouseDocs` 记录番茄小说；`WorldTreeDocs` 记录学习类 App，沿用它的「脚本即事实来源 + 算法登记 +
固定向量自测」做法，但把文档格式固化成 [STANDARD.md](docs/STANDARD.md)：

1. 每个端点固定一张卡片，必填项不允许留空（没有就写 `—` 并说明）；
2. 每个签名固定一块「签名规格」，必须给出输入、排序、编码、公式、**至少一组固定向量**；
3. 证据必须写到 `仓库/文件:行`，并带抓取日期；版本号与 `vc` 必须同框出现；
4. 状态四档：`✅ 实测` / `🧩 源码` / `⚠️ 部分` / `❌ 失效`，禁止模糊表述。

## 许可

[AGPL-3.0](LICENSE)。文档中引用的第三方源码归其原作者所有。
