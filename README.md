# AST Tokenizer

## Why?

I like agentic workflows and wanted to write a toy library for tool-calling entire Python packages.

## How
### (at least, in theory)

```mermaid
graph TD
    A[Python Package (Black Box)] --> B{AST Tokenizer Library};
    B --> C[Parse AST];
    C --> D[Identify / Generate Tool Calls];
    D --> E[Agentic Workflow];
```