# File templates

Folder: `4_доки/research/analytics/` (create on the first run).

## Snapshot — `YYYY-MM-DD_<scope>.md`

```markdown
# <scope> — <channel> (<date>)

Source: YouTube Studio, data to <date>. Nothing changed on the channel.

## Raw tables
<per split: lifetime / 28 d / 7 d; source × metrics; country × hours × revenue; day table around the break>

## Deep dive
<break date; before/after per source; neighbours feeding suggested; revenue per 1,000 h>

## Conclusions
| # | Finding | Tag (факт / кореляція / гіпотеза) |

## Not established
- <what data is missing and how to get it>
```

## `TRACKER.md` (one per channel, living)

```markdown
# Analytics tracker — <channel>

How to use: one change at a time; record baseline; recheck after 7 and 14 days.

## Snapshots
| Date | What | File |

## Channel baseline
| Metric | Value | Period | Date |

## Findings (living — update, do not duplicate)
| ID | Finding | Area | Status / source |

## Hypotheses / action backlog
| ID | Change | Why (finding) | Metric | Baseline | Expected | Owner OK? |

## Change log (what was actually changed on the channel)
| Date | Video | What changed | Was | Metric | Baseline | Recheck | Result | Verdict |
```

On a re-run: add a snapshot row, update baseline values with the new date (keep the
old one in the row), fill Result/Verdict for every change whose recheck date passed.
