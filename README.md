# Dalia

[![Validate](https://github.com/muntalgk/Dalia/actions/workflows/validate.yml/badge.svg)](https://github.com/muntalgk/Dalia/actions/workflows/validate.yml)

An Italian torrent hash index in a single SQLite file.

## Data

`torrents.db` has one table, `torrents`:

| Column | Type | Description |
|---|---|---|
| `infohash` | text | Torrent infohash, 40 lowercase hex characters, unique |
| `imdb_id` | text | IMDb id of the title |
| `name` | text | Release name |
| `size_bytes` | integer | Total size in bytes |

## Usage

```sh
sqlite3 torrents.db "SELECT infohash, name, size_bytes FROM torrents WHERE imdb_id = 'tt0114709';"
```

## Tests

The tests need only Python 3:

```sh
python3 -m unittest discover -s tests -v
```

`test_imdb.py` looks up every id in the [IMDb dataset](https://datasets.imdbws.com/), which it downloads.
