import pytest


def test_version_string():
    import aelab

    assert aelab.__version__ == "0.1.0"


def test_agent_stub_raises():
    from aelab.agent import Agent

    a = Agent(model="claude-sonnet-4-6")
    with pytest.raises(NotImplementedError):
        a.run("hello")


def test_judge_stub_raises():
    from aelab.judge import Judge

    j = Judge()
    with pytest.raises(NotImplementedError):
        j.score({}, [])
