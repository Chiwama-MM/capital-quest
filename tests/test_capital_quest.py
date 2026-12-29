"""Tests for the core game logic: questions, scoring and the leaderboard."""

import os
import random

import pytest

import capital_quest as cq

CSV_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "countries.csv")


@pytest.fixture
def bank():
    return cq.QuestionBank(CSV_PATH)


def test_question_bank_loads_all_countries(bank):
    assert len(bank.countries) == 195
    assert len(bank.get_available_continents()) == 6


def test_check_answer_is_case_insensitive():
    q = cq.Question("1", "France", "Paris",
                    {"A": "Rome", "B": "Paris", "C": "Oslo", "D": "Lima"})
    assert q.check_answer("b")
    assert q.check_answer("B")
    assert not q.check_answer("A")


def test_generated_options_hold_one_correct_and_three_distinct_wrong(bank):
    random.seed(0)
    for _ in range(50):
        options = bank._generate_options("Paris")
        values = list(options.values())
        assert sorted(options) == ["A", "B", "C", "D"]
        assert values.count("Paris") == 1
        assert len(set(values)) == 4


def test_generate_questions_respects_continent_and_exclusions(bank):
    europe = bank.get_countries_by_continent("Europe")
    excluded = {c["country_id"] for c in europe[:5]}
    questions = bank.generate_questions(10, "Europe", excluded)
    europe_ids = {c["country_id"] for c in europe}
    assert len(questions) == 10
    assert len({q.country_id for q in questions}) == 10
    for q in questions:
        assert q.country_id in europe_ids
        assert q.country_id not in excluded


def test_generate_questions_rejects_request_larger_than_pool(bank):
    oceania = bank.get_countries_by_continent("Oceania")
    with pytest.raises(ValueError):
        bank.generate_questions(len(oceania) + 1, "Oceania")


def test_player_scoring_and_percentage():
    player = cq.Player("Ann", 3)
    player.record_answer(1, "France", "Paris", "Paris", True)
    player.record_answer(2, "Peru", "Quito", "Lima", False)
    player.record_answer(3, "Chad", "N'Djamena", "N'Djamena", True)
    assert player.score == 2
    assert player.get_percentage() == 66.7
    assert player.results[2]["correct_answer"] == "Lima"


def _engine_with(leaderboard):
    engine = cq.GameEngine()
    engine.leaderboard = leaderboard
    return engine


def test_leaderboard_declares_tie_for_identical_results(capsys):
    _engine_with({
        "Ann": {"score": 8, "total": 10, "percentage": 80.0},
        "Ben": {"score": 8, "total": 10, "percentage": 80.0},
        "Cat": {"score": 5, "total": 10, "percentage": 50.0},
    })._show_leaderboard()
    out = capsys.readouterr().out
    assert "It's a tie! Winners: Ann, Ben" in out
    assert "1. Ann" in out and "1. Ben" in out
    assert "3. Cat" in out  # rank skips after a shared position


def test_equal_percentage_breaks_tie_on_raw_score(capsys):
    _engine_with({
        "Ben": {"score": 10, "total": 10, "percentage": 100.0},
        "Ann": {"score": 15, "total": 15, "percentage": 100.0},
    })._show_leaderboard()
    out = capsys.readouterr().out
    assert "Winner: Ann with 15/15" in out
    assert "2. Ben" in out
    assert "tie" not in out


def test_leaderboard_average_score(capsys):
    _engine_with({
        "Ann": {"score": 9, "total": 10, "percentage": 90.0},
        "Ben": {"score": 6, "total": 10, "percentage": 60.0},
    })._show_leaderboard()
    assert "Average score across all players: 7.5" in capsys.readouterr().out
