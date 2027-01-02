# YouTube Studio reference (Playwright MCP)

Verified 2026-12 on a Ukrainian-language Studio UI. `<CH>` = channel ID (`UC…`),
`<VID>` = video ID.

## Pages

| What | URL |
|---|---|
| Content list (dates, visibility, views) | `https://studio.youtube.com/channel/<CH>/videos/upload` (live streams: `/videos/live`) |
| Video overview | `https://studio.youtube.com/video/<VID>/analytics/tab-overview/period-default` |
| Audience tab | `https://studio.youtube.com/channel/<CH>/analytics/tab-build_audience/period-default` |
| Research («Дослідження») | `https://studio.youtube.com/channel/<CH>/analytics/tab-research/period-default` |

## Advanced mode (explore) — the main tool

Video level:

```
https://studio.youtube.com/video/<VID>/analytics/hub_reach/explore?entity_type=VIDEO&entity_id=<VID>
&time_period=lifetime&explore_type=TABLE_AND_CHART&metrics_computation_type=DELTA
&metric=EXTERNAL_VIEWS&granularity=DAY
&t_metrics=EXTERNAL_VIEWS&t_metrics=EXTERNAL_WATCH_TIME&t_metrics=AVERAGE_WATCH_TIME
&t_metrics=TOTAL_ESTIMATED_EARNINGS&t_metrics=VIDEO_THUMBNAIL_IMPRESSIONS
&t_metrics=VIDEO_THUMBNAIL_IMPRESSIONS_VTR&t_metrics=SUBSCRIBERS_NET_CHANGE
&dimension=TRAFFIC_SOURCE_TYPE&o_column=EXTERNAL_WATCH_TIME&o_direction=ANALYTICS_ORDER_DIRECTION_DESC
```

(one line, no breaks). Channel level: replace the prefix with
`https://studio.youtube.com/channel/<CH>/analytics/tab-overview/period-default/explore?entity_type=CHANNEL&entity_id=<CH>&…`.

- `dimension` = `DAY` | `TRAFFIC_SOURCE_TYPE` | `COUNTRY` | `VIDEO` | `TRAFFIC_SOURCE_DETAIL`.
- Drill-down into one source: add `&ddr_dimension=TRAFFIC_SOURCE_TYPE&ddr_value=YT_RELATED`
  (other values: `SUBSCRIBER`, `YT_SEARCH`, `PLAYLIST`, `NO_LINK_OTHER`, `EXT_URL`, `YT_CHANNEL`, `NOTIFICATION`).
- Daily table shows ~50 rows; sort `o_column=DAY` DESC for the recent days, ASC for the start.

### Scrape a table

```js
() => [...document.querySelectorAll('yta-explore-table-row, .row')]
  .map(r => r.innerText.replace(/\n+/g, ' | ')).filter(Boolean)
```

Content list rows: `ytcp-video-row` with `.tablecell-visibility`, `.tablecell-date`,
`.tablecell-views`; next page button `#navigate-after`.

## Traps

| Trap | Fix |
|---|---|
| `time_period` in URL ignored, old period sticks | click the period chip («28 днів», «7 днів», «За весь час») and re-scrape |
| `RPM` in `t_metrics` → empty table | leave it out; compute revenue / views yourself |
| `dimension=DEVICE_TYPE` → blank white page | use the Audience tab «Тип пристрою» instead; navigate back |
| Research tab: top search box is channel search, not topic search | topic search is the `textarea[placeholder="Пошук тем"]` |
| «Що шукають глядачі» block | gone in the 2026 UI; topic search returns videos, not volumes |
| Audience «Канали, які дивиться ваша аудиторія» = «Недостатньо даних» | record it — it is a finding (no core audience) |
| Video-level explore tables show only "—" | use the channel-level table with `dimension=VIDEO` + `ddr_dimension=TRAFFIC_SOURCE_TYPE` |
| 403 on a channel URL | channel IDs mix `l` and `I`: read the ID from the page, never retype it from a screenshot |
| Retention numbers | `/video/<id>/analytics/hub_engagement`: read the `path.line-series` points of the widest chart and scale by its % ticks |
| Data lag | Studio data ends ~2 days before today; say the end date |
| Owner manages several channels in one browser | before scraping, read the channel name in the left drawer; `studio.youtube.com/` opens the LAST used channel, not the one you want |
| Channel total ≫ sum of video rows | deleted videos keep their stats in the total; find the dates with `dimension=DAY` sorted by impressions |
| Country table shows 1–2 countries on a small channel | privacy threshold hides the rest; say so, do not compute revenue per country |
| Small channel: age/sex/audience channels = «Недостатньо даних» | use device split and traffic-source detail instead; note it as "not established" |
| Content list mixes scheduled rows | visibility cell «Заплановано» = scheduled; count and skip them |

## Derived numbers worth computing

- Revenue per 1,000 watch hours, per country and per video.
- Impressions/day per source before vs after the break date.
- Share of channel watch time: streams vs videos vs Shorts.
- Δ hours/month if a weak source's CTR or avg duration reached the channel's typical value.
