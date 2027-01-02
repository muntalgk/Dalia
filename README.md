<div align="center">

<img src="assets/logo.svg" alt="Dalia logo" width="140">

# Dalia

An Italian torrent hash index in a single SQLite file.

**English** · [Italiano](README.it.md)

[![Validate](https://github.com/muntalgk/Dalia/actions/workflows/validate.yml/badge.svg)](https://github.com/muntalgk/Dalia/actions/workflows/validate.yml)
[![Last update](https://img.shields.io/github/last-commit/muntalgk/Dalia?label=last%20update&color=A32A4E)](https://github.com/muntalgk/Dalia/commits/main)

</div>

Dalia links IMDb ids to the Italian releases of movies and series. Look up a title by its id and you
get the hash, name and size of each release, with season and episode for series.

It currently holds more than 215,000 torrents for over 28,000 titles, and is updated every 6 hours when there
is new data.

## Getting started

Download the database and query it with any SQLite client:

```sh
curl -LO https://raw.githubusercontent.com/muntalgk/Dalia/main/torrents.db
sqlite3 torrents.db "SELECT name, size_bytes FROM torrents WHERE imdb_id = 'tt0114709';"
```

Or from Python, with nothing to install:

```python
import sqlite3

con = sqlite3.connect("torrents.db")
query = "SELECT infohash, name FROM torrents WHERE imdb_id = ? ORDER BY size_bytes DESC"
for infohash, name in con.execute(query, ("tt0114709",)):
    print(infohash, name)
```

The IMDb id is the `tt…` part of a title's address on imdb.com.

For series, this finds every release with season 1, episode 2, season packs included:

```sql
SELECT infohash, name FROM torrents
WHERE imdb_id = 'tt1475582' AND season = 1
  AND (episode IS NULL OR 2 BETWEEN episode AND coalesce(episode_end, episode));
```

## Data

There is one table, `torrents`. Only the last three columns can be empty.

| Column | Type | Description |
|---|---|---|
| `infohash` | `TEXT` | Torrent infohash, 40 lowercase hex characters, unique |
| `imdb_id` | `TEXT` | IMDb id of the movie or series, indexed |
| `name` | `TEXT` | Release name |
| `size_bytes` | `INTEGER` | Total size in bytes |
| `season` | `INTEGER` | Season |
| `episode` | `INTEGER` | Episode, or the first one of a range |
| `episode_end` | `INTEGER` | Last episode of a range |

Some things to know before using it:

- Series are listed under the id of the show, not of the single episode.
- Specials follow IMDb: under the show when IMDb gives them a number, such as *Sherlock* 4x00, and under
  their own id when it does not, such as `tt2779318`.
- `season` is empty for movies, for packs of several seasons and when it is not known. A season without
  an episode is usually a whole season, sometimes a part of it.
- "Italian" is based on the release name. A few releases may only have Italian subtitles.
- A hash in the index says nothing about seeders or availability.
- The repository holds metadata only, no media and no `.torrent` files.

## Credits

Dalia only puts together what others have shared and catalogued. Thanks to the people behind these
sources, and to those who made the releases:

<!-- credits: written by the export -->
| Source | Releases | Source | Releases | Source | Releases |
|---|---:|---|---:|---|---:|
| 1337x | 95,351 | [TNT Village](https://github.com/edoardopigaiani/tntvillage-release-dump) | 39,360 | StremThru | 14,728 |
| LimeTorrents | 12,365 | IlCorsaroNero | 11,076 | The Pirate Bay | 9,062 |
| [Debrid Media Manager](https://github.com/debridmediamanager/hashlists) | 5,277 | [Il Corsaro Viola](https://icvdb.stremio-italia.eu) | 4,904 | TorBox | 3,974 |
| RuTracker | 3,275 | RARBG | 3,209 | [Nyaa](https://nyaa.si) | 2,770 |
| TorrentGalaxy | 2,466 | [Torrents-CSV](https://codeberg.org/heretic/torrents-csv-data) | 2,069 | EXT | 1,491 |
| MagnetDL | 1,372 | SolidTorrents | 725 | TheRARBG | 465 |
| [Comet](https://github.com/g0ldyy/comet) | 277 | Knaben | 208 | TorrentDownload | 178 |
| SkyTorrents | 108 | Others (12) | 313 | **Total** | **215,023** |

Others: Bitsearch, Torrentz2, BT4G, UIndex, GloTorrents, KickassTorrents, Bitmagnet, MediaFusion, Peerflix, TorrentProject, YTS, EZTV.
<!-- /credits -->

Each release is counted once, under the source it was taken from, although it may be on several.
The table is updated with the database.

## Tests

Every change to the repository, data updates included, is tested on GitHub. To run the tests locally
you only need Python 3:

```sh
python3 -m unittest discover -s tests -v
```

- `test_database.py` checks the file itself: integrity, schema, index, and every row.
- `test_imdb.py` compares the data with the [IMDb dataset](https://datasets.imdbws.com/): ids must
  exist and belong to a movie, a series or a special, and the year in a movie's release name must match.

## Reporting a mistake

If a release is under the wrong title, [open an issue](https://github.com/muntalgk/Dalia/issues) with
its infohash and the correct IMDb id.
