import pytest
import functools
import inspect
import ast
import time
import sys
import os
from unittest.mock import MagicMock, patch

# Add parent dir to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import embed


def test_functools_scale_benchmark():
    """
    Benchmarks/Tests the AST chunking process on the standard library 'functools' module.
    Mocks the embedding API to measure AST traversal and chunking overhead.
    """
    # 1. Get source code of functools
    try:
        source_code = inspect.getsource(functools)
    except TypeError:
        pytest.skip(
            "Could not retrieve source code for functools (might be built-in/compiled)"
        )

    print(f"Functools source size: {len(source_code)} bytes")

    # 2. Parse into AST
    start_time = time.time()
    tree = ast.parse(source_code)
    parse_time = time.time() - start_time
    print(f"AST Parse time: {parse_time:.4f}s")

    # 3. iterate chunk_ast with mocked embedding
    # We mock the client at the module level or patch it
    with patch("embed.client") as mock_client:
        # constant embedding return
        mock_response = MagicMock()
        mock_response.data = [MagicMock(embedding=[0.0] * 768)]
        mock_client.embeddings.create.return_value = mock_response

        start_chunk_time = time.time()
        chunk_count = 0
        node_types = {}

        for chunk in embed.chunk_ast(tree):
            chunk_count += 1
            nt = chunk["node_type"]
            node_types[nt] = node_types.get(nt, 0) + 1

        total_time = time.time() - start_chunk_time

    print(f"\nProcessing Complete:")
    print(f"Total Chunks: {chunk_count}")
    print(f"Processing Time: {total_time:.4f}s")
    print(f"Chunks/sec: {chunk_count / total_time if total_time > 0 else 0:.2f}")

    print("\nNode Type Distribution:")
    for nt, count in sorted(node_types.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  {nt}: {count}")

    assert chunk_count > 100, "Functools should produce significant chunks"


if __name__ == "__main__":
    test_functools_scale_benchmark()
