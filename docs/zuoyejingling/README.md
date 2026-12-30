# 作业精灵 协议文档

> 世界树第二个枝干：`handler.1010pic.com`。独立成册，不依赖其他子目录。

## 文档地图

| 文件 | 内容 |
|---|---|
| [01-zuoyejingling.md](01-zuoyejingling.md) | v5 API（主）+ 2020 微信小程序 API（备查）：公共头、MD5 签名、AES-CBC 解密、9 个端点卡片、错误码、卡点、复验记录 |
| [02-sources.md](02-sources.md) | 唯一上游仓库 `hewguo/newzyjl` 的引用边界与 2026-12-27 复验记录 |
| [`scripts/live_zuoyejingling.py`](../../scripts/live_zuoyejingling.py) | 实测脚本：详情 / 分组 / 搜索 / 答案（支持 `--cookie` 登录态） |
| [`scripts/README.md`](../../scripts/README.md) | 三个实测脚本的用法与结果 |

## 速查

| 项 | 值 |
|---|---|
| 产品 / 包名 | 作业精灵 / `com.pcncn.jj` |
| Host | `http://handler.1010pic.com` |
| 主前缀 | `/api/v5` |
| 签名 | `md5hex(url + KEY + uuid + time)`，`TIME` 为秒 |
| 签名 KEY | `HSud8%tdFe9k@we5a-a9H&d3*i)k_@dYK9$b1!%eR7kFg8R9#21Hd9@1T` |
| 响应 | Base64 → AES-128-CBC（key `dGskdP(@6Ty2Ks*9`，IV `7632870983764590`）→ `{code,msg,result}` |
| 公共头 | `VERA: 796`、`UUID`、`SIGN`、`TIME`、`CHANNEL: xiaomi`、`SDKVERSION: 27`、`User-Agent: okhttp/3.8.1` |
| 登录 | `Cookie: WrQz_f8d5_saltkey=…; WrQz_f8d5_auth=…`（不收录具体值） |

## 2026-12-27 状态

| 接口 | 结果 |
|---|---|
| `GET /api/v5/book/detail/{bookId}` | ✅ `code=0`，书名 / 年级 / 学科 / 版本 / 分卷齐全 |
| `GET /api/v5/search/onlybookgroupby?word=&groupby=` | ✅ `code=0`，返回分组与数量 |
| `GET /api/v5/search/onlybook/v3?page=&word=` | ⚠️ `code=1 请先登录` |
| `GET /api/v5/book/answer_v2/{id}/{page}` | ⚠️ `code=1 请先登录` |

## 快速开始

```text
1. 拼最终 URL（query 用 percent-encoding）
2. uuid = 32 位小写 hex；time = 秒级 epoch
3. SIGN = md5hex(url + KEY + uuid + time)
4. 带齐 6 个公共头发 GET
5. Base64 解码响应 → AES-128-CBC 解密 → 解析 {code,msg,result}
```

完整 Python 参考实现见 [01-zuoyejingling.md §2.2](01-zuoyejingling.md)。

## 说明

- 本文档只描述协议，**不收录**账号、Cookie、题目答案内容；示例书名仅作字段展示。
- 上游 `hewguo/newzyjl` 是 2021 年的项目；v5 接口在 2026-12-27 仍在线（部分接口要求登录）。
- 微信小程序 API（`/api/weixin/*`）为 2020 年形态，未复验，仅备查。
