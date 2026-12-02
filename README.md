# Rail and Bus Reliability Monitor

Great Britain rail and England local-bus performance. Run `python run.py --test` with Python 3.10+ and open `index.html`. The HTML works offline. `observations.csv` provides the validated metrics and individual source links for Power BI or Tableau.

## Interpretation

Rail punctuality is the share of recorded stops arriving early or less than three minutes late. Rail cancellation weights are one for full and half for partial cancellations; some removals before the timetable cut-off are excluded. The bus values refer to non-frequent services and use a window from 1 minute early to 5 minutes 59 seconds late. Each series uses its own geography, period and denominator; do not rank modes against one another or interpret these rates as route-level performance.

- Rail March-quarter punctuality improved by 0.5 percentage points between 2025 and 2026, while weighted cancellations fell by 0.2 points. Do not read the following quarter as the seasonal comparison.
- 80% of non-frequent local bus services in England were reported on time for the year ending March 2026; the published regional range was 75% to 86%.

## Data and reproducibility

The included values are attributed, manually extracted official facts; no synthetic observations or raw individual records. This is a pinned release snapshot, not a live feed. Rebuilds ingest the snapshot reproducibly, validate uniqueness, units and expected coverage, and include an input SHA-256 identifier in the report. Review the source before changing the snapshot. Publisher material is not redistributed.

- [Official source 1](https://dataportal.orr.gov.uk/statistics/performance/passenger-rail-performance/)
- [Official source 2](https://www.gov.uk/government/collections/bus-statistics)

