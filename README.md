# AIxTech Crypto Trading System v203-Enhanced

> Enhanced paper-only automated cryptocurrency trading information system with advanced multi-factor adaptive strategies per asset class, refined indicators (Keltner Channel proxy, Williams %R, CCI proxy, adaptive multi-horizon confluence with regime-based weighting), advanced anomaly detection, and strengthened zero-trust cyber/data security architecture. Research and educational purposes only. Builds on v202 and prior + modular patterns from zeekiankok92.

**Disclaimer:** No live order execution, no withdrawal permissions, no financial advice. Cryptocurrency trading involves substantial risk of loss. This is a paper-only information and signal system.

## Overview
Further enhancements over v202:

- Added Keltner Channel proxy for volatility-based channels and breakout signals
- Added Williams %R proxy for overbought/oversold momentum
- Added Commodity Channel Index (CCI) proxy for cyclical deviations
- Refined multi-horizon trend confluence with adaptive weighting based on regime and asset class
- Improved anomaly detection incorporating new indicators (Keltner extremes, Williams %R extremes, CCI spikes)
- Strengthened zero-trust security: expanded secret redaction (more AI agent keys, L2/L3, modular DA, hardware wallets), refined AuditLog key rotation (every event for higher sensitivity), enhanced chain integrity checks, better input validation
- Synthetic data mode by default for CI and safe development
- Modular structure for extensibility, inspired by zeekiankok92 AI harness patterns

## Quick Start
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src python -m crypto_trading demo
PYTHONPATH=src python -m crypto_trading demo --asset-class defi
PYTHONPATH=src python -m crypto_trading demo --asset-class perp
PYTHONPATH=src python -m crypto_trading demo --asset-class layer2
PYTHONPATH=src python -m crypto_trading demo --asset-class meme
PYTHONPATH=src python -m crypto_trading demo --asset-class high_vol
```

## Architecture
See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Strategies
See [docs/trading-strategies.md](docs/trading-strategies.md).

## Security
See [SECURITY.md](SECURITY.md).

## Licence
MIT
