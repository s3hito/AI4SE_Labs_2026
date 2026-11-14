#!/usr/bin/env python
"""Week 06 RAG pipeline: chunk a repository, embed the chunks, retrieve, and fill in missing code.

Compiled from ``Task_2/task2.ipynb`` (chunking) and ``Task_3/task3.ipynb``
(embeddings, retrieval, prompt building, and AST-guided body replacement).

Stages
------
chunk   Task 2 -- split every ``*.py`` under ``--spec-root`` into AST chunks and
        pickle one file per chunk into ``--chunks-dir``.
embed   Task 3 -- embed every chunk and load the vectors into a Chroma collection.
run     Task 3-5 -- chunk (unless ``--skip-chunk``), embed, retrieve context for
        every entry in ``--tasks-file``, ask the LLM for the body, and patch that
        body into the matching function under ``--source-root``.

Examples
--------
    python pipeline.py chunk
    python pipeline.py embed --max-chunk-size 800
    python pipeline.py run --dry-run --limit 2

Requires ``OPENAI_API_KEY`` for the ``run`` stage (``OPENAI_BASE_URL`` optionally
overrides the endpoint, e.g. an OpenRouter-compatible URL).
"""

from __future__ import annotations

import argparse
import ast
import glob
import io
import json
import os
import pickle
import re
import textwrap
import tokenize
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple
from dotenv import load_dotenv
import numpy as np
load_dotenv()

ASSIGNMENTS_DIR = Path(__file__).resolve().parent

DEFAULT_SPEC_ROOT = ASSIGNMENTS_DIR / "Task_1" / "playground" / "playground"
DEFAULT_CHUNKS_DIR = ASSIGNMENTS_DIR / "Task_1" / "chunks"
DEFAULT_SOURCE_ROOT = ASSIGNMENTS_DIR / "Task_1"
DEFAULT_TASKS_FILE = ASSIGNMENTS_DIR / "Task_3" / "missing_code.json"


# --------------------------------------------------------------------------- #
# Task 2: chunking
# --------------------------------------------------------------------------- #


def make_chunk_builder(
    max_chunk_size: int = 800,
    chunk_overlap: int = 1,
    chunk_expansion: bool = True,
    language: str = "python",
    metadata_template: str = "default",
):
    """Build the ASTChunkBuilder used by every chunk_file call.

    ``max_chunk_size`` bounds the non-whitespace characters per chunk.
    ``chunk_overlap`` keeps one node of context shared between neighbouring
    chunks, and ``chunk_expansion`` prepends metadata headers to each chunk.
    """
    from astchunk import ASTChunkBuilder

    configs = {
        "max_chunk_size": max_chunk_size,
        "language": language,
        "metadata_template": metadata_template,
        "chunk_overlap": chunk_overlap,
        "chunk_expansion": chunk_expansion,
    }
    return ASTChunkBuilder(**configs)


def chunk_file(filepath: str | Path, chunk_builder) -> List[Dict[str, Any]]:
    """Chunk a single Python file, recording the filepath as metadata."""
    with open(filepath, "r", encoding="utf-8") as f:
        contents = f.read()
    repo_level_metadata = {"filepath": str(filepath)}
    chunks = chunk_builder.chunkify(contents, repo_level_metadata=repo_level_metadata)
    return chunks


def chunk_repository(
    spec_root: Path,
    chunks_dir: Path,
    chunk_builder=None,
    **builder_kwargs: Any,
) -> int:
    """Chunk every ``*.py`` file under ``spec_root`` into ``chunks_dir``.

    One pickle per chunk, named ``<source file name><index>.json`` (the suffix
    is a .json label on a pickle payload, kept as in the notebook). Returns the
    number of chunks written.
    """
    if chunk_builder is None:
        chunk_builder = make_chunk_builder(**builder_kwargs)

    chunks_dir.mkdir(parents=True, exist_ok=True)
    pyfiles = sorted(glob.glob(str(Path(spec_root) / "*.py")))
    if not pyfiles:
        raise SystemExit(f"no python files found under {spec_root}")

    written = 0
    for file in pyfiles:
        chunks = chunk_file(file, chunk_builder)
        for idx, chunk in enumerate(chunks):
            out_path = chunks_dir / f"{Path(file).name}{idx}.json"
            with open(out_path, "wb") as fp:
                pickle.dump(chunk, fp, protocol=pickle.HIGHEST_PROTOCOL)
            written += 1
    return written


