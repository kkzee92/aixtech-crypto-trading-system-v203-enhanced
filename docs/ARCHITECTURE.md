# Architecture Overview - v203 Enhanced

## High-Level Design
Modular paper-only system with enhanced strategy (Keltner, Williams %R, CCI proxies) and security layers (per-event key rotation, expanded redaction, stronger integrity).

## Security Principles
Zero-trust: no hardcoded secrets, comprehensive redaction (exchanges, wallets, AI keys, L2/L3, modular DA, hardware), HMAC-Merkle audit logs with sequence integrity, rate limiting, circuit breakers, OHLC validation, input sanitization.

Synthetic data default. Educational/research only.
