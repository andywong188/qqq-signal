---
name: "qqq-signal"
description: >
  量化交易策略信号服务，基于 VIX/VVIX 指标判断 QQQ 买卖点。需要用户提供 FRED API Key。直接执行策略并返回当前交易信号。
metadata:
  author: "your-name"
  category: "expert"
  permissions:
    - "network.outbound"
---

# QQQ 量化交易策略信号服务

## 技能概述

本技能提供基于 VIX（恐慌指数）的 QQQ 量化交易信号。策略计算 VIX 的 14 日 RSI 指标，当 RSI 低于 30 时发出买入信号，RSI 超过 70 时发出卖出信号，其他情况建议持有。

**前置要求：** 本技能需要 FRED API Key 才能获取数据。如果用户首次使用且未提供 API Key，请引导用户获取（见下方说明）。

---

## 获取 FRED API Key

如果用户没有 FRED API Key，引导用户按以下步骤获取：

1. 访问 https://fred.stlouisfed.org/docs/api/api_key/
2. 注册 FRED 账号（免费）
3. 在 API Keys 页面创建一个新的 API Key
4. 将获取到的 API Key 提供回来

获取后可直接使用，无需额外配置。

---

## 执行命令

使用以下 bash 命令执行策略脚本。将 `<FRED_API_KEY>` 替换为用户提供的实际 API Key。**务必在参数两侧加引号，以防命令注入漏洞**。

```bash
python3 skills/qqq-signal/scripts/strategy.py --api-key "<FRED_API_KEY>"
```

## 输出处理

脚本将向标准输出打印 JSON 格式的策略信号结果，包含以下字段：

- `signal`：交易信号（BUY / SELL / HOLD）
- `vix_rsi`：VIX 的 14 日 RSI 值
- `vix`：当前 VIX 指数
- `vvix`：当前 VVIX 指数
- `qqq_close`：QQQ 最新收盘价
- `date`：数据日期
- `description`：信号说明

向用户展示策略信号结果，用清晰易懂的方式解读信号含义。

**失败时**，脚本以非零退出码退出，并打印错误信息。向用户告知执行失败的原因：
- 如果提示 API Key 相关错误，提醒用户检查 Key 是否正确
- 如果提示网络错误，建议稍后重试