def load_chunks(chunks_dir: Path) -> Tuple[List[str], List[Dict[str, Any]]]:
    """Load every pickled chunk from ``chunks_dir``, keeping the filenames as ids."""
    chunk_files = sorted(glob.glob(str(Path(chunks_dir) / "*")))
    chunks: List[Dict[str, Any]] = []
    for chunk_file in chunk_files:
        with open(chunk_file, "rb") as handle:
            chunks.append(pickle.load(handle))
    return chunk_files, chunks


# --------------------------------------------------------------------------- #
# Task 3: embeddings
# --------------------------------------------------------------------------- #

_MODEL_CACHE: Dict[str, Any] = {}


def _get_model(model_name: str):
    from sentence_transformers import SentenceTransformer

    if model_name not in _MODEL_CACHE:
        _MODEL_CACHE[model_name] = SentenceTransformer(model_name)
    return _MODEL_CACHE[model_name]


def _flatten(value: Any) -> str:
    """Turn nested values into a stable, readable string."""
    if isinstance(value, dict):
        return ", ".join(f"{k}: {_flatten(v)}" for k, v in value.items())
    if isinstance(value, (list, tuple, set)):
        return ", ".join(_flatten(v) for v in value)
    return str(value)


def _dict_to_text(data: Dict[str, Any]) -> str:
    """Serialize a dictionary into 'key: value' lines for the encoder."""
    return "\n".join(f"{key}: {_flatten(value)}" for key, value in data.items())


def embed_dict(
    data: Dict[str, Any],
    model_name: str = "all-MiniLM-L6-v2",
    normalize: bool = True,
) -> np.ndarray:
    """
    Embed a dictionary and return its embedding vector.

    Args:
        data: Dictionary to embed. Keys and values are flattened into text.
        model_name: Any sentence-transformers model name.
        normalize: If True, L2-normalize so cosine similarity == dot product.

    Returns:
        1-D numpy array of shape (embedding_dim,).
    """
    if not isinstance(data, dict):
        raise TypeError(f"Expected a dict, got {type(data).__name__}")

    text = _dict_to_text(data)
    model = _get_model(model_name)
    embedding = model.encode(
        text,
        normalize_embeddings=normalize,
        convert_to_numpy=True,
    )
    return embedding


def embed_chunks(
    chunks: Sequence[Dict[str, Any]],
    model_name: str = "all-MiniLM-L6-v2",
    normalize: bool = True,
) -> List[np.ndarray]:
    """Embed every chunk in order (metadata + content, as in the notebook)."""
    return [embed_dict(chunk, model_name=model_name, normalize=normalize) for chunk in chunks]


# --------------------------------------------------------------------------- #
# Task 3: storage and retrieval
# --------------------------------------------------------------------------- #


def build_collection(
    chunk_files: Sequence[str],
    chunks: Sequence[Dict[str, Any]],
    embeddings: Sequence[np.ndarray],
    name: str = "embeds",
    client=None,
):
    """Create an in-memory Chroma collection holding documents, metadata and vectors.

    A collection with the same name is dropped first, so the stage can be
    re-run inside one process (the notebook did this by hand).
    """
    if client is None:
        import chromadb

        client = chromadb.Client()

    try:
        client.delete_collection(name=name)
    except Exception:
        pass  # nothing to delete

    collection = client.create_collection(name=name)
    collection.add(
        ids=[chunk_name for chunk_name in chunk_files],
        documents=[chunk["content"] for chunk in chunks],
        metadatas=[chunk["metadata"] for chunk in chunks],
        embeddings=embeddings,
    )
    return collection


def task_query_text(task: Dict[str, Any]) -> str:
    """Build the retrieval query for one task entry."""
    return f"{task['file']} -> {task['class']}.{task['method']}. {task['docstring']} "


def query_collection(collection, task: Dict[str, Any], n_results: int = 3) -> Dict[str, Any]:
    """Retrieve the ``n_results`` chunks closest to the task description."""
    return collection.query(
        query_texts=[task_query_text(task)],
        n_results=n_results,
    )


# --------------------------------------------------------------------------- #
# Task 5: prompt building and generation
# --------------------------------------------------------------------------- #


