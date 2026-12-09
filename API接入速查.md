# 武大 MaaS 接入速查（maas.whu.edu.cn）

> 实测日期：2026-11-24　实测结论：**服务在跑，路径正确，只差有效 Key**
> 实测证据：`GET /v1/models` 无 Key 返回 `401 Authentication Error, No api key passed in.`

## 0. 三个通用事实

| 项 | 值 |
|---|---|
| Base URL | `https://maas.whu.edu.cn/v1` （必须带 `/v1`） |
| 默认模型 | `deepseek-flash` （以 `/v1/models` 返回为准） |
| 认证方式 | `Authorization: Bearer <活动 Key>` |
| 协议 | OpenAI Chat Completions 兼容（**不是** Anthropic 格式，**不是** OpenAI Responses 格式） |

最容易踩的坑写在最前面：**这是 OpenAI 的 `chat/completions` 协议**。凡是要求 `responses` 协议的工具（新版 Codex 默认就是），必须把 `wire_api` 改成 `chat`，否则会报 400 或 404。

---

## 1. 先跑诊断器

```bash
python api_check.py
```

五层逐一探测：DNS → TCP → 认证(/v1/models) → 对话 → 流式。
会同时列出租户下**实际可用的模型 id**，这比任何教程都准。

带代理环境失败时：

```bash
python api_check.py --no-proxy
```

---

## 2. Codex（命令行 / 桌面版）

编辑 `~/.codex/config.toml`：

```toml
model = "deepseek-flash"
model_provider = "whu"

[model_providers.whu]
name = "WHU MaaS"
base_url = "https://maas.whu.edu.cn/v1"
env_key = "WHU_API_KEY"
wire_api = "chat"
```

然后设环境变量（PowerShell，永久）：

```powershell
[Environment]::SetEnvironmentVariable("WHU_API_KEY", "你的Key", "User")
```

**注意**：你现有 `config.toml` 里被 magpie 写入了 `model_provider = "magpie"`、`openai_base_url = http://127.0.0.1:3425/...`、`wire_api = "responses"`。加 whu 这一段后，要把顶部的 `model_provider` 改成 `whu`，否则仍然走 magpie 网关。切回去就改回 `magpie`。

---

## 3. Claude Code

**不能直连。** Claude Code 走 Anthropic Messages 协议，武大平台只提供 OpenAI Chat 协议，两者字段不兼容。三条路：

- **推荐**：用 cc-switch 之类的中转工具，把 OpenAI 兼容端点包装成 Anthropic 端点；
- 或者用支持自定义 OpenAI 端点的编码工具（Cline / Roo Code / Continue）替代；
- 或者只把 Claude Code 用于编码，把模型调用写在业务代码里直接打 OpenAI 接口。

不要试图只改 `ANTHROPIC_BASE_URL` 指到 maas——协议层面对不上，一定报错。

---

## 4. Cline / Roo Code（VS Code 插件）

Provider 选 `OpenAI Compatible`：

```
Base URL : https://maas.whu.edu.cn/v1
API Key  : <活动 Key>
Model ID : deepseek-flash
```

勾选 "Support Images" 与否无关紧要；**不要**勾选 "Use legacy completions"，这个平台只支持 chat。

---

## 5. Cherry Studio / Chatbox / Open WebUI

添加提供商 → 类型选 `OpenAI` 或 `OpenAI Compatible`：

```
API 地址  : https://maas.whu.edu.cn/v1
API 密钥  : <活动 Key>
模型名称  : deepseek-flash
```

Cherry Studio 里"获取模型列表"若失败，手动添加模型 id 即可。

---

## 6. Python SDK

```python
# pip install openai
from openai import OpenAI

client = OpenAI(
    api_key="活动Key",
    base_url="https://maas.whu.edu.cn/v1",
)
resp = client.chat.completions.create(
    model="deepseek-flash",
    messages=[{"role": "user", "content": "你好"}],
)
print(resp.choices[0].message.content)
print(resp.usage)
```

带代理环境如果报 SSL/超时：

```python
import httpx
client = OpenAI(
    api_key="活动Key",
    base_url="https://maas.whu.edu.cn/v1",
    http_client=httpx.Client(trust_env=False),   # 忽略系统代理
)
```

---

## 7. 浏览器直连（本项目 index.html 里的 AI 模块）

```js
fetch("https://maas.whu.edu.cn/v1/chat/completions", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
    "Authorization": "Bearer " + key
  },
  body: JSON.stringify({
    model: "deepseek-flash",
    messages: [{role: "user", content: "你好"}]
  })
});
```

**风险提示**：浏览器直连可能被 CORS 拦截。若被拦，用本地小后端代理，或改用 Python 脚本调用。作品里已内置降级方案（复制提示词）。

---

## 8. 错误码对照

| 现象 | 真实原因 | 处理 |
|---|---|---|
| `401 No api key passed in` | 请求头没带 Key | 检查 `Authorization` 头是否真的发出 |
| `401 Authentication Error`（带 Key 仍报） | Key 错/未激活/带空格 | 跑诊断器看 Key 指纹与长度 |
| `403` | 报名未通过或额度耗尽 | 去活动页确认状态 |
| `400 model not found` | 模型名不对 | 用 `/v1/models` 返回的 id |
| `404` | base_url 少了 `/v1` | 补全路径 |
| `429` | 当日 20 亿 Token 池抢空 | 次日 08:00 再试 |
| 连接超时 | 代理拦截或校园网限制 | `--no-proxy` 对比测试 |
| `SSL: CERTIFICATE_VERIFY_FAILED` | 代理做了证书拦截 | 关代理或导入根证书 |

---

## 9. 每日节奏（别忘）

Token 池 11/23–12/7，**每天 08:00 刷新 20 亿，先到先得**。
把重负载任务（批量生成、长文推理）排在早上 8 点后立刻跑，白天只做调试。
