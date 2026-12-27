# 来源与引用边界（作业精灵）

> 抓取日期：2026-12-27。只读引用，**没有复制**上游代码。

## 1. hewguo/newzyjl

| 项 | 值 |
|---|---|
| 地址 | https://github.com/hewguo/newzyjl |
| 最后提交 | 2021-04-04（`作业精灵`，仓库仅 2 次提交） |
| 语言 | Java（Swing 桌面程序 + `curl` 调用） |
| 本仓库引用 | 作业精灵 v5 API 的 URL、请求头、MD5 签名、AES-CBC 响应解密；微信小程序旧 API（`/api/weixin/*`）与 `md5.js` 签名 |
| 关键文件 | `src/main/java/com/zyjl/util/NewUtil.java:18-175`（v5）、`Util.java:10-260`（微信小程序）、`AES.java:36-96`、`src/main/resources/md5.js` |
| 实测证据 | 2026-12-27 本仓库按 `NewUtil.java` 的算法复验：`/api/v5/book/detail`、`/api/v5/search/onlybookgroupby` 返回 `code=0` |
| 未引用 | 未复制 Swing UI、`NewBookInfo`/`BookInfo` 模型；未收录 `NewUtil.Cookie`（个人登录 Cookie，已失效） |

## 2. 本仓库复验记录（2026-12-27）

| 探测 | URL | 解密后结果 |
|---|---|---|
| 书目详情 | `/api/v5/book/detail/00006060210000000010` | `code=0`，`info.bookname=实验班提优训练六年级数学苏教版`，`grade_name=六年级`，`subject_name=数学`，`version_name=苏教版`，`books` 5 个年份 |
| 分组搜索 | `/api/v5/search/onlybookgroupby?word=实验班&groupby=grade` | `code=0`，`result` 为 `{id,name,count}` 数组 |
| 书名搜索 | `/api/v5/search/onlybook/v3?page=1&word=实验班` | `code=1`，`msg=请先登录` |
| 答案 | `/api/v5/book/answer_v2/344435/0` | `code=1`，`msg=请先登录` |
| 配置（探测） | `/api/v5/app/config` | HTTP 404 |

探测方式：按 `SIGN-ZYJL-V5` 用 Python 计算签名，每次请求随机 `UUID`；
`User-Agent: okhttp/3.8.1`、`VERA: 796`、`CHANNEL: xiaomi`、`SDKVERSION: 27`。
未发送任何 Cookie，未登录任何账号。

## 3. 未找到的其他公开来源

- GitHub 仓库搜索 `作业精灵` / `zuoyejingling` / `zyjl` 未发现其他协议逆向项目（`zuoyejingling` 0 条）。
- Code Search `handler.1010pic.com` 仅命中 `hewguo/newzyjl` 与广告规则文件（`LeonLin427/PRISM`，仅包名与规则，无协议）。
- 本仓库没有搬运任何题目 / 答案图片；文档中的书名、学科仅作为实测响应字段示例。
