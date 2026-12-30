# Santa Barbara County ballot correlations, 2024 and 2026

An interactive map of how votes on any two ballot items go together, by precinct, city and district, in the November 2024 and November 2026 general elections in Santa Barbara County, California.

**Map: https://nall-group.github.io/santa-barbara-ballot-map/**

> **2026 precinct shapes are provisional.** No official November 2026 boundaries were available on December 30, 2026. The 2026 precinct map reuses the closest earlier shape with the same precinct number, covering 110 of 223 precincts and 72% of ballots. Use the "Larger areas" view for complete 2026 coverage.

## Files

| Path | Contents |
| --- | --- |
| `index.html` | The map, with its data built in. It also works when opened from disk. |
| `data/party_ideology_correlations.csv` | Correlation of each ballot item with the Democratic vote and with an ideology score, by place |
| `data/all_pairs_2024.csv.gz`, `data/all_pairs_2026.csv.gz` | Correlation (`r`) and usable ballots (`n`) for pairs of ballot items in each place |
| `data/precincts_2024.geojson` | November 2024 precinct shapes |
| `data/precincts_2026_provisional.geojson` | Provisional 2026 shapes, with the source of each |
| `code/` | Python scripts used for the analysis |

The individual cast vote records are not included.

## Method

- Measures are yes against no. Races are the named candidate against everyone else who voted in the contest. Blank votes are left out.
- Democratic vote is Harris against Trump in 2024 and Becerra against Hilton in 2026.
- The ideology score is the first principal component of that year's state propositions; higher is closer to Democratic voters. A proposition is left out of the score it is compared with.
- In 2026, races and measures were on separate ballot cards. Comparisons between the two use only cards that could be cleanly paired by scan order: 93,935 pairs, or 58% of ballots (62% of mail ballots, 30% of poll ballots). The pairing is inferred.
- Correlations need at least 50 usable ballots and at least 5 on each side of both items.
- In lopsided precincts a small correlation can reflect near-agreement as well as a weak link.

To protect ballot secrecy, the published table leaves out places with fewer than 50 votes on an item, and blanks the Democratic-voter or Republican-voter share where that group was unanimous. Ballot counts under 50 are blank in the boundary files.

## Running the code

Order: `load.py`, `pairs.py`, `corr.py`, `out.py`, `match.py`, `geo.py`, `build.py` (`regs.py` is a helper). The scripts need the county's cast vote record exports and Statewide Database files for G24, S25 and P26, which are not included. File paths point to the original workspace and need changing. The scripts produce the tables before the small-group rows are removed.

## Sources

- Cast vote records: Santa Barbara County elections office
- Precinct boundaries and registration: [Statewide Database](https://statewidedatabase.org), UC Berkeley
