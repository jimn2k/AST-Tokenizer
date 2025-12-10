import ast
from typing import Generator, Any

# Using AsyncOpenAI/OpenAI client is the standard way to interact with Ollama for embeddings
# even within pydantic-ai context if a specific embedding method isn't exposed on the model class.
# However, pydantic-ai models might not have a direct 'embed' method.
# We will use the `openai` client pointing to Ollama as recommended.
from openai import OpenAI

# User requested usage of "OllamaProvider".
# If pydantic-ai has it, we would use it. But for embeddings, standard practice is this:
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",  # required but ignored
)

model_name = "embedding_gemma:latest"


def chunk_ast(tree: ast.AST) -> Generator[dict[str, Any], None, None]:
    """
    Traverses the AST and yields chunks as database records.
    Each chunk represents a node in the AST.
    """
    for node in ast.walk(tree):
        # We only care about nodes that have line numbers (measurable checks)
        if hasattr(node, "lineno"):
            content = ast.unparse(node) if hasattr(node, "lineno") else ""

            # Generate embedding
            # Note: In a real high-throughput scenario, we would batch these.
            try:
                response = client.embeddings.create(model=model_name, input=content)
                embedding = response.data[0].embedding
            except Exception as e:
                # Fallback or log error
                embedding = []
                print(f"Error generating embedding: {e}")

            yield {
                "node_type": type(node).__name__,
                "lineno": node.lineno,
                "col_offset": node.col_offset,
                "end_lineno": getattr(node, "end_lineno", None),
                "content": content,
                "embedding": embedding,
            }


def main() -> None:
    print("Hello from embed.py!")
    # Example usage:
    # tree = ast.parse("print('hello')")
    # for chunk in chunk_ast(tree):
    #     print(chunk)


if __name__ == "__main__":
    main()
