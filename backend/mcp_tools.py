"""
mcp_tools.py
============
MCP Tools — Agent ke HANDS

4 tools:
  get_stock_price()         → yfinance live price
  get_technical_analysis()  → RSI + Stage + MA
  get_stock_news()          → gnews real news
  screen_stocks()           → multiple stocks filter
"""

import sys
sys.stdout.reconfigure(encoding="utf-8")

import numpy as np
import pandas as pd
import yfinance as yf
from gnews import GNews
from langchain_core.tools import tool



@tool
def get_stock_price(symbol: str) -> str:
    """
    Get live stock price for NSE India stocks.
    Use when user asks current price of any stock.
    Input: stock symbol like RELIANCE, TCS, HDFCBANK
    """
    try:
        ticker = yf.Ticker(symbol.upper() + ".NS")
        data   = ticker.history(period="1d")

        if data.empty:
            return f"No data found for {symbol}"

        price  = round(float(data["Close"].iloc[-1]), 2)
        volume = int(data["Volume"].iloc[-1])
        open_  = round(float(data["Open"].iloc[-1]), 2)
        high   = round(float(data["High"].iloc[-1]), 2)
        low    = round(float(data["Low"].iloc[-1]), 2)

        return f"""
{symbol.upper()} Live Data:
  Price  : Rs.{price}
  Open   : Rs.{open_}
  High   : Rs.{high}
  Low    : Rs.{low}
  Volume : {volume:,}
"""
    except Exception as e:
        return f"Error fetching {symbol}: {e}"
    

@tool
def get_technical_analysis(symbol: str) -> str:
    """
    Get technical analysis for NSE stock.
    Use for stage analysis, RSI, moving averages, trend.
    Input: stock symbol like RELIANCE, TCS, INFY
    """
    try:
        ticker = yf.Ticker(symbol.upper() + ".NS")
        df     = ticker.history(period="1y")

        if df.empty or len(df) < 50:
            return f"Insufficient data for {symbol}"

        close = df["Close"]
        price = round(float(close.iloc[-1]), 2)

        # Moving Averages
        ma50  = round(float(close.rolling(50).mean().iloc[-1]), 2)
        ma150 = round(float(close.rolling(150).mean().iloc[-1]), 2)
        ma200 = round(float(close.rolling(200).mean().iloc[-1]), 2)

        # RSI
        delta    = close.diff()
        gain     = delta.where(delta > 0, 0)
        loss     = delta.where(delta < 0, 0).abs()
        avg_gain = gain.rolling(14).mean().iloc[-1]
        avg_loss = loss.rolling(14).mean().iloc[-1]
        rsi      = round(100 - (100 / (1 + avg_gain / avg_loss)), 2) \
                   if avg_loss != 0 else 100.0

        # Volume
        vol     = int(df["Volume"].iloc[-1])
        avg_vol = int(df["Volume"].rolling(20).mean().iloc[-1])
        vol_ratio = round(vol / avg_vol, 2) if avg_vol > 0 else 1.0

        # Stage Analysis
        ma200_slope = float(
            close.rolling(200).mean().iloc[-1] -
            close.rolling(200).mean().iloc[-20]
        )

        if price > ma50 > ma150 > ma200 and ma200_slope > 0:
            stage = "Stage 2 — Uptrend (BEST TO BUY)"
        elif price < ma50 < ma150 < ma200:
            stage = "Stage 4 — Downtrend (AVOID)"
        elif price > ma200 and ma200_slope > 0:
            stage = "Stage 1 — Basing (WATCH)"
        else:
            stage = "Stage 3 — Topping (EXIT)"

        # RSI interpretation
        if rsi >= 70:
            rsi_signal = "Overbought — caution"
        elif rsi >= 50:
            rsi_signal = "Bullish momentum"
        elif rsi >= 30:
            rsi_signal = "Weak — wait"
        else:
            rsi_signal = "Oversold"

        return f"""
{symbol.upper()} Technical Analysis:
  Price    : Rs.{price}
  Stage    : {stage}
  RSI      : {rsi} ({rsi_signal})
  MA50     : Rs.{ma50}
  MA150    : Rs.{ma150}
  MA200    : Rs.{ma200}
  Volume   : {vol_ratio}x average
"""
    except Exception as e:
        return f"Error analyzing {symbol}: {e}"
    


