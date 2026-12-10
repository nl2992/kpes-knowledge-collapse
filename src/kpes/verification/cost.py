"""Cost accounting: forward passes and prompt tokens per method, relative to the ensemble's own passes."""
from dataclasses import dataclass, field


@dataclass
class Ledger:
    calls: int = 0
    prompt_tokens: int = 0
    by_method: dict = field(default_factory=dict)

    def add(self, method, tokens, n=1):
        self.calls += n; self.prompt_tokens += tokens
        c = self.by_method.setdefault(method, [0, 0]); c[0] += n; c[1] += tokens

    def relative(self, ensemble_calls):
        return self.calls / ensemble_calls
