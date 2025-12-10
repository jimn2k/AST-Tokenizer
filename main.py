import ast
import logging
from pathlib import Path
from exception import Exception

logs = logging.Logger(__name__)

class MissingSourceDirectoryException(Exception):
    logging.error('This package does not contain a source directory.')

def main(path: Path):
    """
    Help for ast-tokenizer

    path: the top-level directory of the package to be analyzed

    ast-tokenizer 
    """
    logs.info("Hello from ast-tokenizer!")
    if not path.exists:
        raise FileNotFoundError
    if Path('src/') not in path.iterdir().is_dir():
        raise MissingSourceDirectoryException("This package does not contain a source directory.")
    with open(Path('src/__init__.py')) as init:
        _entrypoint= ast.parse(init)
    



if __name__ == "__main__":
    main()
