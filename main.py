"""Copy the Solana one-liner entry into the grader's output folder.

The competition grades a single line of copy, so this program does
exactly one job: it reads entry.txt from beside this file, checks
that it really is one short plain-text line, and writes an identical
copy to $MAKEFUN_OUTPUT_DIR/entry.txt. Anything unexpected makes the
program stop with a clear error instead of producing a bad output.
"""

import os
import stat
import sys

SOURCE_NAME = "entry.txt"
TARGET_NAME = "entry.txt"
MAX_SOURCE_BYTES = 64 * 1024
MAX_LINE_CHARS = 200


def fail(message):
    """Print an error and exit non-zero; never pretend a bad run worked."""
    print("error: " + message, file=sys.stderr)
    raise SystemExit(1)


def read_source():
    """Load entry.txt and return its raw bytes after basic sanity checks."""
    here = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(here, SOURCE_NAME)
    if not os.path.isfile(source_path):
        fail("missing source file: " + SOURCE_NAME)
    try:
        with open(source_path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        fail("could not read " + SOURCE_NAME + ": " + str(exc))
    if len(raw) == 0:
        fail(SOURCE_NAME + " is empty")
    if len(raw) > MAX_SOURCE_BYTES:
        fail(SOURCE_NAME + " is too large: %d bytes" % len(raw))
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        fail(SOURCE_NAME + " is not valid UTF-8 text")
    lines = text.splitlines()
    if len(lines) != 1:
        fail(SOURCE_NAME + " must hold exactly one line, found %d" % len(lines))
    if len(lines[0]) == 0:
        fail(SOURCE_NAME + " holds an empty line")
    if len(lines[0]) > MAX_LINE_CHARS:
        fail("entry line is %d characters, over the 200 limit" % len(lines[0]))
    return raw


def output_folder():
    """Resolve the output directory from the environment, creating it."""
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if not target_dir:
        fail("MAKEFUN_OUTPUT_DIR is not set")
    try:
        os.makedirs(target_dir, exist_ok=True)
    except OSError as exc:
        fail("could not create output directory: " + str(exc))
    if not os.path.isdir(target_dir):
        fail("output path is not a directory: " + target_dir)
    return target_dir


def write_and_check(raw, target_dir):
    """Write the copy, make it world-readable, and prove it matches."""
    target_path = os.path.join(target_dir, TARGET_NAME)
    try:
        with open(target_path, "wb") as handle:
            handle.write(raw)
    except OSError as exc:
        fail("could not write " + TARGET_NAME + ": " + str(exc))
    try:
        os.chmod(target_path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    except OSError as exc:
        fail("could not set permissions on output: " + str(exc))
    try:
        with open(target_path, "rb") as handle:
            copied = handle.read()
    except OSError as exc:
        fail("could not re-read output for verification: " + str(exc))
    if copied != raw:
        fail("verification failed: output differs from " + SOURCE_NAME)
    print("wrote %s (%d bytes), verified byte-identical" % (target_path, len(raw)))


def main():
    raw = read_source()
    target_dir = output_folder()
    write_and_check(raw, target_dir)


if __name__ == "__main__":
    main()
