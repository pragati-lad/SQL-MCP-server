"""
SpotifyQL — Database Setup
Reads dataset.csv and imports it into a SQLite database.
"""

import csv
import os
import sqlite3

from config import DB_PATH, CSV_PATH

CREATE_TABLE = """\
CREATE TABLE IF NOT EXISTS tracks (
    track_id        TEXT,
    artists         TEXT,
    album_name      TEXT,
    track_name      TEXT,
    popularity      INTEGER,
    duration_ms     INTEGER,
    explicit        INTEGER,
    danceability    REAL,
    energy          REAL,
    key             INTEGER,
    loudness        REAL,
    mode            INTEGER,
    speechiness     REAL,
    acousticness    REAL,
    instrumentalness REAL,
    liveness        REAL,
    valence         REAL,
    tempo           REAL,
    time_signature  INTEGER,
    track_genre     TEXT
);
"""

COLUMNS = [
    "track_id", "artists", "album_name", "track_name", "popularity",
    "duration_ms", "explicit", "danceability", "energy", "key",
    "loudness", "mode", "speechiness", "acousticness", "instrumentalness",
    "liveness", "valence", "tempo", "time_signature", "track_genre",
]

BATCH_SIZE = 5000


def _convert_row(row: dict) -> tuple:
    """Convert a CSV row dict to a tuple with proper types."""
    def _int(val):
        try:
            return int(val)
        except (ValueError, TypeError):
            return None

    def _float(val):
        try:
            return float(val)
        except (ValueError, TypeError):
            return None

    def _bool_int(val):
        if val in ("True", "true", "1"):
            return 1
        return 0

    return (
        row.get("track_id"),
        row.get("artists"),
        row.get("album_name"),
        row.get("track_name"),
        _int(row.get("popularity")),
        _int(row.get("duration_ms")),
        _bool_int(row.get("explicit")),
        _float(row.get("danceability")),
        _float(row.get("energy")),
        _int(row.get("key")),
        _float(row.get("loudness")),
        _int(row.get("mode")),
        _float(row.get("speechiness")),
        _float(row.get("acousticness")),
        _float(row.get("instrumentalness")),
        _float(row.get("liveness")),
        _float(row.get("valence")),
        _float(row.get("tempo")),
        _int(row.get("time_signature")),
        row.get("track_genre"),
    )


def ensure_db() -> None:
    """Create spotify.db from dataset.csv if it doesn't already exist."""
    if os.path.exists(DB_PATH):
        return

    if not os.path.exists(CSV_PATH):
        raise FileNotFoundError(
            f"Dataset not found at {CSV_PATH}\n"
            "Download it from: https://www.kaggle.com/datasets/maharshipandya/-spotify-tracks-dataset\n"
            "Place the CSV file as 'dataset.csv' in the project root."
        )

    print("Importing dataset into SQLite...")
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(CREATE_TABLE)

    placeholders = ", ".join(["?"] * len(COLUMNS))
    insert_sql = f"INSERT INTO tracks ({', '.join(COLUMNS)}) VALUES ({placeholders})"

    batch = []
    count = 0

    with open(CSV_PATH, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            batch.append(_convert_row(row))
            if len(batch) >= BATCH_SIZE:
                cur.executemany(insert_sql, batch)
                count += len(batch)
                batch.clear()

        if batch:
            cur.executemany(insert_sql, batch)
            count += len(batch)

    conn.commit()
    conn.close()
    print(f"Done! Imported {count:,} tracks into {DB_PATH}")


if __name__ == "__main__":
    ensure_db()
