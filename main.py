"""Balanced-brackets checker.

Reads the sole ``/input/<id>.in`` file and writes ``/output/<id>.out``.
Each input line (LF-terminated, including empty lines) yields one output
line, ``true`` or ``false``, saying whether the bracket characters
``()[]{}`` on that line are correctly balanced.  All other characters
are ignored.

The implementation works on raw bytes: non-bracket bytes are stripped
with a C-level ``bytes.translate`` and the remaining brackets are
checked with an explicit stack, so deeply nested input cannot hit the
interpreter recursion limit and large inputs stay linear-time.
"""

from __future__ import annotations

import os
import sys

INPUT_DIR = "/input"
OUTPUT_DIR = "/output"

_TRUE = b"true\n"
_FALSE = b"false\n"

# Bytes that are not brackets; deleted in one C-level translate pass.
_BRACKETS = b"()[]{}"
_DELETE_NON_BRACKETS = bytes(
    value for value in range(256) if value not in _BRACKETS
)

# Map each bracket byte to a small code: opening brackets are positive,
# the matching closing bracket is the negation of its opener's code.
#   '(' -> 1, ')' -> -1, '[' -> 2, ']' -> -2, '{' -> 3, '}' -> -3
_CODE = [0] * 256
for _opener, _closer, _code in ((40, 41, 1), (91, 93, 2), (123, 125, 3)):
    _CODE[_opener] = _code
    _CODE[_closer] = -_code
del _opener, _closer, _code


def is_balanced(line: bytes) -> bool:
    """Return True when the brackets in *line* are correctly nested.

    Only ``()[]{}`` matter; every other byte is ignored.  An empty
    bracket sequence (including an empty line) is balanced.
    """
    brackets = line.translate(None, delete=_DELETE_NON_BRACKETS)
    if len(brackets) % 2:
        return False

    code_of = _CODE
    stack: list[int] = []
    push = stack.append
    pop = stack.pop
    for byte in brackets:
        code = code_of[byte]
        if code > 0:
            push(code)
        elif stack and stack[-1] == -code:
            pop()
        else:
            # Closing bracket with no opener, or a crossing pair
            # such as "([)]": the rest of the line cannot fix this.
            return False
    return not stack


def process(data: bytes) -> bytes:
    """Map raw input bytes to the raw output bytes.

    Lines are LF-terminated and the final line ends with LF, so
    splitting on ``b"\\n"`` leaves one trailing empty piece that is
    not a line; every piece before it is a line, empty ones included.
    Input without a trailing LF is tolerated by treating the final
    piece as a line too, and empty input produces empty output.
    """
    if not data:
        return b""

    lines = data.split(b"\n")
    if data.endswith(b"\n"):
        lines.pop()

    check = is_balanced
    return b"".join(_TRUE if check(line) else _FALSE for line in lines)


def find_input(input_dir: str = INPUT_DIR) -> str:
    """Return the path of the sole ``.in`` file inside *input_dir*."""
    names = sorted(
        name
        for name in os.listdir(input_dir)
        if name.endswith(".in")
        and os.path.isfile(os.path.join(input_dir, name))
    )
    if len(names) != 1:
        raise SystemExit(
            f"expected exactly one .in file in {input_dir}, "
            f"found {len(names)}"
        )
    return os.path.join(input_dir, names[0])


def output_path_for(input_path: str, output_dir: str = OUTPUT_DIR) -> str:
    """Return ``<output_dir>/<id>.out`` for ``.../<id>.in``."""
    stem = os.path.basename(input_path)[: -len(".in")]
    return os.path.join(output_dir, stem + ".out")


def main(argv: list[str] | None = None) -> int:
    """Read the input file, check every line, and write the output."""
    # Optional overrides exist only to make local testing convenient;
    # with no arguments the task's /input and /output are used.
    args = sys.argv[1:] if argv is None else argv
    input_dir = args[0] if len(args) > 0 else INPUT_DIR
    output_dir = args[1] if len(args) > 1 else OUTPUT_DIR

    input_path = find_input(input_dir)
    with open(input_path, "rb") as handle:
        data = handle.read()

    result = process(data)

    os.makedirs(output_dir, exist_ok=True)
    with open(output_path_for(input_path, output_dir), "wb") as handle:
        handle.write(result)
    return 0



if __name__ == "__main__":
    raise SystemExit(main())
