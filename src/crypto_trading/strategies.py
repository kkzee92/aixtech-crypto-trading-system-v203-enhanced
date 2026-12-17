"""Multi-factor adaptive trading strategies per asset class (v203-enhanced)."""
import numpy as np
import pandas as pd
from typing import Dict, List, Any

def _rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))

def _macd_hist(series: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.Series:
    ema_fast = series.ewm(span=fast, adjust=False).mean()
    ema_slow = series.ewm(span=slow, adjust=False).mean()
    macd = ema_fast - ema_slow
    return macd - macd.ewm(span=signal, adjust=False).mean()

def _bb_percent_b(series: pd.Series, period: int = 20, std: float = 2.0) -> pd.Series:
    sma = series.rolling(period).mean()
    std_dev = series.rolling(period).std()
    upper = sma + std * std_dev
    lower = sma - std * std_dev
    return (series - lower) / (upper - lower).replace(0, np.nan)

def _atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    tr = pd.concat([high - low, (high - close.shift()).abs(), (low - close.shift()).abs()], axis=1).max(axis=1)
    return tr.rolling(period).mean()

def _adx(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    up = high.diff()
    down = -low.diff()
    plus_dm = np.where((up > down) & (up > 0), up, 0.0)
    minus_dm = np.where((down > up) & (down > 0), down, 0.0)
    tr = pd.concat([high - low, (high - close.shift()).abs(), (low - close.shift()).abs()], axis=1).max(axis=1)
    atr = tr.rolling(period).mean()
    plus_di = 100 * pd.Series(plus_dm).rolling(period).mean() / atr
    minus_di = 100 * pd.Series(minus_dm).rolling(period).mean() / atr
    dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0, np.nan)
    return dx.rolling(period).mean()

def _keltner_proxy(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 20, mult: float = 2.0) -> Dict[str, float]:
    ema = close.ewm(span=period, adjust=False).mean()
    atr = _atr(high, low, close, period)
    upper = ema + mult * atr
    lower = ema - mult * atr
    pos = (close.iloc[-1] - lower.iloc[-1]) / (upper.iloc[-1] - lower.iloc[-1]) if (upper.iloc[-1] - lower.iloc[-1]) else 0.5
    return {"position": float(pos), "width": float((upper.iloc[-1] - lower.iloc[-1]) / close.iloc[-1]) if close.iloc[-1] else 0}

def _williams_r(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    hh = high.rolling(period).max()
    ll = low.rolling(period).min()
    return -100 * (hh - close) / (hh - ll).replace(0, np.nan)

def _cci(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 20) -> pd.Series:
    tp = (high + low + close) / 3
    sma = tp.rolling(period).mean()
    mad = tp.rolling(period).apply(lambda x: np.abs(x - x.mean()).mean(), raw=True)
    return (tp - sma) / (0.015 * mad.replace(0, np.nan))

def _ichimoku_proxy(high: pd.Series, low: pd.Series, close: pd.Series, tenkan: int = 9, kijun: int = 26) -> Dict[str, float]:
    tenkan_sen = (high.rolling(tenkan).max() + low.rolling(tenkan).min()) / 2
    kijun_sen = (high.rolling(kijun).max() + low.rolling(kijun).min()) / 2
    cloud_pos = (close.iloc[-1] - kijun_sen.iloc[-1]) / kijun_sen.iloc[-1] if kijun_sen.iloc[-1] else 0
    tenkan_kijun = (tenkan_sen.iloc[-1] - kijun_sen.iloc[-1]) / close.iloc[-1] if close.iloc[-1] else 0
    return {"cloud_pos": float(cloud_pos), "tenkan_kijun": float(tenkan_kijun)}

def _psar_proxy(high: pd.Series, low: pd.Series, close: pd.Series) -> float:
    if len(close) < 10:
        return 0.0
    direction = 1 if close.iloc[-1] > close.iloc[-10] else -1
    return float(direction * 0.5)

def _tsi(close: pd.Series, r: int = 25, s: int = 13) -> pd.Series:
    diff = close.diff()
    abs_diff = diff.abs()
    ema_diff = diff.ewm(span=r, adjust=False).mean().ewm(span=s, adjust=False).mean()
    ema_abs = abs_diff.ewm(span=r, adjust=False).mean().ewm(span=s, adjust=False).mean()
    return 100 * ema_diff / ema_abs.replace(0, np.nan)

def _multi_horizon_trend(close: pd.Series, regime: str, asset_class: str) -> Dict[str, float]:
    periods = [5, 10, 20, 50, 100, 200]
    trends = {}
    base_weight = 1.0
    if regime == "trending":
        base_weight = 1.2
    elif regime == "high_vol":
        base_weight = 0.8
    for p in periods:
        if len(close) > p:
            sma = close.rolling(p).mean().iloc[-1]
            ema = close.ewm(span=p).mean().iloc[-1]
            trends[f"sma_{p}"] = (close.iloc[-1] - sma) / sma * base_weight if sma != 0 else 0
            trends[f"ema_{p}"] = (close.iloc[-1] - ema) / ema * base_weight if ema != 0 else 0
        else:
            trends[f"sma_{p}"] = 0
            trends[f"ema_{p}"] = 0
    return trends

def _regime(df: pd.DataFrame) -> str:
    atr = _atr(df["high"], df["low"], df["close"]).iloc[-1]
    atr_pct = atr / df["close"].iloc[-1] if df["close"].iloc[-1] != 0 else 0
    ret_vol = df["close"].pct_change().std()
    adx_val = _adx(df["high"], df["low"], df["close"]).iloc[-1]
    if atr_pct > 0.04 or ret_vol > 0.03:
        return "high_vol"
    if adx_val > 25 and atr_pct > 0.015:
        return "volatile_trending"
    if adx_val > 20:
        return "trending"
    return "ranging"

def generate_signals(df: pd.DataFrame, asset_class: str = "major") -> List[Dict[str, Any]]:
    """Generate multi-factor adaptive signals for the given asset class."""
    if len(df) < 50:
        return []
    close = df["close"]
    high = df["high"]
    low = df["low"]
    volume = df["volume"]

    rsi = _rsi(close).iloc[-1]
    macd_h = _macd_hist(close).iloc[-1]
    bb_b = _bb_percent_b(close).iloc[-1]
    atr = _atr(high, low, close).iloc[-1]
    adx = _adx(high, low, close).iloc[-1]
    kelt = _keltner_proxy(high, low, close)
    will_r = _williams_r(high, low, close).iloc[-1]
    cci_val = _cci(high, low, close).iloc[-1]
    ichi = _ichimoku_proxy(high, low, close)
    psar = _psar_proxy(high, low, close)
    tsi_val = _tsi(close).iloc[-1]

    regime = _regime(df)
    mh = _multi_horizon_trend(close, regime, asset_class)

    weights = {
        "major": {"trend": 0.38, "mom": 0.22, "vol": 0.14, "mean": 0.16, "volume": 0.10},
        "high_vol": {"trend": 0.15, "mom": 0.45, "vol": 0.20, "mean": 0.10, "volume": 0.10},
        "meme": {"trend": 0.10, "mom": 0.50, "vol": 0.20, "mean": 0.10, "volume": 0.10},
        "stable": {"trend": 0.10, "mom": 0.10, "vol": 0.10, "mean": 0.50, "volume": 0.20},
        "perp": {"trend": 0.33, "mom": 0.22, "vol": 0.20, "mean": 0.15, "volume": 0.10},
        "defi": {"trend": 0.28, "mom": 0.28, "vol": 0.18, "mean": 0.16, "volume": 0.10},
        "layer2": {"trend": 0.30, "mom": 0.25, "vol": 0.18, "mean": 0.17, "volume": 0.10},
    }.get(asset_class, {"trend": 0.25, "mom": 0.25, "vol": 0.20, "mean": 0.20, "volume": 0.10})

    score = 0.0
    score += weights["trend"] * np.tanh(mh.get("sma_20", 0) * 10 + mh.get("ema_20", 0) * 8 + (adx - 25) / 20 + ichi["cloud_pos"] * 5 + psar * 0.3 + (kelt["position"] - 0.5) * 2)
    score += weights["mom"] * np.tanh((rsi - 50) / 20 + macd_h * 5 + (will_r + 50) / 50 + cci_val / 100 + tsi_val / 50)
    score += weights["vol"] * np.tanh((0.02 - atr / close.iloc[-1]) * 20 if close.iloc[-1] else 0 - kelt["width"] * 5)
    score += weights["mean"] * np.tanh((0.5 - bb_b) * 2 - (kelt["position"] - 0.5) * 1.5)
    score += weights["volume"] * np.tanh((volume.iloc[-1] - volume.mean()) / volume.std() if volume.std() else 0)

    z_ret = (close.pct_change().iloc[-1] - close.pct_change().mean()) / close.pct_change().std() if close.pct_change().std() else 0
    if abs(z_ret) > 2.5 or abs(kelt["position"] - 0.5) > 0.4 or abs(will_r) > 80 or abs(cci_val) > 150 or abs(ichi["cloud_pos"]) > 0.08 or abs(tsi_val) > 40:
        score *= 0.45

    thresh = 0.15
    if regime == "high_vol":
        thresh = 0.25
    elif regime == "trending":
        thresh = 0.10
    if asset_class in ("high_vol", "meme"):
        thresh += 0.05

    signal = "hold"
    if score > thresh:
        signal = "buy"
    elif score < -thresh:
        signal = "sell"

    reason = f"regime={regime}, score={score:.3f}, adx={adx:.1f}, kelt_pos={kelt['position']:.2f}, will_r={will_r:.1f}, cci={cci_val:.1f}, tsi={tsi_val:.1f}"

    return [{
        "timestamp": str(df["timestamp"].iloc[-1]),
        "asset_class": asset_class,
        "signal": signal,
        "score": float(score),
        "regime": regime,
        "indicators": {
            "rsi": float(rsi) if not np.isnan(rsi) else 0,
            "macd_hist": float(macd_h) if not np.isnan(macd_h) else 0,
            "bb_percent_b": float(bb_b) if not np.isnan(bb_b) else 0.5,
            "adx": float(adx) if not np.isnan(adx) else 0,
            "keltner_pos": float(kelt["position"]),
            "williams_r": float(will_r) if not np.isnan(will_r) else 0,
            "cci": float(cci_val) if not np.isnan(cci_val) else 0,
            "ichi_cloud": float(ichi["cloud_pos"]),
            "psar": float(psar),
            "tsi": float(tsi_val) if not np.isnan(tsi_val) else 0,
        },
        "reason": reason,
        "version": "203-enhanced"
    }]
