# Faculty demonstration

1. In a fresh Command Prompt, change to `C:\Piuushuhh\Evs_Project` and run `start-dev.cmd`. Wait for the two service windows, then open http://127.0.0.1:5173.
2. On Overview, explain that totals come from the real I-BLEND dataset. Show the occupancy data-quality card: observed, missing within coverage, and unavailable hours. The dataset contains no observed zero-occupancy hourly rows.
3. In Energy Explorer, select a building and date range. Upload a small CSV with `timestamp,power` columns and W units. Read the import summary and warnings. A valid example is `1577836800,1000` followed by `1577836860,1000`.
4. In Alert Center, filter by building. Explain that each alert is unusual consumption for investigation, not proof of waste or an identified appliance.
5. In Recommendations, record a Proposed action and then show it in intervention history. A Completed intervention with an effective date can produce an Impact Report if comparable before and after hours exist.
6. In Impact Report, identify the baseline, actual consumption, estimated kWh difference, and CEA v21.0 FY 2023–24 factor. Explain that calculated impact is an estimate and does not establish causal savings.

Use the two service windows to inspect errors. Press Ctrl+C in each to stop.
