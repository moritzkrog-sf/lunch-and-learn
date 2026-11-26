import sqlite3
from datetime import datetime, timezone

SCHEMA = """
CREATE TABLE IF NOT EXISTS games (
    id INTEGER PRIMARY KEY,
    created_at TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'in_progress'
);
CREATE TABLE IF NOT EXISTS players (
    id INTEGER PRIMARY KEY,
    game_id INTEGER NOT NULL REFERENCES games(id),
    seat INTEGER NOT NULL,
    name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS turns (
    id INTEGER PRIMARY KEY,
    game_id INTEGER NOT NULL REFERENCES games(id),
    player_id INTEGER NOT NULL REFERENCES players(id),
    position INTEGER NOT NULL,
    question_id TEXT NOT NULL,
    chosen_option INTEGER,
    correct INTEGER,
    points_awarded INTEGER
);
"""


def connect(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init(path: str) -> None:
    with connect(path) as conn:
        conn.executescript(SCHEMA)


def create_game(conn, names: list[str], order: list[tuple[int, str]]) -> int:
    now = datetime.now(timezone.utc).isoformat()
    game_id = conn.execute("INSERT INTO games (created_at) VALUES (?)", (now,)).lastrowid
    player_ids = [
        conn.execute(
            "INSERT INTO players (game_id, seat, name) VALUES (?, ?, ?)", (game_id, seat, name)
        ).lastrowid
        for seat, name in enumerate(names)
    ]
    conn.executemany(
        "INSERT INTO turns (game_id, player_id, position, question_id) VALUES (?, ?, ?, ?)",
        [(game_id, player_ids[seat], pos, qid) for pos, (seat, qid) in enumerate(order)],
    )
    return game_id


def get_game(conn, game_id: int):
    return conn.execute("SELECT * FROM games WHERE id = ?", (game_id,)).fetchone()


def get_players(conn, game_id: int):
    return conn.execute(
        "SELECT * FROM players WHERE game_id = ? ORDER BY seat", (game_id,)
    ).fetchall()


def get_turns(conn, game_id: int):
    return conn.execute(
        "SELECT t.*, p.name, p.seat FROM turns t JOIN players p ON p.id = t.player_id "
        "WHERE t.game_id = ? ORDER BY t.position",
        (game_id,),
    ).fetchall()


def record_answer(conn, turn_id: int, option: int, correct: bool, points: int) -> None:
    conn.execute(
        "UPDATE turns SET chosen_option = ?, correct = ?, points_awarded = ? WHERE id = ?",
        (option, int(correct), points, turn_id),
    )


def finish_game(conn, game_id: int) -> None:
    conn.execute("UPDATE games SET status = 'finished' WHERE id = ?", (game_id,))
