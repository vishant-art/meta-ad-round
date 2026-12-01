# meta-ad-round

A daily optimisation round. Judges each ad set on store sales divided by Meta spend over 3 and 7 days, scores the last round's changes first, and raises or cuts budgets only under set rules. Includes a trend reader script.

A Claude Code skill. It is part of [cosmisk-skills](https://github.com/vishant-art/cosmisk-skills), a set of skills for running Meta ads for D2C brands. The lessons come from Smashed, our performance marketing agency. Published by [Cosmisk](https://cosmisk.com).

## Install

```bash
git clone https://github.com/vishant-art/meta-ad-round ~/.claude/skills/meta-ad-round
```

Start a new Claude Code session and the skill loads. To use it in one project only, clone it into that project's `.claude/skills/` folder.

## Inside

- `SKILL.md`: the method and the rules, with the reason for each.
- `scripts/`: helper scripts. Run any of them with `--help` first.
- `references/`: longer reference material the skill reads when needed.
- `examples/`: sample data to try the scripts on.

## Use with care

Read the rules in SKILL.md before letting Claude apply anything to a live account, start with dry runs, and check every change it reports. Example numbers are labelled as examples. Nothing here promises a result.

## Licence

MIT. See [LICENSE](LICENSE).
