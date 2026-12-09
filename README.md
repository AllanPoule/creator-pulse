# creator-pulse

Turn a CSV export of your social video stats into a clean, one-page Markdown report — in one command, with **zero dependencies**.

Built for content creators and small influence-marketing teams who want quick answers without opening a dashboard:

- Which posts got the most **reach**?
- Which posts got the most **engagement** (likes + comments + shares / views)?
- Which posts are **hidden gems** — strong engagement but below-median reach, i.e. worth reposting or boosting?
- How does each **platform** compare?

## Quick start

Requires Python 3.9+. Nothing to install.

```bash
git clone https://github.com/AllanPoule/creator-pulse.git
cd creator-pulse
python creator_pulse.py examples/sample.csv --by platform
```

Write the report to a file:

```bash
python creator_pulse.py my-stats.csv -o report.md --top 5
```

## Input format

A CSV with a header row. Column names are case-insensitive.

| Column | Required | Example |
|---|---|---|
| `title` | yes | `Unboxing a reading app` |
| `views` | yes | `92000` (also accepts `92,000` or `92 000`) |
| `likes` | yes | `6100` |
| `comments` | yes | `380` |
| `shares` | yes | `2200` |
| `platform` | no | `tiktok` |
| `date` | no | `2026-11-05` |

See [`examples/sample.csv`](examples/sample.csv).

## Example output

```markdown
# Creator Pulse report

**8 posts** · **832.0K views** · **7.24% engagement**

## Hidden gems

Strong engagement but below-median reach — good candidates to repost or boost:

- **Why I stopped multitasking** — 17.47% engagement on 36.0K views
- **5 tips for a faster workflow** — 12.83% engagement on 41.0K views
```

## Options

| Option | Description |
|---|---|
| `-o, --output FILE` | Write the report to a file instead of stdout |
| `--top N` | Number of posts in each ranking (default 3) |
| `--by platform\|date` | Add a breakdown table by that column |
| `--version` | Print the version |

## Run the tests

```bash
python -m unittest discover -s tests -v
```

## Roadmap

- [ ] HTML output with a small bar chart
- [ ] Week-over-week comparison of two CSV exports
- [ ] Ready-made column mappings for TikTok, Instagram and YouTube Studio exports

Contributions welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)

---

Built during [MLH Global Hack Week: Open Source Week](https://ghw.mlh.io/).
