"""A readable Python implementation of the Porter Stemming Algorithm.

Martin Porter's suffix-stripping algorithm (1980) reduces inflected
English words to their stem, e.g. "connected" -> "connect". It is used
widely in Information Retrieval to collapse variations of a word into a
single index term.

The implementation follows the rule set described in the introductory
article:

    Porter Stemming Algorithm - Basic Intro
    Vijini Mallawaarachchi, 2017
    https://vijinimallawaarachchi.com/2017/05/09/porter-stemming-algorithm/

Rules take the form ``(condition) S1 -> S2``: if the word ends with the
suffix S1, and the stem before S1 satisfies the condition, S1 is replaced
by S2. Within a set of rules only one is obeyed - the one with the longest
matching S1 - and if its condition is not met, no rule in the set applies.
"""

# A consonant is any letter that is not a vowel and not a "y" preceded by
# a consonant. We classify a letter per the article, so "y" is treated as
# a consonant when it starts a word or follows a vowel.
VOWELS = frozenset("aeiou")


def is_consonant(word: str, index: int) -> bool:
    """Return True if ``word[index]`` is a consonant.

    From the article: *"A consonant is a letter other than the vowels and
    other than a letter Y preceded by a consonant."* So in "TOY" the
    consonants are T and Y, and in "SYZYGY" they are S, Z and G.
    """
    letter = word[index]
    if letter in VOWELS:
        return False
    if letter == "y":
        return index == 0 or not is_consonant(word, index - 1)
    return True


def is_vowel(word: str, index: int) -> bool:
    """Return True if ``word[index]`` is a vowel."""
    return not is_consonant(word, index)


def measure(stem: str) -> int:
    """Return the measure ``m`` of a word part of the form ``[C](VC)m[V]``.

    ``m`` is the number of times the pattern ``(VC)`` (a vowel followed by
    a consonant) repeats. Examples:

        m=0  TREE, TR, EE, Y, BY
        m=1  TROUBLE, OATS, TREES, IVY
        m=2  TROUBLES, PRIVATE, OATEN, ROBBERY
    """
    m = 0
    i = 0

    # Skip the leading consonants: this is the "[C]" part of the form.
    while i < len(stem) and is_consonant(stem, i):
        i += 1

    # Count each (VC) pair.
    while i < len(stem):
        if is_consonant(stem, i):
            i += 1
            continue
        # Move through the vowel run.
        while i < len(stem) and is_vowel(stem, i):
            i += 1
        if i >= len(stem):
            break
        # We found a vowel followed by a consonant: that's one (VC).
        m += 1
        # Move through the consonant run.
        while i < len(stem) and is_consonant(stem, i):
            i += 1

    return m


def has_vowel(stem: str) -> bool:
    """Condition ``*v*``: the stem contains a vowel."""
    return any(is_vowel(stem, i) for i in range(len(stem)))


def ends_double(stem: str) -> bool:
    """Condition ``*d``: the stem ends with a double consonant (e.g. -TT, -SS)."""
    return (
        len(stem) >= 2
        and stem[-1] == stem[-2]
        and is_consonant(stem, len(stem) - 1)
    )


def ends_cvc(stem: str) -> bool:
    """Condition ``*o``: the stem ends ``cvc`` where the second c is not W, X or Y."""
    if len(stem) < 3:
        return False
    return (
        is_consonant(stem, len(stem) - 3)
        and is_vowel(stem, len(stem) - 2)
        and is_consonant(stem, len(stem) - 1)
        and stem[-1] not in "wxy"
    )


def m_gt_0(stem: str) -> bool:
    """Condition used by most Step 2/3 rules: the stem has ``m > 0``."""
    return measure(stem) > 0


def m_gt_1(stem: str) -> bool:
    """Condition used by Step 4 rules: the stem has ``m > 1``."""
    return measure(stem) > 1


def apply_rules(word: str, rules: list[tuple[str, str]]) -> tuple[str, str | None]:
    """Apply the longest matching rule from ``rules`` to ``word``.

    Each rule is a ``(suffix, replacement)`` pair and is given longest-suffix
    first. Only the longest matching suffix is considered; if its condition
    (checked later by the caller when relevant) fails the word is unchanged.
    Returns the new word and the matched suffix (or ``None``).
    """
    for suffix, replacement in rules:
        if word.endswith(suffix):
            return word[: -len(suffix)] + replacement, suffix
    return word, None


# ---------------------------------------------------------------------------
# Step 1a - plurals and "s" endings. All conditions are null (always apply).
# ---------------------------------------------------------------------------
def step1a(word: str) -> str:
    rules = [
        ("sses", "ss"),
        ("ies", "i"),
        ("ss", "ss"),
        ("s", ""),
    ]
    new_word, _ = apply_rules(word, rules)
    return new_word


