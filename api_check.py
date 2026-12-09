#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
武汉大学大模型服务平台接入诊断器
================================================
用途：一次运行，定位 API "没通"到底卡在哪一层。

用法：
    python api_check.py                 # 交互输入 Key
    python api_check.py 你的KEY          # 直接带 Key
    python api_check.py --no-proxy      # 绕过系统代理再测一遍（代理是头号嫌疑）

只依赖 Python 标准库，不需要 pip install 任何东西。
脚本不会把 Key 写到任何文件，也不会打印完整 Key。
"""

import json
import os
import socket
import ssl
import sys
import time
import urllib.error
import urllib.request

BASE_URL = "https://maas.whu.edu.cn/v1"
HOST = "maas.whu.edu.cn"
DEFAULT_MODEL = "deepseek-flash"

# Windows 控制台中文兼容
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def title(text):
    print("\n" + "=" * 68)
    print(text)
    print("=" * 68)


def ok(msg):
    print("  [OK]   " + msg)


def fail(msg):
    print("  [FAIL] " + msg)


def warn(msg):
    print("  [WARN] " + msg)


def info(msg):
    print("         " + msg)


# ---------------------------------------------------------------- Key 检查
def inspect_key(raw):
    """检查 Key 的常见复制错误，返回 (清理后的 Key, 问题列表)"""
    issues = []
    k = raw.strip()

    if raw != k:
        issues.append("首尾夹带了空白/换行字符（已自动清除）")
    if any(c in k for c in (" ", "\t", "\n", "\r", "\u00a0")):
        issues.append("Key 中间存在空白字符")
    if not k.isascii():
        issues.append("Key 里含中文/全角字符——大概率是复制时带进了中文标点")
    if k.lower().startswith("bearer "):
        issues.append("Key 前面误带了 'Bearer ' 前缀（代码里会自动加，重复会 401）")
    if len(k) >= 2 and k[0] in "\"'“”" and k[-1] in "\"'“”":
        issues.append("Key 被引号包裹了（应去掉引号）")
    if "sk-" in k.lower() and not k.lower().startswith("sk-"):
        issues.append("Key 前面还粘着别的内容")
    if len(k) < 16:
        issues.append("长度只有 %d 位，明显偏短，可能没复制完整" % len(k))
    return k, issues


def mask(k):
    if len(k) <= 10:
        return "*" * len(k)
    return k[:6] + "*" * (len(k) - 10) + k[-4:]


# ---------------------------------------------------------------- HTTP
def http(method, path, key=None, payload=None, timeout=30,
         stream=False, use_proxy=True):
    url = BASE_URL + path
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "text/event-stream" if stream else "application/json")
    if key:
        req.add_header("Authorization", "Bearer " + key)

    handlers = []
    if not use_proxy:
        handlers.append(urllib.request.ProxyHandler({}))
    opener = urllib.request.build_opener(*handlers)

    t0 = time.time()
    try:
        resp = opener.open(req, timeout=timeout)
        body = resp.read().decode("utf-8", "replace")
        return resp.status, body, time.time() - t0, None
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        return e.code, body, time.time() - t0, None
    except ssl.SSLError as e:
        return None, "", time.time() - t0, "SSL: %s" % e
    except urllib.error.URLError as e:
        return None, "", time.time() - t0, "URLError: %s" % e
    except socket.timeout:
        return None, "", time.time() - t0, "连接超时"
    except Exception as e:
        return None, "", time.time() - t0, "%s: %s" % (type(e).__name__, e)


def explain(status, body):
    b = (body or "").lower()
    if status == 400:
        if "model" in b:
            return "模型名不被接受。用 /v1/models 返回的 id 原样填写 model 字段。"
        return "请求体格式有问题，检查 JSON 字段拼写。"
    if status == 401:
        return ("Key 无效或未激活。三种常见原因：① 复制时多了空格/换了字符；"
                "② 用的不是活动页领取的 Key；③ 还没完成智慧珞珈认证与报名。")
    if status == 403:
        return "Key 有效但没权限：可能报名未通过、额度已用尽，或 Key 不属于本次活动。"
    if status == 404:
        return "路径或模型不存在。base_url 必须精确到 /v1。"
    if status == 429:
        return "请求过频或当日 20 亿 Token 池已抢空，次日 08:00 刷新后再试。"
    if status and status >= 500:
        return "平台服务端异常，稍后重试；持续报错去官方 QQ 群反馈。"
    return ""


# ---------------------------------------------------------------- 主流程
def main():
    args = [a for a in sys.argv[1:]]
    use_proxy = True
    if "--no-proxy" in args:
        args.remove("--no-proxy")
        use_proxy = False

    title("武汉大学大模型服务平台 · 接入诊断")
    print("  目标地址 : %s" % BASE_URL)
    print("  默认模型 : %s" % DEFAULT_MODEL)
    print("  Python   : %s" % sys.version.split()[0])

    # 代理环境
    proxies = {k: v for k, v in os.environ.items()
               if k.lower() in ("http_proxy", "https_proxy", "all_proxy")}
    if proxies:
        warn("检测到系统代理，请求会经代理转发：")
        for k, v in proxies.items():
            info("%s = %s" % (k, v))
        info("如果下面登录层就失败，重跑： python api_check.py --no-proxy")
    else:
        info("未检测到系统代理，直连。")

    # Key
    if args:
        raw_key = args[0]
    else:
        print("\n  请粘贴活动 API Key（输入时不回显更安全，这里为方便直接回车确认）：")
        try:
            raw_key = input("  Key > ")
        except EOFError:
            raw_key = ""

    key = ""
    if raw_key.strip():
        key, issues = inspect_key(raw_key)
        print("\n  Key 指纹: %s  （长度 %d）" % (mask(key), len(key)))
        if issues:
            for it in issues:
                warn("Key 格式问题：" + it)
        else:
            ok("Key 格式检查通过（无空白、无引号、纯 ASCII）")
    else:
        warn("未提供 Key，将只测试网络与接口可达性（预期返回 401）")

    # 1. DNS
    title("第 1 层 / DNS 解析")
    try:
        infos = socket.getaddrinfo(HOST, 443, socket.AF_INET)
        ips = sorted({i[4][0] for i in infos})
        ok("解析成功 → %s" % ", ".join(ips))
        if not any(ip.startswith(("202.", "10.", "172.", "192.168.")) for ip in ips):
            warn("解析到的是公网地址，若平台限校园网访问可能受限")
    except Exception as e:
        fail("解析失败：%s" % e)
        info("检查网络连接；校园网/VPN 是否在正常状态。")
        return

    # 2. TCP
    title("第 2 层 / TCP 443 连通性")
    t0 = time.time()
    try:
        s = socket.create_connection((HOST, 443), timeout=10)
        s.close()
        ok("443 端口可连接（%.0f ms）" % ((time.time() - t0) * 1000))
    except Exception as e:
        fail("无法建立连接：%s" % e)
        info("大概率是代理拦住了。用 --no-proxy 重跑对比。")
        return

    # 3. 认证（/v1/models）
    title("第 3 层 / 认证与模型列表  GET /v1/models")
    status, body, dt, err = http("GET", "/models", key=key or None,
                                 use_proxy=use_proxy)
    if err:
        fail("%s（%.1fs）" % (err, dt))
        info("若代理开启，试 --no-proxy；若仍失败，可能是证书拦截。")
    elif status == 200:
        ok("认证通过（%.2fs）" % dt)
        model_ids = []
        try:
            js = json.loads(body)
            items = js.get("data") or js.get("models") or []
            for it in items:
                if isinstance(it, dict):
                    model_ids.append(it.get("id") or it.get("name") or "")
                elif isinstance(it, str):
                    model_ids.append(it)
        except Exception:
            pass
        model_ids = [m for m in model_ids if m]
        if model_ids:
            print("\n  可用模型（共 %d 个）：" % len(model_ids))
            for m in model_ids[:40]:
                mark = "  ← 教程里的默认模型" if m == DEFAULT_MODEL else ""
                print("      - %s%s" % (m, mark))
            if DEFAULT_MODEL not in model_ids:
                warn("列表里没有 '%s'，model 字段必须改成上面的某个 id"
                     % DEFAULT_MODEL)
        else:
            info("返回体未解析出模型列表，原始内容前 300 字：")
            info(body[:300])
    elif status == 401:
        fail("认证失败 401（%.2fs）" % dt)
        print("\n  平台返回：%s" % body[:300])
        print("\n  诊断：%s" % explain(status, body))
    else:
        fail("HTTP %s（%.2fs）" % (status, dt))
        print("\n  平台返回：%s" % body[:300])
        print("\n  诊断：%s" % explain(status, body))

    # 4. 非流式对话
    title("第 4 层 / 对话补全  POST /v1/chat/completions")
    payload = {
        "model": DEFAULT_MODEL,
        "messages": [{"role": "user", "content": "只回复两个字：通了"}],
        "max_tokens": 32,
    }
    status, body, dt, err = http("POST", "/chat/completions", key=key or None,
                                 payload=payload, timeout=60, use_proxy=use_proxy)
    if err:
        fail("%s（%.1fs）" % (err, dt))
        info("连接层失败，同第 3 层排查思路。")
    elif status == 200:
        ok("对话成功（%.2fs）" % dt)
        try:
            js = json.loads(body)
            msg = js["choices"][0]["message"]["content"]
            usage = js.get("usage", {})
            print("\n  模型回复：%s" % msg)
            print("  Token 用量：prompt=%s completion=%s total=%s"
                  % (usage.get("prompt_tokens"), usage.get("completion_tokens"),
                     usage.get("total_tokens")))
            print("\n  >>> 到这里说明 API 已经完全打通，可以直接写代码了。")
        except Exception:
            info("返回体解析异常，原始内容前 300 字：")
            info(body[:300])
    else:
        fail("HTTP %s（%.2fs）" % (status, dt))
        print("\n  平台返回：%s" % body[:400])
        print("\n  诊断：%s" % explain(status, body))
        if status == 400:
            info("把 model 换成第 3 层列出的任意一个 id 再试。")

    # 5. 流式
    title("第 5 层 / 流式输出  stream=true")
    payload_stream = {
        "model": DEFAULT_MODEL,
        "messages": [{"role": "user", "content": "数到三"}],
        "stream": True,
        "max_tokens": 32,
    }
    status, body, dt, err = http("POST", "/chat/completions", key=key or None,
                                 payload=payload_stream, timeout=60, stream=True,
                                 use_proxy=use_proxy)
    if err:
        fail("%s（%.1fs）" % (err, dt))
    elif status == 200:
        chunks = [ln for ln in body.splitlines() if ln.startswith("data:")]
        if chunks:
            ok("流式正常，收到 %d 个 SSE 数据块（%.2fs）" % (len(chunks), dt))
        else:
            warn("返回 200 但不是 SSE 格式，可能平台忽略了 stream 参数")
    else:
        fail("HTTP %s（%.2fs）" % (status, dt))
        print("  平台返回：%s" % body[:300])

    # 汇总
    title("结论")
    print("""  若第 3 层 401 → Key 问题（最常见）。逐项核对：
      · Key 是否从活动专属入口领取，而不是个人 Key
      · 复制时是否带入了空格、换行、中文标点
      · 是否已完成智慧珞珈认证 + 报名

  若前三层都过、第 4 层报 model 错 → 模型名写错：
      · 用第 3 层列出的 id 原样填进 model 字段

  若连接超时 → 网络层：
      · python api_check.py --no-proxy 再跑一次
      · 关掉代理软件或在代理里把 maas.whu.edu.cn 设为直连

  若 429 → 当日 20 亿 Token 被抢空，次日 08:00 刷新后再试。

  配置模板（OpenAI SDK 兼容）：
      base_url = "%s"
      api_key  = "<你的活动 Key>"
      model    = "%s"
""" % (BASE_URL, DEFAULT_MODEL))


if __name__ == "__main__":
    main()
