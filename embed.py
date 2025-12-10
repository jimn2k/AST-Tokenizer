import ast
from typing import Generator, Any
from pydantic_ai.models.ollama import OllamaModel

model = OllamaModel(model_name="embedding_gemma:latest")


def chunk_ast(tree: ast.AST) -> Generator[dict[str, Any], None, None]:
    """
    Traverses the AST and yields chunks as database records.
    Each chunk represents a node in the AST.
    """
    for node in ast.walk(tree):
        # We only care about nodes that have line numbers (measurable checks)
        if hasattr(node, "lineno"):
            yield {
                "node_type": type(node).__name__,
                "lineno": node.lineno,
                "col_offset": node.col_offset,
                "end_lineno": getattr(node, "end_lineno", None),
                "content": ast.unparse(node)
                if hasattr(node, "lineno")
                else "",  # Simple unparse for content
            }


def main() -> None:
    print("Hello from embed.py!")
    # Example usage:
    # tree = ast.parse("print('hello')")
    # for chunk in chunk_ast(tree):
    #     print(chunk)


if __name__ == "__main__":
    main()
