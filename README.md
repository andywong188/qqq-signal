# QQQ Signal - VIX/VVIX 量化交易策略信号服务

基于 VIX（恐慌指数）的 14 日 RSI 指标，为长期持有 QQQ（纳斯达克100 ETF）提供买卖信号的开源 OpenClaw 技能。

## 策略逻辑

| 条件 | 信号 | 含义 |
|------|------|------|
| VIX RSI < 30 | **BUY** | 市场恐慌过度，QQQ 超卖区域，建议买入 |
| VIX RSI > 70 | **SELL** | 恐慌情绪回落，建议卖出获利 |
| 其他 | **HOLD** | 中性区间，继续持有观望 |

**核心思路**：VIX 是市场恐慌情绪的晴雨表。当恐慌达到极端（RSI 超卖），往往是买入良机；当恐慌消退（RSI 超买），适合获利了结。

## 安装

### 方式一：命令行安装（推荐）

```bash
openclaw skills install github.com/andywong188/qqq-signal
```

### 方式二：手动安装

```bash
# 克隆到 OpenClaw skills 目录
git clone https://github.com/andywong188/qqq-signal.git ~/.openclaw/skills/qqq-signal
```

### 方式三：npx 安装

```bash
npx skills add andywong188/qqq-signal
```

安装后重启 OpenClaw 会话即可生效。

## 前置要求

### 1. FRED API Key（免费）

本技能使用 [FRED（联邦储备经济数据）](https://fred.stlouisfed.org/) 获取 VIX 和 NASDAQ100 数据，需要 API Key。

申请步骤：
1. 访问 https://fred.stlouisfed.org/docs/api/api_key/
2. 注册账号（免费）
3. 创建 API Key

首次使用时，OpenClaw 会引导你输入 API Key，无需提前配置。

### 2. Python 依赖

```bash
pip install fredapi requests pandas numpy
```

## 使用方式

安装后在 OpenClaw 中直接对话即可：

```
你：帮我查一下现在 QQQ 的交易信号
AI：我来为你查询最新的 QQQ 交易信号...
```

返回结果示例：

```json
{
  "signal": "BUY",
  "vix_rsi": 22.35,
  "vix": 28.75,
  "vvix": 112.40,
  "qqq_close": 452.30,
  "date": "2026-04-16",
  "description": "VIX RSI 为 22.35，低于 30 阈值，市场恐慌情绪过高，QQQ 处于超卖区域，建议买入。"
}
```

## 项目结构

```
qqq-signal/
├── README.md           # 本文件
├── SKILL.md            # OpenClaw 技能描述文件
└── scripts/
    └── strategy.py     # 策略核心代码
```

## 策略回测数据（2022-2026）

| 指标 | 数值 |
|------|------|
| 总收益率 | 78.06% |
| 基准收益率（买入持有） | 58.80% |
| 最大回撤 | 23.55% |
| 胜率 | 45.45% |
| 盈亏比 | 3.62 |
| 夏普比率 | 1.09 |
| 总交易次数 | 11 |

## 免责声明

本技能仅供学习和研究用途，不构成任何投资建议。金融市场有风险，投资需谨慎。使用者应基于自身判断做出投资决策，作者不对任何投资损失承担责任。

## License

MIT
