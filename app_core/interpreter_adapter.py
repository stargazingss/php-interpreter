from __future__ import annotations
import contextlib
import importlib
import io
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = {
    "Simple Statement": ROOT / "simple_statement",
    "Simple Arithmetic Expression": ROOT / "src" / "arithmetic",
    "Simple Conditional IF with Block": ROOT / "Simple Conditional IF with Block",
    "Simple Looping": ROOT / "Simple Looping",
}

def _run_legacy(category: str, source: str) -> dict[str, Any]:
    folder = CATEGORIES[category]
    names = ("lexical_analyzer", "syntax_analyzer", "interpreter")
    old_path = list(sys.path)
    old_modules = {name: sys.modules.get(name) for name in names}
    try:
        for name in names:
            sys.modules.pop(name, None)
        sys.path.insert(0, str(folder))

        importlib.import_module("lexical_analyzer")
        importlib.import_module("syntax_analyzer")
        interpreter = importlib.import_module("interpreter")
        result = interpreter.run(source)
        return {
            "tokens": result.get("tokens", []),
            "ast": result.get("ast"),
            "output": result.get("output", ""),
            "errors": result.get("errors", []),
        }
    finally:
        sys.path[:] = old_path
        for name in names:
            sys.modules.pop(name, None)
            if old_modules[name] is not None:
                sys.modules[name] = old_modules[name]


def _run_arithmetic(source: str) -> dict[str, Any]:
    from src.arithmetic import arithmetic_lexer as lexer_module
    from src.arithmetic import arithmetic_parser as parser_module
    from src.arithmetic import arithmetic_interpreter as interpreter_module

    result: dict[str, Any] = {"tokens": [], "ast": None, "output": "", "errors": []}
    try:
        lexer_module.lexer.lineno = 1
        lexer_module.lexer.input(source)
        result["tokens"] = [
            {"line": token.lineno, "type": token.type, "value": token.value}
            for token in lexer_module.lexer
        ]

        lexer_module.lexer.lineno = 1
        result["ast"] = parser_module.parser.parse(source, lexer=lexer_module.lexer)
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured):
            interpreter_module.execute(result["ast"])
        result["output"] = captured.getvalue()
    except Exception as exc:
        result["errors"] = [f"{type(exc).__name__}: {exc}"]
    return result


def run_interpreter(category: str, source: str) -> dict[str, Any]:
    if category not in CATEGORIES:
        return {
            "tokens": [], "ast": None, "output": "",
            "errors": [f"Unknown program category: {category}"],
        }
    if category == "Simple Arithmetic Expression":
        return _run_arithmetic(source)
    try:
        return _run_legacy(category, source)
    except Exception as exc:
        return {
            "tokens": [], "ast": None, "output": "",
            "errors": [f"{type(exc).__name__}: {exc}"],
        }
