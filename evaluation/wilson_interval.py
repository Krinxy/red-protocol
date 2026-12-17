# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-12-17
# ---
import math


class WilsonInterval:
    Z = 1.96

    def __init__(self, hits: int, trials: int):
        self.hits = hits
        self.trials = trials

    def _denominator(self) -> float:
        return 1 + self.Z ** 2 / self.trials

    def _centre(self) -> float:
        p = self.hits / self.trials
        return (p + self.Z ** 2 / (2 * self.trials)) / self._denominator()

    def _half_width(self) -> float:
        p = self.hits / self.trials
        spread = p * (1 - p) / self.trials + self.Z ** 2 / (4 * self.trials ** 2)
        return self.Z * math.sqrt(spread) / self._denominator()

    def bounds(self) -> tuple:
        return max(0.0, self._centre() - self._half_width()), min(1.0, self._centre() + self._half_width())
