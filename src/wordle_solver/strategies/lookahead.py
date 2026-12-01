from .strategy import Strategy
from .risk_aware import RiskAwareStrategy
from .entropy import EntropyStrategy
from math import isclose


class LookaheadStrategy(Strategy):
    def __init__(
        self,
        allowed_guesses: set[str],
        max_exact_candidates: int = 10,
        memoization_enabled: bool = True
    ) -> None:
        if not allowed_guesses or (len(allowed_guesses) == 0):
            raise ValueError("Expected guesses to contain value")
        self._allowed_guesses = allowed_guesses.copy()
        self._max_exact_candidates = max_exact_candidates
        self._risk_strategy = RiskAwareStrategy(allowed_guesses)
        self._memoization_enabled = memoization_enabled
        self._cache_stat = (0, 0)
        self._states_evaluated = 0
        if memoization_enabled:
            self._cache_dict: dict[
                tuple[frozenset[str], int],
                float
            ] = {}

    def select_guess(
        self,
        candidates: set[str],
        attempts_left: int,
    ) -> str:
        if not candidates.issubset(self._allowed_guesses):
            raise ValueError("Expected candidates to be in allowed guesses")

        if len(candidates) > self._max_exact_candidates or attempts_left > 3:
            return self._risk_strategy.select_guess(candidates, attempts_left)

        (max_guess, max_prob) = (next(iter(sorted(candidates))), 0.0)

        for guess in self._allowed_guesses:
            prob = self.evaluate_guess(guess, candidates, attempts_left)

            equal_probability = isclose(
                prob,
                max_prob,
                rel_tol=0.0,
                abs_tol=1e-12,
            )

            if equal_probability:
                replace = (
                    (guess in candidates and max_guess not in candidates)
                    or (
                        (guess in candidates) == (max_guess in candidates)
                        and guess < max_guess
                    )
                )
            else:
                replace = prob > max_prob

            if replace:
                max_guess, max_prob = guess, prob
        
        return max_guess

    def _calculate_win_probability_no_cache(
        self,
        candidates: set[str],
        attempts_left: int,
    ) -> float:
        if not candidates:
            raise ValueError("Expected candidates to not be empty")

        self._states_evaluated += 1

        if attempts_left == 0:
            return 0

        if attempts_left == 1:
            return 1 / len(candidates)

        # implemented recursive by far

        win_probs = [self.evaluate_guess(
            guess, candidates, attempts_left) for guess in self._allowed_guesses]

        return max(win_probs)

    def calculate_win_probability(
        self,
        candidates: set[str],
        attempts_left: int,
    ) -> float:
        if self._memoization_enabled:
            key = (frozenset(candidates), attempts_left)
            value = self._cache_dict.get(key)
            if value is not None:
                (hits, miss) = self._cache_stat
                hits += 1
                self._cache_stat = (hits, miss)
                return value
            (hits, miss) = self._cache_stat
            miss += 1
            self._cache_stat = (hits, miss)

        prob = self._calculate_win_probability_no_cache(
            candidates, attempts_left)

        if self._memoization_enabled:
            key = (frozenset(candidates), attempts_left)
            self._cache_dict[key] = prob
            return prob

        return prob

    def evaluate_guess(
        self,
        guess: str,
        candidates: set[str],
        attempts_left: int,
    ) -> float:
        if attempts_left < 1 or attempts_left > 6:
            raise ValueError('Expected attempts_left to be in range [1,6]')

        if attempts_left == 1:
            if guess in candidates:
                prob = 1 / len(candidates)
            else:
                prob = 0.0

        elif attempts_left == 2:
            prob = self._risk_strategy.calculate_win_probability(
                guess, candidates, attempts_left)

        else:
            entropy = EntropyStrategy()

            feedbacks = entropy.get_candidate_feedbacks(candidates, guess)

            prob = 0.0
            if guess in candidates:
                prob += 1 / len(candidates)

            for feedback, group in feedbacks.items():
                if feedback == (2, 2, 2, 2, 2):
                    continue

                win_prob = len(group) / len(candidates) * \
                    self.calculate_win_probability(
                        set(group), attempts_left - 1)
                prob += win_prob

        return prob
