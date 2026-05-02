# =============================================================================
# screener.py — Core Screening Engine & Scoring Logic
# =============================================================================
# This file contains:
#   - fetch_stock_data()   : Downloads OHLCV data via yfinance
#   - calculate_indicators(): Computes all technical indicators
#   - score_stock()        : Applies the 5-criteria scoring system
#   - calculate_rr()       : Risk-Reward calculator
#   - screen_all_stocks()  : Runs the full scan with parallel fetching
# =============================================================================

import yfinance as yf
import pandas as pd
import pandas_ta as ta
import numpy as np
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import warnings

warnings.filterwarnings("ignore")  # Suppress minor pandas/yfinance warnings


# =============================================================================
# STEP 1: FETCH STOCK DATA
# =============================================================================

def fetch_stock_data(symbol: str, period: str = "1y") -> pd.DataFrame | None:
    """
    Downloads 1 year of daily OHLCV data for a given NSE stock symbol.
    Returns a DataFrame or None if the download fails.
    """
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period, interval="1d", auto_adjust=True)

        # Drop timezone info from index (causes issues in some environments)
        if df.index.tz is not None:
            df.index = df.index.tz_localize(None)

        # Need at least 60 rows for meaningful indicators
        if df is None or len(df) < 60:
            return None

        # Rename columns to lowercase for consistency
        df.columns = [c.lower() for c in df.columns]
        df = df[["open", "high", "low", "close", "volume"]].copy()
        df.dropna(inplace=True)

        return df

    except Exception:
        # If anything goes wrong (network error, bad symbol, etc.), skip it
        return None


# =============================================================================
# STEP 2: CALCULATE TECHNICAL INDICATORS
# =============================================================================

