<div align="center">

# Dalia

**An Italian torrent hash index in a single SQLite file.**

[![Validate](https://github.com/muntalgk/Dalia/actions/workflows/validate.yml/badge.svg)](https://github.com/muntalgk/Dalia/actions/workflows/validate.yml)
[![Last update](https://img.shields.io/github/last-commit/muntalgk/Dalia?label=last%20update)](https://github.com/muntalgk/Dalia/commits/main)
![SQLite](https://img.shields.io/badge/format-SQLite-003B57?logo=sqlite&logoColor=white)

[Quick start](#quick-start) · [Schema](#schema) · [Examples](#examples) · [Tests](#tests)

</div>

---

Dalia maps IMDb ids to releases with Italian in their name: more than **130,000 torrents** across
**23,000 movies and series**. It contains metadata only: no media, no `.torrent` files.

- **One file, one table.** No server and no setup: anything that reads SQLite can use it.
- **Indexed by IMDb id.** Finding every release of a title is immediate.
- **Updated daily** when there is new data, and tested on every change.

## Quick start

```sh
curl -LO https://raw.githubusercontent.com/muntalgk/Dalia/main/torrents.db
sqlite3 torrents.db "SELECT name, size_bytes FROM torrents WHERE imdb_id = 'tt0114709';"
```

## Schema

Table `torrents`. Every column is filled on every row.

| Column | Type | Description |
|---|---|---|
| `infohash` | `TEXT` | Torrent infohash: 40 lowercase hex characters, unique |
| `imdb_id` | `TEXT` | IMDb id of the movie or series, indexed |
| `name` | `TEXT` | Release name |
| `size_bytes` | `INTEGER` | Total size in bytes |

## Examples

<details open>
<summary><b>SQL</b>: 1080p releases of a title, largest first</summary>

```sql
SELECT infohash, name, round(size_bytes / 1e9, 1) AS gb
FROM torrents
WHERE imdb_id = 'tt0114709' AND name LIKE '%1080p%'
ORDER BY size_bytes DESC;
```

</details>

<details>
<summary><b>Python</b>: look up a title</summary>

```python
import sqlite3

con = sqlite3.connect("torrents.db")
query = "SELECT infohash, name FROM torrents WHERE imdb_id = ?"
for infohash, name in con.execute(query, ("tt0114709",)):
    print(infohash, name)
```

</details>

## Tests

The tests need only Python 3:

```sh
python3 -m unittest discover -s tests -v
```

| File | Checks |
|---|---|
| `test_database.py` | File integrity, schema, hashes, ids, names and sizes |
| `test_imdb.py` | Ids exist in the [IMDb dataset](https://datasets.imdbws.com/), which it downloads |
