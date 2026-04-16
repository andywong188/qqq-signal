"""
QQQ 量化交易策略 - VIX/VVIX 信号服务

基于 VIX 的 RSI(14) 指标判断 QQQ 买卖信号：
- RSI < 30 → BUY（恐慌超卖，买入机会）
- RSI > 70 → SELL（恐慌过度，卖出信号）
- 其他 → HOLD（持有观望）

使用方式：
    python3 strategy.py --api-key <FRED_API_KEY>
"""

import sys
import json
import argparse
import datetime
import numpy as np
import pandas as pd
import requests
from io import StringIO
from fredapi import Fred


def calculate_rsi(series, period=14):
    """计算 RSI（相对强弱指标）"""
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))


def fetch_vvix_data(start_date, end_date):
    """从 CBOE 获取 VVIX 数据"""
    url = "https://cdn.cboe.com/api/global/us_indices/daily_prices/VVIX_History.csv"
    response = requests.get(url, timeout=15)
    response.raise_for_status()

    vvix_df = pd.read_csv(StringIO(response.text))
    vvix_df["DATE"] = pd.to_datetime(vvix_df["DATE"], errors="coerce")
    vvix_df.set_index("DATE", inplace=True)
    vvix_df = vvix_df[(vvix_df.index >= start_date) & (vvix_df.index <= end_date)]

    for col in ["CLOSE", "Close"]:
        if col in vvix_df.columns:
            vvix_df.rename(columns={col: "VVIX"}, inplace=True)
            break

    return vvix_df


def get_current_signal(api_key):
    """
    获取最新的 QQQ 交易信号。

    参数：
        api_key: FRED API Key

    返回 dict：
    {
        "signal": "BUY" | "SELL" | "HOLD",
        "vix_rsi": float,
        "vix": float,
        "vvix": float,
        "qqq_close": float,
        "date": "YYYY-MM-DD",
        "description": "信号说明"
    }
    """
    fred = Fred(api_key=api_key)

    end_date = datetime.datetime.now()
    start_date = end_date - datetime.timedelta(days=180)

    # 获取数据
    qqq = fred.get_series("NASDAQ100", observation_start=start_date, observation_end=end_date)
    qqq = pd.DataFrame(qqq, columns=["Close"])

    vix = fred.get_series("VIXCLS", observation_start=start_date, observation_end=end_date)
    vix = pd.DataFrame(vix, columns=["VIX"])

    vvix = fetch_vvix_data(start_date, end_date)

    if qqq.empty or vix.empty:
        raise RuntimeError("数据获取失败，请稍后重试")

    # 计算 VIX RSI
    vix_rsi = calculate_rsi(vix["VIX"], period=14)

    # 合并数据，取最新有效数据
    df = qqq.copy()
    df["VIX"] = vix["VIX"]
    if not vvix.empty:
        df["VVIX"] = vvix["VVIX"]

    df["VIX_RSI"] = vix_rsi

    # 去掉 NaN 行，取最后一行
    df = df.dropna(subset=["VIX_RSI"])
    if df.empty:
        raise RuntimeError("计算 VIX RSI 失败，数据不足")

    latest = df.iloc[-1]
    latest_date = df.index[-1].strftime("%Y-%m-%d")
    vix_rsi_val = round(latest["VIX_RSI"], 2)
    vix_val = round(latest["VIX"], 2)
    qqq_val = round(latest["Close"], 2)
    vvix_val = round(latest.get("VVIX", 0), 2) if "VVIX" in latest else None

    # 判断信号
    if vix_rsi_val < 30:
        signal = "BUY"
        desc = f"VIX RSI 为 {vix_rsi_val}，低于 30 阈值，市场恐慌情绪过高，QQQ 处于超卖区域，建议买入。"
    elif vix_rsi_val > 70:
        signal = "SELL"
        desc = f"VIX RSI 为 {vix_rsi_val}，超过 70 阈值，市场恐慌情绪回落，建议卖出获利。"
    else:
        signal = "HOLD"
        desc = f"VIX RSI 为 {vix_rsi_val}，处于中性区间（30-70），建议继续持有，观望等待。"

    result = {
        "signal": signal,
        "vix_rsi": vix_rsi_val,
        "vix": vix_val,
        "qqq_close": qqq_val,
        "date": latest_date,
        "description": desc,
    }
    if vvix_val is not None:
        result["vvix"] = vvix_val

    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="QQQ 量化交易策略信号服务")
    parser.add_argument("--api-key", required=True, help="FRED API Key（在 https://fred.stlouisfed.org/docs/api/api_key/ 免费申请）")
    args = parser.parse_args()

    try:
        result = get_current_signal(args.api_key)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"执行失败: {e}", file=sys.stderr)
        sys.exit(1)