# ---------------------------------------------------------------------------
# Step 1b - "-eed", "-ed", "-ing", plus a secondary pass over the new ending.
# ---------------------------------------------------------------------------
def step1b(word: str) -> str:
    # First set: (m>0) EED -> EE ; (*v*) ED -> "" ; (*v*) ING -> "".
    # The -eed rule is exclusive: if the word ends in -eed we never also
    # consider -ed/-ing (so e.g. "feed" stays "feed").
    if word.endswith("eed"):
        if measure(word[:-3]) > 0:
            return word[:-3] + "ee"
        return word
    if word.endswith("ed") and has_vowel(word[:-2]):
        word = word[:-2]
    elif word.endswith("ing") and has_vowel(word[:-3]):
        word = word[:-3]
    else:
        return word

    # Secondary pass (only if -ed or -ing was removed).
    for suffix, replacement in [("at", "ate"), ("bl", "ble"), ("iz", "ize")]:
        if word.endswith(suffix):
            return word[: -len(suffix)] + replacement
    if ends_double(word) and word[-1] not in "lsz":
        return word[:-1]
    if measure(word) == 1 and ends_cvc(word):
        return word + "e"
    return word


# ---------------------------------------------------------------------------
# Step 1c - (*v*) Y -> I.
# ---------------------------------------------------------------------------
def step1c(word: str) -> str:
    if word.endswith("y") and has_vowel(word[:-1]):
        return word[:-1] + "i"
    return word


# ---------------------------------------------------------------------------
# Step 2 - map double suffixes to single ones when m > 0.
# ---------------------------------------------------------------------------
def step2(word: str) -> str:
    rules = [
        ("ational", "ate"),
        ("tional", "tion"),
        ("enci", "ence"),
        ("anci", "ance"),
        ("izer", "ize"),
        ("abli", "able"),
        ("alli", "al"),
        ("entli", "ent"),
        ("eli", "e"),
        ("ousli", "ous"),
        ("ization", "ize"),
        ("ation", "ate"),
        ("ator", "ate"),
        ("alism", "al"),
        ("iveness", "ive"),
        ("fulness", "ful"),
        ("ousness", "ous"),
        ("aliti", "al"),
        ("iviti", "ive"),
        ("biliti", "ble"),
    ]
    for suffix, replacement in rules:
        if word.endswith(suffix):
            if measure(word[: -len(suffix)]) > 0:
                return word[: -len(suffix)] + replacement
            return word
    return word


# ---------------------------------------------------------------------------
# Step 3 - remove further derivational suffixes when m > 0.
# ---------------------------------------------------------------------------
def step3(word: str) -> str:
    rules = [
        ("icate", "ic"),
        ("ative", ""),
        ("alize", "al"),
        ("iciti", "ic"),
        ("ical", "ic"),
        ("ful", ""),
        ("ness", ""),
    ]
    for suffix, replacement in rules:
        if word.endswith(suffix):
            if measure(word[: -len(suffix)]) > 0:
                return word[: -len(suffix)] + replacement
            return word
    return word


# ---------------------------------------------------------------------------
# Step 4 - strip suffixes when m > 1 (the -ion rule also needs *S or *T).
# ---------------------------------------------------------------------------
def step4(word: str) -> str:
    rules = [
        ("al", ""),
        ("ance", ""),
        ("ence", ""),
        ("er", ""),
        ("ic", ""),
        ("able", ""),
        ("ible", ""),
        ("ant", ""),
        ("ement", ""),
        ("ment", ""),
        ("ent", ""),
        ("ion", ""),
        ("ou", ""),
        ("ism", ""),
        ("ate", ""),
        ("iti", ""),
        ("ous", ""),
        ("ive", ""),
        ("ize", ""),
    ]
    for suffix, _ in rules:
        if word.endswith(suffix):
            stem = word[: -len(suffix)]
            if suffix == "ion":
                # (m > 1 and (*S or *T)) ION -> ""
                if measure(stem) > 1 and (stem.endswith("s") or stem.endswith("t")):
                    return stem
            elif measure(stem) > 1:
                return stem
            return word
    return word


# ---------------------------------------------------------------------------
# Step 5a - (m > 1) E -> "" and (m = 1 and not *o) E -> "".
# ---------------------------------------------------------------------------
def step5a(word: str) -> str:
    if word.endswith("e"):
        stem = word[:-1]
        if measure(stem) > 1:
            return stem
        if measure(stem) == 1 and not ends_cvc(stem):
            return stem
    return word


# ---------------------------------------------------------------------------
# Step 5b - (m > 1 and *d and *L) -> single letter.
# ---------------------------------------------------------------------------
def step5b(word: str) -> str:
    if measure(word) > 1 and ends_double(word) and word.endswith("l"):
        return word[:-1]
    return word


def stem(word: str) -> str:
    """Reduce an English word to its Porter stem.

    The input is lower-cased first. Words of length 1 or 2 are returned
    unchanged (per the reference implementation). Steps 1a through 5b run in
    order, producing the final stem.
    """
    word = word.lower()
    if len(word) <= 2:
        return word

    word = step1a(word)
    word = step1b(word)

    # After step1ab the reference implementation skips the remaining steps
    # if the word has been reduced to a single letter (e.g. "ied" -> "i").
    if len(word) > 1:
        word = step1c(word)
        word = step2(word)
        word = step3(word)
        word = step4(word)
        word = step5a(word)
        word = step5b(word)

    return word
