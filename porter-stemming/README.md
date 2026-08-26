# Porter Stemming Algorithm

A readable Python implementation of **Martin Porter's** suffix-stripping
algorithm (1980). It reduces inflected English words to their **stem** —
the part of a word common to all of its inflected variants — which is
useful in **Information Retrieval** for collapsing many word forms into a
single searchable term.

> Reference article — *[Porter Stemming Algorithm – Basic Intro](https://vijinimallawaarachchi.com/2017/05/09/porter-stemming-algorithm/)*
> by Vijini Mallawaarachchi (2017). See also the
> [official Porter Stemmer page](https://tartarus.org/martin/PorterStemmer/index.html)
> and the [Snowball description](https://snowball.tartarus.org/algorithms/porter/stemmer.html).

## What is stemming?

A **stem** is shared by all inflected variants of a word, e.g.:

| Inflected forms | Stem |
| --- | --- |
| CONNECTED, CONNECTION, CONNECTING | CONNECT |
| MULTIDIMENSIONAL | MULTIDIMENSION |
| CHARACTERIZATION | CHARACTER |

**Stemming** is the process of stripping suffixes (and some derivational
affixes) to recover that stem. The Porter Stemmer is a rule-based,
language-specific stemmer for English: each step applies a set of
suffix-replacement rules, and only the *longest* matching suffix in a set
is ever applied.

## Key concepts

### Vowels and consonants

A **consonant** is any letter that is not `a e i o u` and is not a `y`
that follows a *consonant*. So in `TOY` the consonants are `T` and `Y`,
and in `SYZYGY` they are `S`, `Z` and `G`. Everything else is a vowel.

This is implemented by [`is_consonant`](porter_stemmer.py) (and the
inverse [`is_vowel`](porter_stemmer.py)); the rule is the "y" special case
in `is_consonant`.

### The measure `m`

Any word can be written in the form

```
[C](VC)m[V]
```

where `C` is a run of consonants, `V` a run of vowels, `[ ]` means
optional. The integer `m` counts how many times the `VC` pattern repeats:

| m | Examples |
| --- | --- |
| 0 | TREE, TR, Y |
| 1 | TROUBLE, OATS, TREES |
| 2 | TROUBLES, PRIVATE, OATEN |

`m` is computed by [`measure`](porter_stemmer.py). Most rules are gated on
`m > 0` or `m > 1`, so `m` is the value that decides how far stripping
should go.

### Conditions

A rule is written `(condition) S1 → S2`: if the word ends with suffix `S1`
and the stem before it satisfies the condition, replace `S1` with `S2`.
Conditions use a few shorthands, each implemented as a helper:

| Condition | Meaning | Helper |
| --- | --- | --- |
| `*S` | stem ends with letter S | built into each rule |
| `*v*` | stem contains a vowel | [`has_vowel`](porter_stemmer.py) |
| `*d` | stem ends in a double consonant | [`ends_double`](porter_stemmer.py) |
| `*o` | stem ends `cvc`, 2nd `c` ≠ w/x/y | [`ends_cvc`](porter_stemmer.py) |

## The steps

Each function in [`porter_stemmer.py`](porter_stemmer.py) corresponds to
one step of the article. [`stem(word)`](porter_stemmer.py) runs them all
in order.

| Step | Article rules | Function |
| --- | --- | --- |
| 1a | `SSES→SS`, `IES→I`, `SS→SS`, `S→∅` (plurals) | [`step1a`](porter_stemmer.py) |
| 1b | `(m>0) EED→EE`, `(*v*) ED→∅`, `(*v*) ING→∅` + secondary pass | [`step1b`](porter_stemmer.py) |
| 1c | `(*v*) Y→I` | [`step1c`](porter_stemmer.py) |
| 2 | `(m>0)` map ~20 double suffixes to single | [`step2`](porter_stemmer.py) |
| 3 | `(m>0)` strip `-ic-`, `-ful`, `-ness`, etc. | [`step3`](porter_stemmer.py) |
| 4 | `(m>1)` strip ~19 suffixes; `(*S or *T)` for `-ion` | [`step4`](porter_stemmer.py) |
| 5a | `(m>1) E→∅`, `(m=1 and not *o) E→∅` | [`step5a`](porter_stemmer.py) |
| 5b | `(m>1 and *d and *L)→ single letter` | [`step5b`](porter_stemmer.py) |

Within a step, only one rule fires — the rule whose suffix `S1` is the
**longest** match at the end of the word; if its condition fails, no rule
in that step applies. See [`apply_rules`](porter_stemmer.py).

## Worked examples

From the article:

```
MULTIDIMENSIONAL -> multidimension
CHARACTERIZATION -> character
```

`CHARACTERIZATION` goes through Step 2 (`IZATION → IZE`, giving
`CHARACTERIZE`) then Step 4 (`IZE → ∅`, giving `CHARACTER`).

## Running it

From the repository root:

```bash
# Run the article's worked examples
uv run porter-stemming/main.py

# Stem specific words
uv run porter-stemming/main.py racing connected running

# Or pipe text in
echo "running cats jumped" | uv run porter-stemming/main.py
```

Note: `porter_stemmer.py` expects lower-case input (it folds to lower case
itself), and words of length 1 or 2 are returned unchanged, per the
reference implementation.
