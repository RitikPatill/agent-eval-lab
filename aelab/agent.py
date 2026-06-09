"""ReAct agent loop — implemented in M2."""


class Agent:
    def __init__(self, model: str):
        self.model = model

    def run(self, prompt: str) -> dict:
        raise NotImplementedError
