# 贡献指南

欢迎 issue / PR，但文档必须遵守 [docs/STANDARD.md](docs/STANDARD.md) 的格式。几条硬规则：

1. **一个端点一张卡片，一项都不许空。** 没有的内容写 `—`，并在「备注」里说明原因。
2. **签名必须给固定向量。** 新增或修改签名算法时，至少给一组「输入 → 期望输出」，
   并注明是在哪个版本 / 哪台设备 / 哪次请求上验证的。
3. **证据写到文件与行号。** 格式：`仓库路径/文件:行`（例：`preauthn1/kuaidui-books kuaidui/native.py:47-55`）。
   只从 README 转述的结论标 `🧩 源码`，不要冒充实测。
4. **版本号必须同框。** 每个端点、每个签名块都要写 `App 版本` 与 `vc / versionCode`；不同版本分段写，不要混。
5. **状态四档**：`✅ 实测`（在标注日期真实请求成功）、`🧩 源码`（只在源码里读到）、
   `⚠️ 部分`（链路通但某一步未解 / 需登录）、`❌ 失效`（实测报错或返回结构已变）。
6. **不要提交任何凭据或内容**：Cookie、KDUSS、ZYBUSS、手机号、验证码、真实 `cuid/did`、token、答案图片、
   session JSON。文中示例一律用占位符：`CUID`、`TOKEN`、`SESSION_COOKIE`、`BOOK_ID`、`BOOK_UID`。
7. **两个子目录互相独立**：`docs/kuaidui-zuoyebang/` 与 `docs/zuoyejingling/` 各自可单独阅读；
   不要写「见另一子目录第 X 节」这类跨目录依赖。

本地自检（纯文本，无依赖）：

```bash
rg -n "TODO|待补|TBD" README.md docs || true
rg -n "KDUSS=|ZYBUSS=|WrQz_f8d5_auth=|1[3-9][0-9]{9}" README.md docs || true
```

第二条命中即视为泄漏凭据，必须改成占位符。
