# Run-gap research

Original interactive charts live in Team Research (offense/defense), eligible Player Research profiles (designed carries), and Matchup Lab (selected player's team versus opponent). They use free nflverse play-by-play, not Ray Carpenter's code, artwork or hosted datasets.

- Seven **recorded locations**: left end/tackle/guard, middle, right guard/tackle/end. These do not identify blocking schemes or measured paths.
- Completed schedule games only; scrambles, kneels, two-point attempts, nullified plays and all penalty plays are excluded (including declined penalties).
- Arrow width represents carries. Lane share divides by located carries; unknown locations are counted separately.
- EPA/carry and yards/carry use only known values. EPA success = EPA > 0; explosive = 10+ yards; stuffed = yards <= 0.
- Grey lanes have fewer than eight carries or valid metric observations. Team metric ranks require eight valid observations and use competition ranks; lower EPA/yards allowed is better on defense. Yards colors compare with the sample's league same-lane average.
- Season, last 3/6/9 games, red zone/inside 10/inside 5, week range, down, quarter and regular/postseason filters apply to the chart, comparison and ranks. Recent team samples count completed team games, even without a designed rush; player samples count games with a recorded designed carry.
- Matchup Lab excludes games at/after the selected kickoff. These are corrected public results, not a historically frozen pregame snapshot. No model multiplier or betting edge is inferred from this chart.

`python -m scripts.refresh_run_gaps` generates compact public JSON in `data/run-gaps`. The workflow refreshes every six hours, with extra 05:37 UTC Monday/Tuesday/Friday runs after typical night games. GitHub schedules are best-effort; publication depends on upstream availability. Current-season data refreshes each run; historical files are reused unless `--force` is passed. Unreleased future-season files (404) preserve prior published seasons. The browser rechecks the selected season roughly every six minutes while open.

No sportsbook, weather or other paid API is called. Optional local run: install pandas and pyarrow, run `python -m unittest scripts.test_run_gaps`, then `python -m scripts.refresh_run_gaps --seasons 2026`. Frontend math tests: `node --test web/run-gaps.test.mjs`.
