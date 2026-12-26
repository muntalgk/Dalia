<div align="center">

<img src="assets/logo.svg" alt="Dalia logo" width="140">

# Dalia

An Italian torrent hash index in a single SQLite file.

[![Validate](https://github.com/muntalgk/Dalia/actions/workflows/validate.yml/badge.svg)](https://github.com/muntalgk/Dalia/actions/workflows/validate.yml)
[![Last update](https://img.shields.io/github/last-commit/muntalgk/Dalia?label=last%20update&color=A32A4E)](https://github.com/muntalgk/Dalia/commits/main)

</div>

Dalia links IMDb ids to the Italian releases of movies and series. Look up a title by its id and you
get the hash, name and size of each release.

It currently holds more than 130,000 torrents for over 23,000 titles, and is updated daily when there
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

## Data

There is one table, `torrents`, and every column is always filled in.

| Column | Type | Description |
|---|---|---|
| `infohash` | `TEXT` | Torrent infohash, 40 lowercase hex characters, unique |
| `imdb_id` | `TEXT` | IMDb id of the movie or series, indexed |
| `name` | `TEXT` | Release name |
| `size_bytes` | `INTEGER` | Total size in bytes |

Some things to know before using it:

- Series are listed under the id of the show, not of the single episode. Season and episode are in the
  release name.
- "Italian" is based on the release name. A few releases may only have Italian subtitles.
- A hash in the index says nothing about seeders or availability.
- The repository holds metadata only, no media and no `.torrent` files.

## Tests

Every change to the repository, data updates included, is tested on GitHub. To run the tests locally
you only need Python 3:

```sh
python3 -m unittest discover -s tests -v
```

- `test_database.py` checks the file itself: integrity, schema, index, and the format of every row.
- `test_imdb.py` compares the data with the [IMDb dataset](https://datasets.imdbws.com/): ids must
  exist and belong to a movie or a series, and the year in a movie's release name must match.

## Reporting a mistake

If a release is under the wrong title, [open an issue](https://github.com/muntalgk/Dalia/issues) with
its infohash and the correct IMDb id.