@tool
def get_stock_news(symbol: str) -> str:
    """
    Get latest real news for NSE India stock.
    Use when user asks about news, sentiment, recent events.
    Input: stock symbol like RELIANCE, TCS, HDFCBANK
    """
    try:
        gnews = GNews(
            language   = "en",
            period     = "7d",
            max_results= 5
        )

        queries = [
            f"{symbol} NSE stock India",
            f"{symbol} company results earnings",
        ]

        articles  = []
        seen      = set()

        for query in queries:
            results = gnews.get_news(query)
            for r in results[:3]:
                title = r.get("title", "")
                if title and title not in seen:
                    seen.add(title)
                    articles.append({
                        "title"    : title,
                        "source"   : r.get("publisher", {}).get("title", ""),
                        "published": r.get("published date", "")
                    })

        if not articles:
            return f"No recent news found for {symbol}"

        news_text = f"\n{symbol.upper()} Latest News (Last 7 days):\n"
        for i, a in enumerate(articles[:5], 1):
            news_text += f"\n  [{i}] {a['title']}"
            news_text += f"\n      Source: {a['source']}"
            news_text += f"\n      Date  : {a['published']}\n"

        return news_text

    except Exception as e:
        return f"Error fetching news for {symbol}: {e}"    
    
    

@tool
def screen_stocks(symbols: str) -> str:
    """
    Screen multiple NSE stocks for Stage 2 setups.
    Use when user wants best stocks from a list.
    Input: comma separated symbols like RELIANCE,TCS,HDFCBANK,TITAN
    """
    try:
        symbol_list = [s.strip().upper() for s in symbols.split(",")]
        results     = []

        for symbol in symbol_list:
            try:
                ticker = yf.Ticker(symbol + ".NS")
                df     = ticker.history(period="1y")

                if df.empty or len(df) < 50:
                    continue

                close = df["Close"]
                price = round(float(close.iloc[-1]), 2)
                ma50  = float(close.rolling(50).mean().iloc[-1])
                ma200 = float(close.rolling(200).mean().iloc[-1])

                # RSI
                delta    = close.diff()
                gain     = delta.where(delta > 0, 0)
                loss     = delta.where(delta < 0, 0).abs()
                avg_gain = gain.rolling(14).mean().iloc[-1]
                avg_loss = loss.rolling(14).mean().iloc[-1]
                rsi      = round(
                    100 - (100 / (1 + avg_gain / avg_loss)), 1
                ) if avg_loss != 0 else 100.0

                # Stage 2 check
                is_stage2 = (price > ma50 > ma200)

                # Score
                score = 0
                if is_stage2        : score += 40
                if 50 <= rsi <= 70  : score += 30
                elif 40 <= rsi < 50 : score += 15
                if score > 0:
                    results.append({
                        "symbol"  : symbol,
                        "price"   : price,
                        "rsi"     : rsi,
                        "stage2"  : is_stage2,
                        "score"   : score
                    })

            except:
                continue

        if not results:
            return "No Stage 2 stocks found in given list"

        # Score se sort karo
        results.sort(key=lambda x: x["score"], reverse=True)

        output = f"\nScreener Results ({len(results)}/{len(symbol_list)} passed):\n"
        for i, r in enumerate(results, 1):
            stage = "Stage 2 ✅" if r["stage2"] else "Not Stage 2"
            output += f"\n  #{i} {r['symbol']}"
            output += f"\n     Price : Rs.{r['price']}"
            output += f"\n     RSI   : {r['rsi']}"
            output += f"\n     Stage : {stage}"
            output += f"\n     Score : {r['score']}/70\n"

        return output

    except Exception as e:
        return f"Screener error: {e}"
    



# Sab tools ek list mein
all_tools = [
    get_stock_price,
    get_technical_analysis,
    get_stock_news,
    screen_stocks,
]