import json
import random
from pathlib import Path

PLAYERS = 3
MIX = {"easy": 2, "medium": 2, "hard": 1}
PER_PLAYER = sum(MIX.values())


def load_questions(path: Path) -> dict[str, dict]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    questions = {}
    for q in data:
        if len(q["options"]) != 4:
            raise ValueError(f"{q['id']}: needs exactly 4 options")
        if q["answer"] not in range(4):
            raise ValueError(f"{q['id']}: answer must be 0-3")
        if q["points"] not in (1, 2, 3):
            raise ValueError(f"{q['id']}: points must be 1-3")
        if q["difficulty"] not in MIX:
            raise ValueError(f"{q['id']}: unknown difficulty {q['difficulty']}")
        questions[q["id"]] = q
    for level, count in MIX.items():
        have = sum(1 for q in questions.values() if q["difficulty"] == level)
        if have < count * PLAYERS:
            raise ValueError(f"not enough {level} questions: {have}")
    return questions


def deal(questions: dict[str, dict], rng: random.Random | None = None) -> list[tuple[int, str]]:
    """Return the play order as (seat, question_id), rotating seats each round."""
    rng = rng or random.Random()
    pools = {}
    for level in MIX:
        ids = [qid for qid, q in questions.items() if q["difficulty"] == level]
        rng.shuffle(ids)
        pools[level] = ids
    hands = []
    for _ in range(PLAYERS):
        hand = []
        for level, count in MIX.items():
            hand += [pools[level].pop() for _ in range(count)]
        rng.shuffle(hand)
        hands.append(hand)
    return [(seat, hands[seat][rnd]) for rnd in range(PER_PLAYER) for seat in range(PLAYERS)]


def winners(scores: dict[str, int]) -> list[str]:
    top = max(scores.values())
    return [name for name, score in scores.items() if score == top]
