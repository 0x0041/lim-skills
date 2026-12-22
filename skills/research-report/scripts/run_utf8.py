#!/usr/bin/env python3
"""Run a UTF-8 Python source file, bypassing the source tokenizer.

Usage: python3 run_utf8.py <script.py> [args...]

The target script is read as UTF-8, compiled and executed as __main__.
Use it for scripts with long non-ASCII string literals that fail with
"SyntaxError: Non-UTF-8 code" on a direct run although the file is valid UTF-8.
"""
import sys

path = sys.argv[1]
sys.argv = sys.argv[1:]
src = open(path, encoding='utf-8').read()
code = compile(src, path, 'exec')
exec(code, {'__name__': '__main__', '__file__': path})
