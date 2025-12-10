import ast
import sys
from unittest.mock import MagicMock, patch

# Mock pydantic_ai before importing embed
sys.modules["pydantic_ai.models.ollama"] = MagicMock()
sys.modules["pydantic_ai"] = MagicMock()

import pytest

# We need to ensure we can import embed even if pydantic_ai is not actually installed in the environment for this test run context,
# but ideally we run this in an environment where it is installed.
# Since we mocked it above, the import should succeed even if missing.
import embed


def test_chunk_ast_simple_print():
    code = "print('Hello')"
    tree = ast.parse(code)
    chunks = list(embed.chunk_ast(tree))

    # Analyze chunks
    # Expect: Module, Expr, Call, Constant (string)
    # Note: ast.walk order is not strictly guaranteed depth-first in all python versions but usually it is.
    # We just check if we have the nodes.

    node_types = [c["node_type"] for c in chunks]
    assert "Expr" in node_types
    assert "Call" in node_types
    assert "Constant" in node_types  # Python 3.8+ uses Constant for strings

    # Check content of the print call
    call_chunk = next(c for c in chunks if c["node_type"] == "Call")
    assert "print('Hello')" in call_chunk["content"]
    assert call_chunk["lineno"] == 1


def test_chunk_ast_function_def():
    code = """
def my_func():
    pass
"""
    tree = ast.parse(code)
    chunks = list(embed.chunk_ast(tree))

    func_chunk = next(c for c in chunks if c["node_type"] == "FunctionDef")
    assert func_chunk["lineno"] == 2
    assert "def my_func():" in func_chunk["content"]


@patch("embed.OllamaModel")
def test_model_instantiated(mock_ollama):
    # This test verifies that the model variable in embed.py is what we expect
    # However, since we import embed at the top level, the code runs immediately.
    # We can check the mock if we patched it before import, but we patched sys.modules.

    # embed.model should be the mock instance returned by sys.modules mock
    assert embed.model is not None
