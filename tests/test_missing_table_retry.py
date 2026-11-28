import json
import pickle
import runpy
import sys
import time
from pathlib import Path
from types import ModuleType, SimpleNamespace


SCRIPT = Path(__file__).resolve().parents[1] / "code/retriever/my_query_rewrite_table.py"


def run_retriever(tmp_path, monkeypatch, responses):
    class ScriptedChain:
        def __init__(self):
            self.responses = {question: iter(values) for question, values in responses.items()}
            self.calls = []

        def __or__(self, other):
            return self

        def invoke(self, inputs):
            self.calls.append(inputs["question"])
            response = next(self.responses[inputs["question"]])
            if isinstance(response, Exception):
                raise response
            return SimpleNamespace(content=json.dumps({"Completing Tables": response}))

    langchain = ModuleType("langchain_core")
    langchain.__path__ = []
    prompts = ModuleType("langchain_core.prompts")
    prompts.PromptTemplate = object
    utils = ModuleType("utils")
    utils.__path__ = []
    prompt = ModuleType("utils.prompt")
    prompt.collect_missing_table_prompt = ScriptedChain()
    utils.prompt = prompt
    model_config = ModuleType("utils.model_config")
    model_config.llm = object()
    pandas = ModuleType("pandas")
    tqdm = ModuleType("tqdm")
    tqdm.tqdm = lambda iterable, total=None: iterable
    for name, module in {
        "langchain_core": langchain,
        "langchain_core.prompts": prompts,
        "utils": utils,
        "utils.prompt": prompt,
        "utils.model_config": model_config,
        "pandas": pandas,
        "tqdm": tqdm,
    }.items():
        monkeypatch.setitem(sys.modules, name, module)

    run_dir = tmp_path / "work" / "run"
    run_dir.mkdir(parents=True)
    dataset_dir = tmp_path / "dataset" / "data" / "fixture"
    dataset_dir.mkdir(parents=True)
    (dataset_dir / "dev_tables.json").write_text(json.dumps({
        "db#sep#retrieved": {
            "column_names_original": ["id"],
            "table_name_original": "retrieved",
        }
    }))
    qtab_path = tmp_path / "questions.pkl"
    qsubqs_path = tmp_path / "subquestions.pkl"
    output_path = tmp_path / "output.pkl"
    with qtab_path.open("wb") as f:
        pickle.dump({q: {"multi_hop": ["db#sep#retrieved"]} for q in responses}, f)
    with qsubqs_path.open("wb") as f:
        pickle.dump({}, f)

    monkeypatch.chdir(run_dir)
    monkeypatch.setattr(time, "sleep", lambda seconds: None)
    monkeypatch.setattr(sys, "argv", [
        str(SCRIPT),
        "--dataset_name", "fixture",
        "--save_fpath", str(output_path),
        "--qtab_fpath", str(qtab_path),
        "--qsubqs_fpath", str(qsubqs_path),
    ])
    runpy.run_path(str(SCRIPT), run_name="__main__")
    assert prompt.collect_missing_table_prompt.calls == [
        question for question, values in responses.items() for _ in values
    ]
    with output_path.open("rb") as f:
        missing_tables, _total_time = pickle.load(f)
    return missing_tables


def test_failed_question_does_not_inherit_previous_tables(tmp_path, monkeypatch):
    result = run_retriever(tmp_path, monkeypatch, {
        "Q1": [["db#sep#t1"]],
        "Q2": [RuntimeError("offline failure") for _ in range(3)],
    })

    assert result["Q1"] == ["db#sep#t1"]
    assert result["Q2"] == []
    assert result["Q2"] != result["Q1"]


def test_first_failed_question_is_recorded_empty(tmp_path, monkeypatch):
    result = run_retriever(tmp_path, monkeypatch, {
        "Q1": [RuntimeError("offline failure") for _ in range(3)],
    })

    assert result == {"Q1": []}


def test_success_after_failed_question_keeps_its_tables(tmp_path, monkeypatch):
    result = run_retriever(tmp_path, monkeypatch, {
        "Q1": [RuntimeError("offline failure") for _ in range(3)],
        "Q2": [["db#sep#t2", "db#sep#t3"]],
    })

    assert result["Q2"] == ["db#sep#t2", "db#sep#t3"]


def test_single_success_records_exact_tables(tmp_path, monkeypatch):
    result = run_retriever(tmp_path, monkeypatch, {
        "Q1": [["db#sep#t1", "db#sep#t2"]],
    })

    assert result == {"Q1": ["db#sep#t1", "db#sep#t2"]}
