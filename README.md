# Why "10-minute" delivery isn't 10 minutes
Quick-commerce delay analysis · Chandigarh tricity · Sep–Nov 2026

**Question:** What causes late deliveries, and how much do they hurt ratings?

## Data
No public dataset exists for this, so I simulated 12,690 orders (8 dark stores) with realistic mess:
duplicates, inconsistent store names, nulls, impossible values (999 min). Patterns are designed; cleaning is real.
Swap `data/raw_orders.csv` for a real export and the pipeline still works.

## Pipeline
1. `01_generate_raw_data.py` – builds the messy raw file
2. `02_clean_and_analyse.py` – cleans (see log below), analyses, writes `data/analysis_output.json`
3. `dashboard.html` – the final story

## Cleaning decisions
- Removed 190 duplicate order_ids
- Standardised store names (case/spaces) -> 8 stores
- Dropped 40 rows with actual_min = 999 (entry errors; kept nothing >120 min)
- Missing weather -> "Unknown" (373 rows, not dropped, 3% is too much to lose)
- Missing distance (123) -> store median
- Missing ratings left blank (customers who didn't rate)

## Key findings
- Late rate: 24.5% in clear weather vs 74% in rain, 68% in fog
- 7-10pm: ~52-62% late vs ~18% rest of day
- 3+ busy riders -> over 50% late
- Sector 17 after 9pm: 88% late (others 44-61%)
- Ratings stay flat until ~3 min late, then fall 0.3 -> 0.9 -> 1.7 points

## Recommendations
Weather-aware ETA, throttle at 3 busy riders, fix Sector 17 night roster, 3-min ETA buffer.

## Limitations
Simulated data; regression shows association not causation; no rider-level or traffic data.
