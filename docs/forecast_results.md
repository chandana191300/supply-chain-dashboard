# Forecast backtest
WAPE = total absolute error / total actual demand (lower is better). One month ahead, per product and warehouse.

| Method | Selection (Feb-Jul 2026) | Test (Aug-Oct 2026) |
|---|---|---|
| Naive | 23.3% | 20.1% |
| 3-month moving average | 25.5% | 23.2% |
| Seasonal naive with growth | 17.4% | 22.7% |
| Seasonal ridge regression | 14.4% | 17.0% |

Chosen on the selection window: **Seasonal ridge regression**. Its test WAPE is **17.0%**.

Caveat: only 22 months of synthetic data. The generator has built-in seasonality, so this says nothing about accuracy on real demand.