def calculate_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Adds all required technical indicators to the DataFrame:
      - EMA 50 and EMA 200
      - RSI (14)
      - MACD (12, 26, 9)
      - ADX (14)
      - 20-day average volume
      - 52-week high/low
    Returns the updated DataFrame.
    """
    # --- EMAs (Exponential Moving Averages) ---
    df["ema_50"]  = ta.ema(df["close"], length=50)
    df["ema_200"] = ta.ema(df["close"], length=200)

    # --- RSI (Relative Strength Index) ---
    df["rsi"] = ta.rsi(df["close"], length=14)

    # --- MACD (Moving Average Convergence Divergence) ---
    macd_df = ta.macd(df["close"], fast=12, slow=26, signal=9)
    if macd_df is not None and not macd_df.empty:
        df["macd_line"]   = macd_df.iloc[:, 0]  # MACD line
        df["macd_signal"] = macd_df.iloc[:, 2]  # Signal line
        df["macd_hist"]   = macd_df.iloc[:, 1]  # Histogram
    else:
        df["macd_line"] = df["macd_signal"] = df["macd_hist"] = np.nan

    # --- ADX (Average Directional Index) ---
    adx_df = ta.adx(df["high"], df["low"], df["close"], length=14)
    if adx_df is not None and not adx_df.empty:
        df["adx"] = adx_df.iloc[:, 0]  # ADX value
    else:
        df["adx"] = np.nan

    # --- Volume: 20-day Rolling Average ---
    df["vol_avg_20"] = df["volume"].rolling(window=20).mean()

    # --- 52-Week High ---
    df["high_52w"] = df["high"].rolling(window=252).max()

    return df


# =============================================================================
# STEP 3: SCORING ENGINE (Max 16 points)
# =============================================================================

def score_stock(df: pd.DataFrame, params: dict) -> dict:
    """
    Applies the 5-criteria scoring system to the latest candle data.
    
    params: dict with user-selected filter values from sidebar
    
    Returns a dict with:
      - score (int): total score out of 16
      - breakdown (dict): individual criteria scores
      - latest (Series): the most recent row of data
      - reasons (list): human-readable explanations of each criteria met
    """
    # Get the latest candle data
    latest = df.iloc[-1]

    score = 0
    breakdown = {}
    reasons = []

    # -------------------------------------------------------------------------
    # CRITERIA 1: Trend Filter (+4 points)
    # -------------------------------------------------------------------------
    trend_score = 0

    # +2: Price above 200 EMA
    above_200 = (
        not pd.isna(latest["ema_200"]) and
        latest["close"] > latest["ema_200"]
    )
    if above_200:
        trend_score += 2
        reasons.append("✅ Price is above 200 EMA — long-term uptrend confirmed")

    # +2: Price above 50 EMA
    above_50 = (
        not pd.isna(latest["ema_50"]) and
        latest["close"] > latest["ema_50"]
    )
    if above_50:
        trend_score += 2
        reasons.append("✅ Price is above 50 EMA — medium-term uptrend intact")

    breakdown["trend"] = trend_score
    score += trend_score

    # -------------------------------------------------------------------------
    # CRITERIA 2: Momentum Filter (+4 points)
    # -------------------------------------------------------------------------
    momentum_score = 0
    rsi_min, rsi_max = params.get("rsi_range", (50, 70))

    # +2: RSI between user-defined range (default 50-70)
    rsi_ok = (
        not pd.isna(latest["rsi"]) and
        rsi_min <= latest["rsi"] <= rsi_max
    )
    if rsi_ok:
        momentum_score += 2
        reasons.append(f"✅ RSI is {latest['rsi']:.1f} — in the sweet spot ({rsi_min}-{rsi_max}), momentum building")

    # +2: MACD bullish crossover in last 3 candles
    macd_cross = False
    if len(df) >= 4 and not df["macd_line"].iloc[-4:].isna().any():
        # Check if MACD line crossed above signal line within last 3 candles
        for i in range(-3, 0):
            prev_macd = df["macd_line"].iloc[i - 1]
            curr_macd = df["macd_line"].iloc[i]
            prev_sig  = df["macd_signal"].iloc[i - 1]
            curr_sig  = df["macd_signal"].iloc[i]
            if prev_macd <= prev_sig and curr_macd > curr_sig:
                macd_cross = True
                break

    if macd_cross:
        momentum_score += 2
        reasons.append("✅ MACD bullish crossover in last 3 candles — fresh buy signal")

    breakdown["momentum"] = momentum_score
    score += momentum_score

    # -------------------------------------------------------------------------
    # CRITERIA 3: Volume Confirmation (+3 points)
    # -------------------------------------------------------------------------
    volume_score = 0
    vol_mult = params.get("min_vol_mult", 1.5)

    vol_ratio = (
        latest["volume"] / latest["vol_avg_20"]
        if latest["vol_avg_20"] > 0 else 0
    )
    vol_confirmed = (
        not pd.isna(latest["vol_avg_20"]) and
        vol_ratio >= vol_mult
    )
    if vol_confirmed:
        volume_score += 3
        reasons.append(f"✅ Volume is {vol_ratio:.1f}x the 20-day average — institutional activity detected")

    breakdown["volume"] = volume_score
    score += volume_score

    # -------------------------------------------------------------------------
    # CRITERIA 4: Price Structure (+3 points)
    # -------------------------------------------------------------------------
    structure_score = 0

    # +1: Within 15% of 52-week high
    near_high = (
        not pd.isna(latest["high_52w"]) and
        latest["high_52w"] > 0 and
        (latest["high_52w"] - latest["close"]) / latest["high_52w"] <= 0.15
    )
    if near_high:
        structure_score += 1
        pct_from_high = ((latest["high_52w"] - latest["close"]) / latest["high_52w"]) * 100
        reasons.append(f"✅ Price is {pct_from_high:.1f}% from 52-week high — near breakout zone")

    # +2: Higher High AND Higher Low vs 10 days ago
    if len(df) >= 11:
        curr_high = df["high"].iloc[-1]
        curr_low  = df["low"].iloc[-1]
        past_high = df["high"].iloc[-11]
        past_low  = df["low"].iloc[-11]

        hh_hl = curr_high > past_high and curr_low > past_low
        if hh_hl:
            structure_score += 2
            reasons.append("✅ Higher High and Higher Low vs 10 days ago — uptrend structure intact")

    breakdown["structure"] = structure_score
    score += structure_score

    # -------------------------------------------------------------------------
    # CRITERIA 5: ADX Trend Strength (+2 points)
    # -------------------------------------------------------------------------
    adx_score = 0

    adx_strong = (
        not pd.isna(latest["adx"]) and
        latest["adx"] > 20
    )
    if adx_strong:
        adx_score += 2
        reasons.append(f"✅ ADX is {latest['adx']:.1f} — strong trend, not sideways")

    breakdown["adx"] = adx_score
    score += adx_score

    # -------------------------------------------------------------------------
    # RETURN RESULT
    # -------------------------------------------------------------------------
    return {
        "score":     score,
        "breakdown": breakdown,
        "latest":    latest,
        "reasons":   reasons,
        "vol_ratio": vol_ratio,
    }


# =============================================================================
# STEP 4: RISK-REWARD CALCULATOR
# =============================================================================

def calculate_rr(df: pd.DataFrame) -> dict:
    """
    Calculates entry, stop loss, target, and risk-reward metrics.
    
    Entry     = Last closing price
    Stop Loss = Lowest low of last 5 candles (swing low)
    Target    = Entry + (2.5 × risk)  [minimum 1:2.5 RR]
    """
    entry = df["close"].iloc[-1]

    # Stop loss = swing low of last 5 candles
    stop_loss = df["low"].iloc[-5:].min()

    # Risk in points and percentage
    risk_points = entry - stop_loss
    risk_pct    = (risk_points / entry) * 100 if entry > 0 else 999

    # Target at 2.5x risk
    target      = entry + (2.5 * risk_points)
    reward_pct  = ((target - entry) / entry) * 100 if entry > 0 else 0

    # RR Ratio
    rr_ratio = reward_pct / risk_pct if risk_pct > 0 else 0

    return {
        "entry":      round(entry, 2),
        "stop_loss":  round(stop_loss, 2),
        "target":     round(target, 2),
        "risk_pct":   round(risk_pct, 2),
        "reward_pct": round(reward_pct, 2),
        "rr_ratio":   round(rr_ratio, 2),
    }


# =============================================================================
# STEP 5: PROCESS A SINGLE STOCK (used in parallel execution)
# =============================================================================

def process_single_stock(symbol: str, params: dict) -> dict | None:
    """
    Full pipeline for one stock:
    1. Fetch data
    2. Calculate indicators
    3. Score the stock
    4. Calculate R:R
    5. Apply filters (min score, max risk %)
    Returns a result dict or None if stock doesn't qualify.
    """
    try:
        # 1. Fetch data
        df = fetch_stock_data(symbol)
        if df is None or len(df) < 60:
            return None

        # 2. Calculate indicators
        df = calculate_indicators(df)

        # Drop rows with NaN in critical indicator columns
        df.dropna(subset=["ema_50", "ema_200", "rsi", "macd_line",
                           "macd_signal", "adx", "vol_avg_20"], inplace=True)

        if len(df) < 10:
            return None

        # 3. Score the stock
        result = score_stock(df, params)
        score  = result["score"]

        # Apply minimum score filter
        if score < params.get("min_score", 12):
            return None

        # 4. Calculate Risk-Reward
        rr = calculate_rr(df)

        # Apply max risk % filter
        if rr["risk_pct"] >= params.get("max_risk_pct", 5.0):
            return None

        # 5. Build final result row
        latest = result["latest"]

        return {
            "Symbol":      symbol.replace(".NS", ""),
            "Price":       round(latest["close"], 2),
            "Score":       score,
            "RSI":         round(latest["rsi"], 1) if not pd.isna(latest["rsi"]) else None,
            "Vol_Ratio":   round(result["vol_ratio"], 2),
            "ADX":         round(latest["adx"], 1) if not pd.isna(latest["adx"]) else None,
            "Entry":       rr["entry"],
            "Stop_Loss":   rr["stop_loss"],
            "Target":      rr["target"],
            "Risk_Pct":    rr["risk_pct"],
            "Reward_Pct":  rr["reward_pct"],
            "RR_Ratio":    rr["rr_ratio"],
            "Reasons":     result["reasons"],
            "Breakdown":   result["breakdown"],
        }

    except Exception:
        # Silently skip any stock that throws an unexpected error
        return None


# =============================================================================
# STEP 6: SCAN ALL STOCKS (Parallel Execution)
# =============================================================================

def screen_all_stocks(symbols: list, params: dict,
                      progress_callback=None) -> pd.DataFrame:
    """
    Runs the full screener on all symbols using parallel threads.
    
    - symbols          : list of NSE symbols (e.g., ["RELIANCE.NS", ...])
    - params           : dict of user-selected filter parameters
    - progress_callback: optional function(completed, total) for progress bar
    
    Returns a DataFrame of qualifying stocks sorted by Score descending.
    """
    results  = []
    total    = len(symbols)
    completed = 0

    # Use up to 10 threads for parallel downloading
    # (yfinance is network-bound, so threading helps a lot)
    with ThreadPoolExecutor(max_workers=10) as executor:
        # Submit all stock processing jobs
        future_to_symbol = {
            executor.submit(process_single_stock, sym, params): sym
            for sym in symbols
        }

        # Collect results as they complete
        for future in as_completed(future_to_symbol):
            completed += 1

            # Update progress bar if callback provided
            if progress_callback:
                progress_callback(completed, total)

            result = future.result()
            if result is not None:
                results.append(result)

    if not results:
        return pd.DataFrame()

    # Convert to DataFrame and sort by score descending
    df_results = pd.DataFrame(results)
    df_results.sort_values("Score", ascending=False, inplace=True)
    df_results.reset_index(drop=True, inplace=True)

    return df_results