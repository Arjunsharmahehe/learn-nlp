"""Command-line demo of the Porter Stemming Algorithm.

Usage:
    uv run porter-stemming/main.py WORD [WORD ...]
    echo "running running" | uv run porter-stemming/main.py

With no arguments and no piped input, it runs the worked examples from
the article:
    https://vijinimallawaarachchi.com/2017/05/09/porter-stemming-algorithm/
"""

import sys

from porter_stemmer import stem

# The Article's worked examples plus a few classic canonical ones.
DEMO_WORDS = [
    "MULTIDIMENSIONAL",
    "CHARACTERIZATION",
    "caresses",
    "ponies",
    "cats",
    "agreed",
    "disabled",
    "matting",
    "mating",
    "meeting",
    "milling",
    "messing",
]


def main() -> None:
    args = sys.argv[1:]
    if args:
        words = args
    elif not sys.stdin.isatty():
        words = sys.stdin.read().split()
    else:
        words = DEMO_WORDS

    for word in words:
        print(f"{word:<20} -> {stem(word)}")


if __name__ == "__main__":
    main()
