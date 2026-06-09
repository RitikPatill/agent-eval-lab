"""LLM-as-judge — implemented in M4."""


class Judge:
    def score(self, task: dict, trace: list) -> dict:
        raise NotImplementedError
