# 来源与引用边界（快对 / 作业帮）

> 抓取日期：2026-12-27。只读引用，**没有复制**上游代码；文中代码片段是按文档标准重写的骨架。

## 1. frs0n/zyb-search-api

| 项 | 值 |
|---|---|
| 地址 | https://github.com/frs0n/zyb-search-api |
| 最后提交 | 2026-09-18（`更新 README.md`；前置：`Initial pure Python search API`） |
| 语言 | Python（零第三方依赖） |
| 本仓库引用 | 作业帮 14.53.0 搜题协议、`nativeGetSign` 公式、响应 RC4 解密、固定向量 |
| 关键文件 | `docs/reverse-engineering-report.md:1-137`、`src/zyb_search_api/protocol.py:14-187`、`client.py:23-275` |
| 实测证据 | README 记录 2026-09-18 在线验证通过；本仓库 2026-12-27 复跑 `samples/test-question.jpg` 通过 |
| 未引用 | 未复制其 HTTP API 服务代码、Dockerfile、测试 |

## 2. Ujhhgtg/Folio

| 项 | 值 |
|---|---|
| 地址 | https://github.com/Ujhhgtg/Folio |
| 最后提交 | 2026-10-11（`update readme`） |
| 语言 | Kotlin / Android |
| 许可 | GPL-3.0（仓库 LICENSE） |
| 本仓库引用 | 作业帮 14.47.2 的请求头指纹、整页搜题 `/search/submit/whole`、设备注册、账号与实验配置端点、`encodePhone` 字母表 |
| 关键文件 | `app/src/main/java/dev/ujhhgtg/folio/data/api/ZybProtocol.kt:19-118`、`ZybApi.kt:33-243`、`ZybCrypto.kt:10-89`、`DeviceIdentity.kt` |
| 未引用 | 未复制 UI / 数据库 / 相机代码；未复制证书 |

## 3. tiamix/zyb-sign-server

| 项 | 值 |
|---|---|
| 地址 | https://github.com/tiamix/zyb-sign-server |
| 最后提交 | 2026-05-11（`Update README.md`）；核心代码 2025-04-12（版本 14.21.0） |
| 语言 | Java（unidbg + Spring Boot） |
| 本仓库引用 | 「unidbg 黑盒签名服务」的存在与 `/api/baseutil/*` 五个方法；作为 native 输出的核对工具 |
| 关键文件 | `unidbg-boot-server/src/main/java/com/anjia/unidbgserver/web/BaseUtilController.java:22-80` |
| 未引用 | 未运行其服务；未复制 `libbaseutil.so`、`unidbg-android` 资源 |

## 4. junxi8686/kuaidui-downloader

| 项 | 值 |
|---|---|
| 地址 | https://github.com/junxi8686/kuaidui-downloader |
| 最后提交 | 2026-11-21（`feat(app): kd_harvest 增加 --run…`） |
| 语言 | Python / JavaScript（浏览器扩展） |
| 本仓库引用 | 快对 5.14.0 整本答案接口、host 判定、4 层签名拆解、`nativeGetKey` 卡点、`_t_` / `kakorrhaphiophobia` 真机结论、Frida 桥协议、网页端 3 页限制、固定向量（SECRET 样本） |
| 关键文件 | `app/REVERSE.md:1-822`、`app/kd_sign.py:73-127`、`app/kd_bridge_server.py`、`extension/src/` |
| 实测证据 | 2026-11-21 真机（Waydroid + 5.14.0）抓包；本仓库 2026-12-27 只复验了 6.98.0 链路（见来源 5） |
| 未引用 | 未复制扩展代码、未复制 APK / `.so` / 证书；文中 `SECRET` 样本只作固定向量 |

## 5. preauthn1/kuaidui-books

| 项 | 值 |
|---|---|
| 地址 | https://github.com/preauthn1/kuaidui-books |
| 最后提交 | 2026-09-22（`Skip first book image on PDF export`） |
| 语言 | Python（标准库；PDF 为可选依赖） |
| 本仓库引用 | 快对 6.98.0 初始化（`/napi/user/antispam`）、`signB` 校验、请求签名、128 字符 RC4 key、响应字段解密、书籍答案接口 `booksearch`、短信登录端点 |
| 关键文件 | `kuaidui/native.py:11-67`、`bootstrap_cipher.py:12-90`、`bootstrap_native.py:1-83`、`bootstrap.py:14-45`、`codec.py:13-89`、`auth.py:38-97`、`books.py:9-60`、`transport.py:19-135`、`app_profile.json` |
| 实测证据 | 2026-12-27 本仓库实跑：`initialize()` 成功拿到 10 字节 token；`get_book()` 匿名返回 `errNo 18` |
| 未引用 | 未复制 `pdf_export.py`、CLI、会话文件格式实现；未使用任何用户会话 |

## 6. 本仓库自测记录（2026-12-27）

| 测试 | 命令要点 | 结果 |
|---|---|---|
| 快对 6.98.0 初始化 | 调用 `kuaidui.auth.initialize()`（随机 CUID） | 成功，`vc=1690`，token 长度 10 |
| 快对 6.98.0 `booksearch` | `BookClient.get_book('cee9bcf902dcb3ba990f58d7b7d82efe')`，无 KDUSS | `SearchError 18`（重试一次相同） |
| 作业帮 14.53.0 搜题 | `zyb_search_api.search_bytes(samples/test-question.jpg)` | 成功，数学，2 条匹配，`1+1=2` |

说明：以上测试只使用公开样本与匿名初始化，没有登录任何账号。测试产生的 `cuid` / token 为一次性随机值，未记录在仓库中。
