import ast
import logging
import json
from pathlib import Path

# We assume 'embed' is in the same module or pythonpath
from embed import chunk_ast

# Placeholder import for psycopg, normally would use dependency injection framework or fastAPI
import psycopg

logs = logging.Logger(__name__)


class MissingSourceDirectoryException(Exception):
    pass


def main(path: Path, db_conn: psycopg.Connection):
    """
    Help for ast-tokenizer

    path: the top-level directory of the package to be analyzed
    db_conn: injected postgres connection
    """
    logs.info("Hello from ast-tokenizer!")
    if not path.exists():  # Fixed property usage
        raise FileNotFoundError

    # Simplified check for src directory for this example
    # In a real app we might walk all files.
    # For now, let's just look at src/__init__.py as the existing code did,
    # or maybe walk the whole src dir if present.

    src_path = path / "src"
    if not src_path.is_dir():
        # Fallback or error, keeping existing logicish
        # But let's fix the logic to be more robust if possible or just stick to what was there but fixed.
        # The previous code had: if Path('src/') not in path.iterdir().is_dir(): which is buggy.
        # Fixed logic:
        raise MissingSourceDirectoryException(
            "This package does not contain a source directory."
        )

    # Iterate over python files in src
    for file_path in src_path.rglob("*.py"):
        with open(file_path, "r") as f:
            try:
                tree = ast.parse(f.read(), filename=str(file_path))

                # Iterate chunks and save to DB
                for chunk in chunk_ast(tree):
                    # "Yield the JSON-formatted records ... to the postgres database"
                    # We will insert them.

                    # Add filename to chunk for context
                    chunk["filename"] = str(file_path)

                    with db_conn.cursor() as cur:
                        # Assuming a table 'embeddings' exists with a jsonb column 'data'
                        # or specific columns. We'll use a jsonb column 'data' for flexibility as requested "JSON-formatted records".
                        record_json = json.dumps(chunk)
                        cur.execute(
                            "INSERT INTO embeddings (data) VALUES (%s)", (record_json,)
                        )
                db_conn.commit()

            except SyntaxError:
                logs.warning(f"Could not parse {file_path}")


if __name__ == "__main__":
    # Example usage - normally this would be called by an orchestrator injecting the DB
    try:
        import os

        # Basic environment variable support for DB connection
        db_host = os.environ.get("POSTGRES_HOST", "localhost")
        db_user = os.environ.get("POSTGRES_USER", "postgres")
        db_password = os.environ.get("POSTGRES_PASSWORD", "postgres")
        db_name = os.environ.get("POSTGRES_DB", "ast_tokenizer")

        # Connect to DB
        dsn = f"host={db_host} user={db_user} password={db_password} dbname={db_name}"

        # Use a real connection if env vars suggest it, or if explicitly requested.
        # For now, we attempt connection if we are running as main.
        # Note: This might fail if DB is not up, which is expected.
        with psycopg.connect(dsn) as conn:
            main(Path("."), conn)

    except Exception as e:
        print(f"Error executing main: {e}")
