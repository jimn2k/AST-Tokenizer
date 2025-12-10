import pytest
from unittest.mock import MagicMock, patch
import sys
from pathlib import Path

# Mock psycopg and openai before import main or embed
sys.modules["psycopg"] = MagicMock()
sys.modules["openai"] = MagicMock()

import main
import embed


@patch("embed.client")
def test_chunk_ast_with_embedding(mock_client):
    # Setup mock response for embeddings
    mock_response = MagicMock()
    mock_response.data = [MagicMock(embedding=[0.1, 0.2, 0.3])]
    mock_client.embeddings.create.return_value = mock_response

    chunk_gen = embed.chunk_ast(ast.parse("x = 1"))
    chunk = next(chunk_gen)

    # Verify embedding was called and returned
    assert "embedding" in chunk
    assert chunk["embedding"] == [0.1, 0.2, 0.3]
    mock_client.embeddings.create.assert_called_once()


@patch("main.chunk_ast")
def test_main_db_insertion(mock_chunk_ast):
    # Setup mock chunks
    mock_chunk_ast.return_value = [
        {"node_type": "Assign", "content": "x=1", "embedding": [0.1]}
    ]

    mock_db = MagicMock()
    mock_cursor = MagicMock()
    mock_db.cursor.return_value.__enter__.return_value = mock_cursor

    # Mock file operations to avoid real FS
    with patch("builtins.open", new_callable=MagicMock) as mock_open:
        mock_open.return_value.__enter__.return_value.read.return_value = "x = 1"

        # Create a dummy path structure
        path = MagicMock(spec=Path)
        path.exists.return_value = True
        src_path = MagicMock(spec=Path)
        path.__truediv__.return_value = src_path  # path / 'src'
        src_path.is_dir.return_value = True
        src_path.rglob.return_value = [Path("src/test.py")]

        main.main(path, mock_db)

        # Verify DB insert
        mock_cursor.execute.assert_called()
        call_args = mock_cursor.execute.call_args
        assert "INSERT INTO embeddings" in call_args[0][0]
        # Check that json dump contains our chunk data
        assert '"node_type": "Assign"' in call_args[0][1][0]


import ast
