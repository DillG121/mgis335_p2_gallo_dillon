Data note

Source: `pbp-2026.xlsb`, 2026 NFL regular season play-by-play, weeks 1–13 by NFLVerse.

License: nflverse data is published under CC-BY 4.0 (attribution required). https://nflverse.nflverse.com/LICENSE.html

How I got it: supplied as `pbp-2026.xlsb` (the repo copy) and as a CSV. The notebook reads `data/pbp-2026.csv` if present, otherwise the `.xlsb` through `pyxlsb`.

Size: 33,450 total rows, 346 total columns. Note the majority of this data was not of use to me as many of the plays were things such as kickoffs and punts and many of the columns were for tracking the stats of specific players, recording jersey numbers for players, specific team stats, and other information that I didn't need

Problems the file hid (and what I did)

1. Not every row is a play I can predict. Kickoffs, punts, field goals, penalty `no_play` rows, etc. made up a large chunk of the rows. I kept only `play_type` of pass or run to make cut out the excess.

2. The ready-made `pass` flag is wrong for this target. This includes pass plays that were nullified by penalties. I built the target from `qb_dropback` on the filtered plays instead.

3. Scrambles are labelled "run". Many plays are labeled as runs despite being counted qb_dropbacks (pass plays). Because qb scrambles are essentially pass plays that fall apart, these are counted as passes.


