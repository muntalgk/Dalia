"""Checks on the structure and content of torrents.db."""
import re
import sqlite3
import unittest
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "torrents.db"
COLUMNS = [("infohash", "TEXT"), ("imdb_id", "TEXT"), ("name", "TEXT"), ("size_bytes", "INTEGER")]
MIN_ROWS = 100_000
MAX_SIZE = 2 * 10**12

INFOHASH = re.compile(r"[0-9a-f]{40}")
IMDB_ID = re.compile(r"tt\d{7,}")
ITALIAN = re.compile(r"(?<![a-z])ita(?:lian[oa]?)?(?![a-z])", re.IGNORECASE)
CONTROL = re.compile(r"[\x00-\x1f\x7f]")


class DatabaseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.con = sqlite3.connect(f"{DB.as_uri()}?mode=ro", uri=True)
        cls.rows = cls.con.execute("SELECT infohash, imdb_id, name, size_bytes FROM torrents").fetchall()

    @classmethod
    def tearDownClass(cls):
        cls.con.close()

    def assertNone(self, bad):
        self.assertFalse(bad, f"{len(bad)} invalid rows, first: {bad[:5]}")

    def test_integrity(self):
        self.assertEqual(self.con.execute("PRAGMA integrity_check").fetchall(), [("ok",)])

    def test_schema(self):
        tables = self.con.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()
        columns = self.con.execute("PRAGMA table_info(torrents)").fetchall()
        self.assertEqual(tables, [("torrents",)])
        self.assertEqual([(c[1], c[2]) for c in columns], COLUMNS)

    def test_lookup_by_imdb_id_uses_the_index(self):
        plan = self.con.execute("EXPLAIN QUERY PLAN SELECT * FROM torrents WHERE imdb_id = 'tt0114709'").fetchall()
        self.assertIn("idx_torrents_imdb", plan[0][3])

    def test_row_count(self):
        self.assertGreaterEqual(len(self.rows), MIN_ROWS)

    def test_infohashes_are_unique(self):
        self.assertEqual(len({r[0] for r in self.rows}), len(self.rows))

    def test_infohash_format(self):
        self.assertNone([r for r in self.rows if not INFOHASH.fullmatch(r[0])])

    def test_imdb_id_format(self):
        self.assertNone([r for r in self.rows if not IMDB_ID.fullmatch(r[1])])

    def test_names_are_clean(self):
        self.assertNone([r for r in self.rows if not r[2] or r[2] != r[2].strip() or CONTROL.search(r[2])])

    def test_names_mention_italian(self):
        self.assertNone([r for r in self.rows if not ITALIAN.search(r[2])])

    def test_sizes_are_plausible(self):
        self.assertNone([r for r in self.rows if not isinstance(r[3], int) or not 0 < r[3] <= MAX_SIZE])


if __name__ == "__main__":
    unittest.main()