def build_prompt(task: dict, query_restults: dict) -> str:
    """Assemble the generation prompt from the task and retrieved chunks."""
    lines = [
        "You are implementing one Python method or function.",
        f"Target: {task['class']} in {task['file']}",
        f"Signature to keep: {task['method']}",
    ]

    lines.append(f"Docstring: {task['docstring']}")
    lines.append("")
    lines.append("Relevant context chunks:")
    for metadata, content in zip(query_restults["metadatas"][0], query_restults["documents"][0]):
        lines.append("")
        lines.append(f"--- {metadata['filepath']} ---")
        lines.append(f"```python\n{content}\n```")
    lines.append("")
    lines.append(
        """IMPORTANT CODE FORMATTING REQUIREMENTS:

- Return only the replacement function body.
- The first-level statements must start at column 0.
- Use exactly 4 spaces for each nested indentation level.
- Do not include the indentation of the containing class or method.
- Do not use tabs.
- Do not include whitespace on otherwise empty lines.

For example, return:

if condition:
    raise ValueError("Invalid condition")

return result

"""
    )
    return "\n".join(lines)


def make_client(base_url: str | None = None):
    """Create an OpenAI-compatible client from the environment."""
    from openai import OpenAI

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise SystemExit("OPENAI_API_KEY is not set")
    base_url = base_url or os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
    return OpenAI(api_key=api_key, base_url=base_url)


def generate(client, prompt: str, model: str = "gpt-4o-mini") -> str:
    """Call the OpenAI-compatible LLM for a single prompt."""
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.0,
    )
    return response.choices[0].message.content


FENCE = re.compile(r"\A\s*```(?:python|py)?[ \t]*\r?\n(.*?)\r?\n```\s*\Z", re.S)


def strip_code_fence(text: str) -> str:
    """LLMs often wrap the body in ```python ... ``` despite instructions."""
    match = FENCE.match(text.strip())
    return (match.group(1) if match else text).strip()


def to_source_relative(root: Path, file: str) -> str:
    """Normalise a path from the task file to be relative to SOURCE_ROOT.

    Your JSON has 'playground/playground/enums.py' while SOURCE_ROOT is
    './playground', so Path(root) / file would double the prefix.
    """
    path = Path(file)
    if path.is_absolute():
        return path.resolve().relative_to(root.resolve()).as_posix()
    parts = path.parts
    if parts and parts[0] == root.name:
        return Path(*parts[1:]).as_posix()
    return path.as_posix()


# --------------------------------------------------------------------------- #
# astutils: shared AST helpers for locating functions and replacing bodies
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class HeaderLoc:
    """Position of the ``:`` that ends a ``def``/``class`` header."""

    line: int  # 0-based line index within the segment
    end_col: int  # column just past the colon


@dataclass(frozen=True)
class FunctionSpan:
    """Line span of a function/method within its file (1-based, inclusive)."""

    def_start: int  # first line, including decorators
    def_end: int  # last line of the function
    header_end: int  # line holding the header colon
    docstring_end: int | None  # last line of the docstring, if any
    body_start: int  # first replaceable body line (after docstring)
    body_end: int  # last replaceable body line
    indent: str  # indentation string of the body
    one_liner: bool  # body starts on the same line as the header colon


def find_header(segment: str) -> HeaderLoc:
    """Locate the header-colon of a ``def``/``class`` segment.

    Uses tokenize, so strings/comments/annotations never fool the depth scan.
    """
    depth = 0
    for tok in tokenize.generate_tokens(io.StringIO(segment).readline):
        if tok.type != tokenize.OP:
            continue
        if tok.string in {"(", "[", "{"}:
            depth += 1
        elif tok.string in {")", "]", "}"}:
            depth -= 1
        elif tok.string == ":" and depth == 0:
            return HeaderLoc(line=tok.end[0] - 1, end_col=tok.end[1])
    raise ValueError("no header colon found in segment")


def _is_docstring(node: ast.stmt) -> bool:
    return (
        isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Constant)
        and isinstance(node.value.value, str)
    )


def _find_function(tree: ast.AST, class_name: str | None, method: str) -> ast.FunctionDef | ast.AsyncFunctionDef | None:
    """Find a function by (class, name); class methods match direct children only."""
    fn_types = (ast.FunctionDef, ast.AsyncFunctionDef)
    if class_name is None:
        for node in ast.walk(tree):
            if isinstance(node, fn_types) and node.name == method:
                return node
        return None
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            for child in node.body:
                if isinstance(child, fn_types) and child.name == method:
                    return child
    return None


