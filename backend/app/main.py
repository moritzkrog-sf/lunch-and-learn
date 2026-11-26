import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from . import db
from .game import PLAYERS, PER_PLAYER, deal, load_questions, winners

QUESTIONS_PATH = Path(os.environ.get("QUESTIONS_PATH", "/data/questions.json"))
DB_PATH = os.environ.get("DB_PATH", "/db/trivia.sqlite")

QUESTIONS = load_questions(QUESTIONS_PATH)
db.init(DB_PATH)

app = FastAPI(title="Multiverse Trivia")


class NewGame(BaseModel):
    names: list[str] = Field(min_length=PLAYERS, max_length=PLAYERS)


class Answer(BaseModel):
    option: int = Field(ge=0, le=3)


def load(conn, game_id: int):
    game = db.get_game(conn, game_id)
    if game is None:
        raise HTTPException(404, "Game not found")
    return game, db.get_players(conn, game_id), db.get_turns(conn, game_id)


def state(game, players, turns) -> dict:
    progress = [
        {
            "name": p["name"],
            "answered": sum(1 for t in turns if t["player_id"] == p["id"] and t["chosen_option"] is not None),
            "total": PER_PLAYER,
        }
        for p in players
    ]
    out = {"game_id": game["id"], "status": game["status"], "progress": progress}
    current = next((t for t in turns if t["chosen_option"] is None), None)
    if current is not None:
        q = QUESTIONS[current["question_id"]]
        out["turn"] = {
            "number": current["position"] + 1,
            "of": len(turns),
            "player": current["name"],
            "question": q["question"],
            "options": q["options"],
        }
    return out


@app.post("/api/games")
def new_game(body: NewGame):
    names = [n.strip() for n in body.names]
    if any(not n for n in names):
        raise HTTPException(422, "Every player needs a name")
    if len({n.casefold() for n in names}) != len(names):
        raise HTTPException(422, "Player names must be different")
    with db.connect(DB_PATH) as conn:
        game_id = db.create_game(conn, names, deal(QUESTIONS))
    return {"game_id": game_id}


@app.get("/api/games/{game_id}")
def get_game(game_id: int):
    with db.connect(DB_PATH) as conn:
        return state(*load(conn, game_id))


@app.post("/api/games/{game_id}/answer")
def answer(game_id: int, body: Answer):
    with db.connect(DB_PATH) as conn:
        game, players, turns = load(conn, game_id)
        current = next((t for t in turns if t["chosen_option"] is None), None)
        if current is None:
            raise HTTPException(409, "Game is already finished")
        q = QUESTIONS[current["question_id"]]
        correct = body.option == q["answer"]
        db.record_answer(conn, current["id"], body.option, correct, q["points"] if correct else 0)
        if current["position"] == len(turns) - 1:
            db.finish_game(conn, game_id)
        return state(*load(conn, game_id))


@app.get("/api/games/{game_id}/result")
def result(game_id: int):
    with db.connect(DB_PATH) as conn:
        game, players, turns = load(conn, game_id)
    if game["status"] != "finished":
        raise HTTPException(409, "Game is not finished yet")
    board = []
    for p in players:
        mine = [t for t in turns if t["player_id"] == p["id"]]
        review = []
        for t in mine:
            q = QUESTIONS[t["question_id"]]
            review.append(
                {
                    "question": q["question"],
                    "chosen": q["options"][t["chosen_option"]],
                    "correct_answer": q["options"][q["answer"]],
                    "correct": bool(t["correct"]),
                    "points": t["points_awarded"],
                    "worth": q["points"],
                    "note": q.get("note", ""),
                }
            )
        board.append({"name": p["name"], "score": sum(t["points_awarded"] for t in mine), "review": review})
    board.sort(key=lambda b: b["score"], reverse=True)
    return {
        "game_id": game_id,
        "scores": board,
        "winners": winners({b["name"]: b["score"] for b in board}),
    }
