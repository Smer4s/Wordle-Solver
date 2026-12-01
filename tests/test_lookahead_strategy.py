import pytest
from wordle_solver.strategies.lookahead import LookaheadStrategy
from wordle_solver.strategies.risk_aware import RiskAwareStrategy
import math


def test_single_candidate():
    candidates = {"crane"}
    allowed_guesses = candidates

    strategy = LookaheadStrategy(allowed_guesses)

    for i in range(3):
        assert strategy.calculate_win_probability(candidates, i + 1) == 1.0


def test_single_candidate_evaluate_guess():
    candidates = {"crane"}
    allowed_guesses = candidates

    strategy = LookaheadStrategy(allowed_guesses)

    for i in range(3):
        assert strategy.evaluate_guess('crane', candidates, i + 1) == 1.0


def test_two_candidates():
    candidates = {"bight", "fight"}
    allowed_guesses = candidates

    strategy = LookaheadStrategy(allowed_guesses)

    assert strategy.calculate_win_probability(candidates, 1) == 0.5
    assert strategy.calculate_win_probability(candidates, 2) == 1.0
    assert strategy.calculate_win_probability(candidates, 3) == 1.0


def test_compare_lookahead_and_risk_aware():
    candidates = {
        "bight", "fight", "light", "might",
        "night", "right", "sight", "tight",
    }

    allowed_guesses = candidates | {"turns"}

    risk_aware = RiskAwareStrategy(allowed_guesses)
    lookahead = LookaheadStrategy(allowed_guesses)

    for guess, prob in ({"bight": 0.25, "turns": 0.625}).items():
        assert risk_aware.calculate_win_probability(
            guess, candidates, 2
        ) == lookahead.evaluate_guess(guess, candidates, 2) == prob


def test_monotone():
    candidates = {
        "bight", "fight", "light", "might",
        "night", "right", "sight", "tight",
    }
    allowed_guesses = candidates

    strategy = LookaheadStrategy(allowed_guesses)

    assert strategy.calculate_win_probability(candidates, 1) <= strategy.calculate_win_probability(
        candidates, 2) <= strategy.calculate_win_probability(candidates, 3)


def test_select_best_guess():
    candidates = {
        "bight", "fight", "light", "might",
        "night", "right", "sight", "tight",
    }

    allowed_guesses = candidates | {"turns"}

    strategy = LookaheadStrategy(allowed_guesses)

    assert strategy.select_guess(candidates, 2) == "turns"


def test_calculate_probs():
    candidates = {
        "bight", "fight",
        "brown", "crown"
    }

    allowed_guesses = candidates | {"tiger"}
    strategy = LookaheadStrategy(allowed_guesses)

    assert strategy.evaluate_guess(
        "tiger", candidates, 2
    ) == 0.5

    assert strategy.evaluate_guess(
        "tiger", candidates, 3
    ) == 1.0

    assert strategy.evaluate_guess(
        "bight", candidates, 2
    ) == 1.0

    assert strategy.calculate_win_probability(
        candidates, 2
    ) == 1.0

    assert strategy.calculate_win_probability(
        candidates, 3
    ) == 1.0

    assert strategy.evaluate_guess(
        "tiger", candidates, 1
    ) == 0.0


def test_validation():
    with pytest.raises(ValueError):
        LookaheadStrategy(set())
    with pytest.raises(ValueError):
        allowed_guesses = {"bight"}
        candidates = {"fight"}
        strategy = LookaheadStrategy(allowed_guesses)
        strategy.select_guess(candidates, 3)
    with pytest.raises(ValueError):
        allowed_guesses = {"bight"}
        candidates = {"bight"}
        strategy = LookaheadStrategy(allowed_guesses)
        strategy.select_guess(candidates, 7)

def test_regression():
    allowed_guesses = {"bight", "fight"}
    
    strategy = LookaheadStrategy(allowed_guesses)
    assert strategy.calculate_win_probability(
    allowed_guesses, 4) != 'bight'
    
def test_tie_breaking():
    candidates = {
    "atone", "cored", "cutup", "wides", "swish",
    "oakum", "bolts", "rited", "salve", "haded"
}   
    strategy = LookaheadStrategy(candidates)
    print([(guess, strategy.evaluate_guess(guess, candidates, 3)) for guess in candidates])
    assert strategy.select_guess(candidates, 3) == 'atone'
