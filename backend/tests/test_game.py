import os
import random
from collections import Counter
from pathlib import Path

import pytest

from app.game import MIX, PER_PLAYER, PLAYERS, deal, load_questions, winners

QUESTIONS_PATH = Path(os.environ.get("QUESTIONS_PATH", Path(__file__).parents[2] / "data" / "questions.json"))


@pytest.fixture(scope="module")
def questions():
    return load_questions(QUESTIONS_PATH)


@pytest.mark.parametrize("seed", range(25))
def test_each_player_gets_the_mix(questions, seed):
    order = deal(questions, random.Random(seed))
    assert len(order) == PLAYERS * PER_PLAYER
    for seat in range(PLAYERS):
        levels = Counter(questions[qid]["difficulty"] for s, qid in order if s == seat)
        assert levels == Counter(MIX)


@pytest.mark.parametrize("seed", range(25))
def test_no_repeated_questions(questions, seed):
    ids = [qid for _, qid in deal(questions, random.Random(seed))]
    assert len(ids) == len(set(ids))


def test_seats_rotate(questions):
    seats = [s for s, _ in deal(questions, random.Random(1))]
    assert seats == [0, 1, 2] * PER_PLAYER


def test_every_player_can_reach_nine(questions):
    order = deal(questions, random.Random(3))
    for seat in range(PLAYERS):
        assert sum(questions[qid]["points"] for s, qid in order if s == seat) == 9


def test_single_winner():
    assert winners({"Ada": 5, "Bo": 3, "Cy": 4}) == ["Ada"]


def test_tie_gives_joint_winners():
    assert winners({"Ada": 5, "Bo": 5, "Cy": 0}) == ["Ada", "Bo"]
