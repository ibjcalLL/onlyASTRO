import ast
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def test_spinner_constructors_do_not_pass_unsupported_dropdown_height():
    tree=ast.parse((ROOT/"main.py").read_text(encoding="utf-8"))
    calls=[node for node in ast.walk(tree) if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=="Spinner"]
    assert calls
    assert all("dropdown_height" not in {kw.arg for kw in call.keywords} for call in calls)
