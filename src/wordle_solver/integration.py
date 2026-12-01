from .cli import WORDS_PATH, read_words
from .game import WordleGame, GameStatus, GuessResult
from .solver import WordleSolver
from .strategies.strategy import Strategy
from .strategies.risk_aware import RiskAwareStrategy
from .strategies.entropy import EntropyStrategy
from .strategies.probe_entropy import ProbeEntropyStrategy
from .strategies.lookahead import LookaheadStrategy
from time import perf_counter
from random import randint, seed, sample
from dataclasses import dataclass
from math import fsum
import math

MAX_ATTEMPTS = 3
TRIES_COUNT = 2


def pick_random_words(words: list[str], word_count: int) -> set[str]:
    return set(sample(words, word_count))


def game_test():
    words = list(sorted(read_words(WORDS_PATH)))
    word_counts = [3, 5, 8, 10]
    seed(-1)
    allowed_words = pick_random_words(words, 15)

    candidates_list: list[set[str]] = [
        pick_random_words(sorted(allowed_words), count) for count in word_counts]

    print(f'Allowed Words: {allowed_words}\n')

    for candidates in candidates_list:
        print(f'Candidates: {candidates}')
        risk = RiskAwareStrategy(allowed_words)
        lookahead = LookaheadStrategy(allowed_words, len(candidates))

        risk_guess = risk.select_guess(candidates, 3)
        lookahead_guess = lookahead.select_guess(candidates, 3)

        print("RiskAware:", risk_guess)
        print("Lookahead:", lookahead_guess)
        risk_probability = lookahead.evaluate_guess(
            risk_guess, candidates, 3
        )

        lookahead_probability = lookahead.evaluate_guess(
            lookahead_guess, candidates, 3
        )

        print("RiskAware probability:", risk_probability)
        print("Lookahead probability:", lookahead_probability)
        assert lookahead_probability >= risk_probability - 1e-12

def get_strategy(strategy_type: type, words: set[str]) -> Strategy:
    if strategy_type == EntropyStrategy:
        return EntropyStrategy()
    if strategy_type == ProbeEntropyStrategy:
        return ProbeEntropyStrategy(words)
    if strategy_type == RiskAwareStrategy:
        return RiskAwareStrategy(words)
    if strategy_type == LookaheadStrategy:
        return LookaheadStrategy(words)
    raise ValueError()


def init_game(words: set[str], candidates: set[str], attempts_count: int, answer: str) -> tuple[WordleGame, WordleSolver]:
    game = WordleGame(words, max_attempts=attempts_count, answer=answer)
    solver = WordleSolver(candidates)

    return (game, solver)


def performance_test():
    words_counts = [3, 5, 8, 10]
    words = list(sorted(read_words(WORDS_PATH)))
    seed(-1)

    for count in words_counts:
        allowed_guesses = pick_random_words(words, 30)
        candidates = pick_random_words(sorted(allowed_guesses), count)
        print('Word count:', count)
        print()
        recursive = LookaheadStrategy(
            allowed_guesses, memoization_enabled=False)
        optimized = LookaheadStrategy(
            allowed_guesses, memoization_enabled=True)

        (recursive_guess, optimized_guess) = ('', '')
        for strategy in [recursive, optimized]:
            start = perf_counter()
            guess = strategy.select_guess(candidates, 3)
            end = perf_counter()
            time = end - start
            if strategy._memoization_enabled:
                str_name = 'Memoization'
                optimized_guess = guess
            else:
                str_name = 'Recursive'
                recursive_guess = guess
            print(f'{str_name}:')
            print(f'{time:.6f}')
            (hits, miss) = strategy._cache_stat
            print(f'Hits: {hits}')
            print(f'Miss: {miss}')
            print(f'States evaluated: {strategy._states_evaluated}')
            print()

        assert recursive_guess == optimized_guess != ''


def main():
    game_test()
    #performance_test()


if __name__ == "__main__":
    main()
