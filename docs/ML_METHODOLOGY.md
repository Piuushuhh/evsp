# ML methodology

The consumption model is a scikit-learn HistGradientBoostingRegressor trained on hour, weekday, weekend, calendar working day and previous 1- and 24-hour kWh. The occupancy model adds reported count and a known flag, and trains only where occupancy is observed. Chronological 70/15/15 split; final 15% is test. Model metrics are written to `models/evaluation/metrics.json`. Alerts use positive consumption-only residuals above the 99th percentile. They are investigation leads; no confirmed waste labels exist. Precision, recall, F1 and false-positive rate therefore cannot be measured on raw I-BLEND data.

The model outputs are used to highlight unusual consumption for human review. Unknown occupancy cannot establish an unoccupied period. Low-occupancy recommendations remain disabled because no validated threshold has been established for this dataset.
