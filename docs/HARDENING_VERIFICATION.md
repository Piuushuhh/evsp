# Hardening verification

The USP is occupancy-aware energy intelligence and unusual-consumption analysis. No observed zero-occupancy hourly samples support zero-occupancy claims.

The paired calendar-block bootstrap resamples the same time blocks across both models and all buildings, preserving within-block temporal and cross-building dependence. With seed 42 and 2,000 replicates, the test MAE difference (occupancy minus consumption) was -0.008676 kWh. The 95% percentile intervals were [-0.020416, 0.002787] for daily blocks, [-0.021414, 0.004287] for seven-day blocks and [-0.022299, 0.003179] for fourteen-day blocks. All contain zero. These results do not establish statistical significance. Only 12 fourteen-day blocks are available. Models are held fixed; intervals exclude training uncertainty.

`research/results/hardening.json` contains chronological validation and test results, per-building MAE, block sensitivity, and training-only 5th/10th/20th percentile occupancy thresholds with test counts and denominators. Relative low occupancy is not absence. Recommendations remain disabled because there are no confirmed waste labels and occupancy semantics and seasonal stability require further validation.

Observed occupancy means a reported numeric count. Missing means no matching reported count; physical occupancy then remains UNKNOWN. No missing observation may imply zero. The current pipeline cannot distinguish sensor failure from a missing source row.

Synthetic injection results remain separate in `research/results/injection.json`: consumption-only FP 1320/22929; occupancy-aware FP 1254/22929. These are synthetic experiment negatives, not confirmed real-world non-waste periods. No observational false-positive rate is identifiable.

CEA remains v21.0 (November 2025), Appendix C Table B, FY 2023–24, 0.727 tCO2/MWh = 0.727 kgCO2/kWh, including RES and cross-border transfers. Source: https://cea.nic.in/api/cdm-report-version/view-pdf/hi/78#page=27. Calculated impacts remain estimates.

The engineering completion pass added CSV interaction tests, building and date filters, alert filtering, intervention submission and status changes, impact rendering, and explicit occupancy provenance. The original 674,750-byte eager JavaScript bundle became a 274,830-byte main chunk plus a 403,064-byte chart chunk loaded only when a chart page renders. The latter is the largest remaining chunk and contains Recharts. The original archives remained checksum matched.

`start-dev.cmd` was run from CMD and opened separate service processes. Both backend health and frontend returned HTTP 200. PowerShell execution policy was unchanged. The README now uses the CMD launcher for Windows demos. Seven backend tests and fifteen frontend tests passed; ESLint, TypeScript and the production build passed. The automated suite uses mocked frontend responses; a faculty demo can use the real I-BLEND data as described in `docs/DEMO_GUIDE.md`.