def locate(
    root: Path,
    file: str,
    class_name: str | None,
    method: str,
) -> FunctionSpan:
    """Locate a function/method by (file, class, name) and return its spans.

    Raises ``LookupError`` when the target cannot be found.
    """
    path = Path(root) / file
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)
    fn = _find_function(tree, class_name, method)
    if fn is None:
        raise LookupError(f"cannot locate {class_name or '<module>'}.{method} in {file}")

    lines = source.splitlines()
    dec_start = min([d.lineno for d in fn.decorator_list], default=fn.lineno)
    segment = "\n".join(lines[dec_start - 1 : fn.end_lineno])
    header = find_header(segment)
    header_end = dec_start + header.line

    docstring_end: int | None = None
    first = fn.body[0]
    if _is_docstring(first):
        docstring_end = first.end_lineno
        one_liner = first.lineno <= header_end
    else:
        one_liner = first.lineno <= header_end

    if one_liner:
        # body sits on the header line: use the def line's indent + one level
        def_indent = lines[fn.lineno - 1][: fn.col_offset]
        indent = def_indent + "    "
        body_start, body_end = first.lineno, fn.end_lineno or header_end
    else:
        body_start = header_end + 1
        if docstring_end is not None:
            body_start = max(body_start, docstring_end + 1)
        body_end = fn.end_lineno or header_end
        if body_start > body_end:  # docstring-only body: nothing to replace
            body_start = body_end + 1
        indent = lines[first.lineno - 1][: first.col_offset]
    return FunctionSpan(
        def_start=dec_start,
        def_end=fn.end_lineno or dec_start,
        header_end=header_end,
        docstring_end=docstring_end,
        body_start=body_start,
        body_end=body_end,
        indent=indent,
        one_liner=one_liner,
    )


def _prepare_body(new_body: str, indent: str) -> List[str]:
    """Normalize generated code: dedent, trim blanks, re-indent to ``indent``."""
    text = textwrap.dedent(new_body).strip("\n")
    lines = [line.rstrip() for line in text.splitlines()]
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    if not lines:
        raise ValueError("new_body is empty")
    return [f"{indent}{line}" if line.strip() else "" for line in lines]


def apply_body(
    root: Path,
    file: str,
    class_name: str | None,
    method: str,
    new_body: str,
) -> Path:
    """Replace only the body of a function/method, keeping signature+docstring.

    The result is validated with ``ast.parse`` before it is written to disk.
    Returns the path of the modified file.
    """
    path = Path(root) / file
    source = path.read_text(encoding="utf-8")
    span = locate(root, file, class_name, method)
    body_lines = _prepare_body(new_body, span.indent)
    lines = source.splitlines()

    if span.one_liner:
        if span.docstring_end == span.header_end:
            raise ValueError(f"unsupported one-liner with docstring in {file}:{span.header_end}")
        header_line = lines[span.header_end - 1]
        header_text = header_line[: find_header(header_line).end_col]
        updated = (
            lines[: span.header_end - 1]
            + [header_text]
            + body_lines
            + lines[span.body_end :]
        )
    else:
        start_idx = span.body_start - 1
        end_idx = span.body_end
        if start_idx > end_idx:  # empty body region: insert after the docstring
            start_idx = end_idx
        updated = lines[:start_idx] + body_lines + lines[end_idx:]

    had_newline = source.endswith("\n")
    new_source = "\n".join(updated) + ("\n" if had_newline else "")

    ast.parse(new_source)  # validate before writing
    tree = ast.parse(new_source)
    if _find_function(tree, class_name, method) is None:
        raise ValueError(f"target {class_name or '<module>'}.{method} lost after edit in {file}")
    path.write_text(new_source, encoding="utf-8")
    return path


# --------------------------------------------------------------------------- #
# Task 4/5: end-to-end generation loop
# --------------------------------------------------------------------------- #


def load_tasks(tasks_file: Path) -> List[Dict[str, Any]]:
    """Read the missing-code task list."""
    with Path(tasks_file).open(encoding="utf-8") as f:
        return json.load(f)  # a list of dicts


def solve_task(
    task: Dict[str, Any],
    collection,
    client,
    source_root: Path,
    n_results: int = 3,
    model: str = "gpt-4o-mini",
    dry_run: bool = False,
) -> str:
    """Retrieve context, ask the LLM for the body, and patch it into the source."""
    query_restults = query_collection(collection, task, n_results=n_results)
    prompt = build_prompt(task, query_restults)
    response = generate(client, prompt, model=model)
    body = strip_code_fence(response)

    print(f"--- {task['method']} ---")
    print(repr(body))

    if dry_run:
        print(f"[dry-run] skipped writing {task['file']}")
    else:
        apply_body(source_root, task["file"], task["class"], task["method"], body)
        print(
            f"Completed in {task['file']}.{task['class']}.{task['method']} functionality. "
        )
    return body


