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


import pathlib


def test_datasets_exist():
    assert pathlib.Path("datasets/research_qa.yaml").exists()
    assert pathlib.Path("datasets/tool_use.yaml").exists()


def test_docs_placeholders_exist():
    assert pathlib.Path("docs/screenshot.png").exists()
    assert pathlib.Path("docs/demo.gif").exists()
    assert pathlib.Path("docs/quickstart.md").exists()
