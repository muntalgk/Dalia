<div align="center">

<img src="assets/logo.svg" alt="Logo di Dalia" width="140">

# Dalia

Un indice di hash torrent italiani in un solo file SQLite.

[English](README.md) · **Italiano**

[![Validate](https://github.com/muntalgk/Dalia/actions/workflows/validate.yml/badge.svg)](https://github.com/muntalgk/Dalia/actions/workflows/validate.yml)
[![Ultimo aggiornamento](https://img.shields.io/github/last-commit/muntalgk/Dalia?label=ultimo%20aggiornamento&color=A32A4E)](https://github.com/muntalgk/Dalia/commits/main)

</div>

Dalia collega gli id IMDb alle release italiane di film e serie. Cerchi un titolo con il suo id e
ottieni hash, nome e dimensione di ogni release, con stagione ed episodio per le serie.

Al momento contiene più di 215.000 torrent per oltre 28.000 titoli, e si aggiorna ogni 6 ore quando
ci sono dati nuovi.

## Per iniziare

Scarica il database e interrogalo con qualsiasi client SQLite:

```sh
curl -LO https://raw.githubusercontent.com/muntalgk/Dalia/main/torrents.db
sqlite3 torrents.db "SELECT name, size_bytes FROM torrents WHERE imdb_id = 'tt0114709';"
```

Oppure da Python, senza installare nulla:

```python
import sqlite3

con = sqlite3.connect("torrents.db")
query = "SELECT infohash, name FROM torrents WHERE imdb_id = ? ORDER BY size_bytes DESC"
for infohash, name in con.execute(query, ("tt0114709",)):
    print(infohash, name)
```

L'id IMDb è la parte `tt…` dell'indirizzo di un titolo su imdb.com.

Per le serie, questa query trova tutte le release con la stagione 1, episodio 2, pack di stagione
compresi:

```sql
SELECT infohash, name FROM torrents
WHERE imdb_id = 'tt1475582' AND season = 1
  AND (episode IS NULL OR 2 BETWEEN episode AND coalesce(episode_end, episode));
```

## Dati

C'è una sola tabella, `torrents`. Solo le ultime tre colonne possono essere vuote.

| Colonna | Tipo | Descrizione |
|---|---|---|
| `infohash` | `TEXT` | Infohash del torrent, 40 caratteri esadecimali minuscoli, unico |
| `imdb_id` | `TEXT` | Id IMDb del film o della serie, indicizzato |
| `name` | `TEXT` | Nome della release |
| `size_bytes` | `INTEGER` | Dimensione totale in byte |
| `season` | `INTEGER` | Stagione |
| `episode` | `INTEGER` | Episodio, o il primo di un intervallo |
| `episode_end` | `INTEGER` | Ultimo episodio di un intervallo |

Alcune cose da sapere prima di usarlo:

- Le serie sono elencate sotto l'id della serie, non del singolo episodio.
- Gli speciali seguono IMDb: sotto la serie quando IMDb dà loro un numero, come *Sherlock* 4x00, e sotto
  il loro id quando non lo dà, come `tt2779318`.
- `season` è vuota per i film, per i pack di più stagioni e quando non è nota. Una stagione senza
  episodio è di solito una stagione intera, a volte una sua parte.
- "Italiano" si basa sul nome della release. Alcune potrebbero avere solo i sottotitoli in italiano.
- La presenza di un hash non dice nulla su seeder o disponibilità.
- Il repository contiene solo metadati: nessun contenuto multimediale e nessun file `.torrent`.

## Crediti

Dalia mette solo insieme ciò che altri hanno condiviso e catalogato. Grazie a chi sta dietro queste
fonti, e a chi ha fatto le release:

<!-- credits: written by the export -->
| Fonte | Release | Fonte | Release | Fonte | Release |
|---|---:|---|---:|---|---:|
| 1337x | 95.351 | [TNT Village](https://github.com/edoardopigaiani/tntvillage-release-dump) | 39.360 | StremThru | 14.728 |
| LimeTorrents | 12.365 | IlCorsaroNero | 11.076 | The Pirate Bay | 9.062 |
| [Debrid Media Manager](https://github.com/debridmediamanager/hashlists) | 5.277 | [Il Corsaro Viola](https://icvdb.stremio-italia.eu) | 4.904 | TorBox | 3.974 |
| RuTracker | 3.275 | RARBG | 3.209 | [Nyaa](https://nyaa.si) | 2.770 |
| TorrentGalaxy | 2.466 | [Torrents-CSV](https://codeberg.org/heretic/torrents-csv-data) | 2.069 | EXT | 1.491 |
| MagnetDL | 1.372 | SolidTorrents | 725 | TheRARBG | 465 |
| [Comet](https://github.com/g0ldyy/comet) | 277 | Knaben | 208 | TorrentDownload | 178 |
| SkyTorrents | 108 | Altre (12) | 313 | **Totale** | **215.023** |

Altre: Bitsearch, Torrentz2, BT4G, UIndex, GloTorrents, KickassTorrents, Bitmagnet, MediaFusion, Peerflix, TorrentProject, YTS, EZTV.
<!-- /credits -->

Ogni release è contata una volta sola, sotto la fonte da cui è stata presa, anche se può
essere in più di una. La tabella si aggiorna insieme al database.

## Test

Ogni modifica al repository, compresi gli aggiornamenti dei dati, viene testata su GitHub. Per
eseguire i test in locale basta Python 3:

```sh
python3 -m unittest discover -s tests -v
```

- `test_database.py` controlla il file: integrità, schema, indice e ogni riga.
- `test_imdb.py` confronta i dati con il [dataset di IMDb](https://datasets.imdbws.com/): gli id devono
  esistere e appartenere a un film, una serie o uno speciale, e l'anno nel nome di un film deve
  corrispondere.

## Segnalare un errore

Se una release è sotto il titolo sbagliato, [apri una issue](https://github.com/muntalgk/Dalia/issues)
con il suo infohash e l'id IMDb corretto.
