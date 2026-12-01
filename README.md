# meta-ad-round

A daily optimisation round. Judges each ad set on store sales divided by Meta spend over 3 and 7 days, scores the last round's changes first, and raises or cuts budgets only under set rules. Includes a trend reader script.

A Claude Code skill. It is part of [cosmisk-skills](https://github.com/vishant-art/cosmisk-skills), a set of skills for running Meta ads for D2C brands. The lessons come from Smashed, our performance marketing agency. Published by [Cosmisk](https://cosmisk.com).

## Install

```bash
git clone https://github.com/vishant-art/meta-ad-round ~/.claude/skills/meta-ad-round
```

Start a new Claude Code session and the skill loads. To use it in one project only, clone it into that project's `.claude/skills/` folder.

## Needs

- Python 3 (standard library only) for the trend reader.
- Your ads data: either Meta Marketing API read access (token in an env var, never in a file) or a CSV exported from Ads Manager.
- Store sales by day (Shopify or similar), because the skill judges ads on store sales divided by Meta spend.

## First run

```bash
cd ~/.claude/skills/meta-ad-round
python3 scripts/trend_reader.py examples/sample_daily.csv
```

Then export your own ad sets from Ads Manager (ad set level, broken down by Day, as CSV) and run the same command on that file. In Claude Code, ask "run a meta ad round on my account".

## Inside

- `SKILL.md`: the method and the rules, with the reason for each.
- `scripts/`: helper scripts. Run any of them with `--help` first.
- `references/`: longer reference material the skill reads when needed.
- `examples/`: sample data to try the scripts on.

## Use with care

 echo "Read the rules in SKILL.md before letting Claude change a live ad account. Start with dry runs and check every change it reports.";; *) echo "Read the rules in SKILL.md and check what Claude produces before you use it.";; esac ) Example numbers are labelled as examples. Nothing here promises a result.

## Licence

MIT. See [LICENSE](LICENSE).
