"""One Sentence, One Unpopular Truth.

Writes a single brutally honest sentence about everyday life to
``entry.txt`` inside the output directory given by the harness.

Usage:
    python3 main.py [<output-dir>]

The output directory defaults to $MAKEFUN_OUTPUT_DIR, then to /output
(the harness path). The program never writes inside its own repository:
the output directory must be supplied by the harness or the caller.

The sentence is validated before anything is written: it must be
non-empty, 1-200 characters, a single line, and exactly one sentence.
Any violation fails loudly with a clear message and a non-zero exit.
"""

import os
import re
import sys

SENTENCE = (
    "Your 'quick check' at 11:47 pm ended at 1:12 am, "
    "and you cannot name a single thing you saw."
)

MAX_CHARS = 200

# One sentence = exactly one sentence-ending mark, and it closes the text.
TERMINATORS = ".!?"


def resolve_output_dir(argv):
    """Pick the output directory: argv, then env, then the harness default."""
    if len(argv) > 1:
        return argv[1]
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return env_dir
    return "/output"


def refuse_repo_dir(out_dir):
    """Never write inside this program's own repository directory."""
    repo_dir = os.path.realpath(os.path.dirname(os.path.abspath(__file__)))
    target = os.path.realpath(out_dir)
    if target == repo_dir or target.startswith(repo_dir + os.sep):
        return "output directory %s is inside the repository" % target
    return None


def validate(text):
    """Return a list of problems with `text`; empty means it is valid."""
    problems = []
    if not text or not text.strip():
        problems.append("text is empty or only whitespace")
        return problems
    if len(text) != len(text.strip()):
        problems.append("text has leading or trailing whitespace")
    if len(text) > MAX_CHARS:
        problems.append(
            "text is %d characters, over the %d limit" % (len(text), MAX_CHARS)
        )
    if "\n" in text or "\r" in text:
        problems.append("text spans more than one line")
    if any(ord(ch) < 0x20 and ch not in "\t" for ch in text):
        problems.append("text contains a control character")
    if len(text.encode("utf-8")) > MAX_CHARS:
        problems.append(
            "text is %d bytes in UTF-8, over the %d limit"
            % (len(text.encode("utf-8")), MAX_CHARS)
        )
    marks = [ch for ch in text if ch in TERMINATORS]
    if len(marks) != 1:
        problems.append(
            "text has %d sentence-ending marks, expected exactly 1" % len(marks)
        )
    elif text[-1] not in TERMINATORS:
        problems.append("the single sentence-ending mark is not the last character")
    if re.search(r"\s{2,}", text):
        problems.append("text contains a run of two or more spaces")
    return problems


def main(argv):
    problems = validate(SENTENCE)
    if problems:
        for problem in problems:
            print("invalid entry: " + problem, file=sys.stderr)
        return 1
    out_dir = resolve_output_dir(argv)
    repo_problem = refuse_repo_dir(out_dir)
    if repo_problem:
        print("invalid output: " + repo_problem, file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(SENTENCE)
    # Read back what was written: the file must hold exactly the sentence.
    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != SENTENCE:
        print("invalid output: file does not match the validated sentence",
              file=sys.stderr)
        return 1
    print("wrote %d characters (%d bytes) to %s"
          % (len(SENTENCE), len(SENTENCE.encode("utf-8")), path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
