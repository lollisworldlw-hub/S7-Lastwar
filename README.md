# S7-Lastwar

Season 7 Last War stats for servers 776, 759, 717, 683, 714, 755, 780 and 747.

- **Servers** – top ~200 players by THP with kills and power, alliance filter, search, sort.
- **Alliance vs Alliance** – any two top-10 alliances, players paired strongest to weakest with the difference on each line (THP / Kills / Power).
- **Server vs Server** – head-to-head totals, THP-by-rank chart, rank-by-rank diff, all-8 overview.

Static site: `index.html` loads `data.json`. Netlify publishes the repo root (see `netlify.toml`).

Data source: lastrank.fun server rankings. To refresh, update the files in `scripts/raw/` and run `python3 scripts/parse.py` from the repo root to rebuild `data.json`.