def prepare_collection(args):
    """Load chunks, embed them, and return an in-memory Chroma collection."""
    chunk_files, chunks = load_chunks(args.chunks_dir)
    if not chunk_files:
        raise SystemExit(f"no chunk files found in {args.chunks_dir}; run the chunk stage first")

    embeddings = embed_chunks(chunks, model_name=args.model)
    collection = build_collection(chunk_files, chunks, embeddings, name=args.collection)
    return collection


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #


def build_parser() -> argparse.ArgumentParser:
    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument(
        "--spec-root",
        type=Path,
        default=DEFAULT_SPEC_ROOT,
        help="directory holding the repository's *.py files to chunk",
    )
    shared.add_argument(
        "--chunks-dir",
        type=Path,
        default=DEFAULT_CHUNKS_DIR,
        help="where chunk pickles are written/read",
    )
    shared.add_argument(
        "--source-root",
        type=Path,
        default=DEFAULT_SOURCE_ROOT,
        help="root of the repository that --tasks-file paths are relative to",
    )
    shared.add_argument(
        "--tasks-file",
        type=Path,
        default=DEFAULT_TASKS_FILE,
        help="JSON list of missing-code tasks",
    )
    shared.add_argument("--max-chunk-size", type=int, default=800)
    shared.add_argument("--chunk-overlap", type=int, default=1)
    shared.add_argument(
        "--no-chunk-expansion",
        action="store_true",
        help="disable the metadata headers added to each chunk",
    )
    shared.add_argument(
        "--model",
        default="all-MiniLM-L6-v2",
        help="sentence-transformers model used for embeddings",
    )
    shared.add_argument("--collection", default="embeds", help="Chroma collection name")
    shared.add_argument("--n-results", type=int, default=5, help="chunks to retrieve per task")

    parser = argparse.ArgumentParser(
        description="Week 06 RAG pipeline (Task 2 chunking + Task 3 retrieval/generation).",
        parents=[shared],
    )
    subparsers = parser.add_subparsers(dest="stage")

    subparsers.add_parser("chunk", parents=[shared], help="Task 2: chunk the repository")
    subparsers.add_parser("embed", parents=[shared], help="Task 3: embed chunks into Chroma")

    run_parser = subparsers.add_parser(
        "run", parents=[shared], help="Tasks 3-5: chunk, embed, retrieve, generate, patch"
    )
    run_parser.add_argument(
        "--skip-chunk",
        action="store_true",
        help="reuse existing chunk files instead of re-chunking",
    )
    run_parser.add_argument("--llm-model", default="gpt-4o-mini")
    run_parser.add_argument(
        "--base-url",
        default=None,
        help="OpenAI-compatible endpoint (defaults to $OPENAI_BASE_URL)",
    )
    run_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="generate and print bodies without writing them",
    )
    run_parser.add_argument(
        "--limit", type=int, default=None, help="process only the first N tasks"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    stage = args.stage or "run"
    if args.stage is None:
        # No subcommand: behave like `run`, so defaults apply.
        args.skip_chunk = False
        args.llm_model = "gpt-6-luna"
        args.base_url = None
        args.dry_run = False
        args.limit = None

    builder_kwargs = {
        "max_chunk_size": args.max_chunk_size,
        "chunk_overlap": args.chunk_overlap,
        "chunk_expansion": not args.no_chunk_expansion,
    }

    if stage == "chunk":
        written = chunk_repository(args.spec_root, args.chunks_dir, **builder_kwargs)
        print(f"Wrote {written} chunks to {args.chunks_dir}")
        return 0

    if stage == "embed":
        collection = prepare_collection(args)
        print(f"Indexed {collection.count()} chunks into collection '{args.collection}'")
        return 0

    if not args.skip_chunk:
        written = chunk_repository(args.spec_root, args.chunks_dir, **builder_kwargs)
        print(f"Wrote {written} chunks to {args.chunks_dir}")

    collection = prepare_collection(args)
    tasks = load_tasks(args.tasks_file)
    if args.limit is not None:
        tasks = tasks[: args.limit]

    client = make_client(args.base_url)
    for task_entry in tasks:
        solve_task(
            task_entry,
            collection,
            client,
            source_root=args.source_root,
            n_results=args.n_results,
            model=args.llm_model,
            dry_run=args.dry_run,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
