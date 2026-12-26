"""Every starter comes with an example sentence, and data/examples only lists starter words."""

import pytest

from tell_backend.data import bulk, examples, seed_world
from tell_backend.data.languages import LANGS
from tell_backend.data.seed import starters


@pytest.mark.parametrize("lang", list(LANGS))
def test_every_starter_has_an_example(lang: str) -> None:
    missing = [e["word"] for e in starters(lang) if not e["sents"].strip()]
    assert not missing, f"{lang}: {len(missing)} starters without an example, e.g. {missing[:10]}"


@pytest.mark.parametrize("lang", [lang for lang in LANGS if examples.sentences(lang)])
def test_examples_match_starters(lang: str) -> None:
    words = {e["word"].lower() for e in seed_world.entries(lang)}
    orphans = sorted(set(examples.sentences(lang)) - words)
    assert not orphans, f"{lang}: examples for words that are not starters: {orphans[:10]}"
    for word, sent in examples.sentences(lang).items():
        assert sent and sent[-1] in '.!?…»"', f"{lang} {word!r}: {sent!r} is not a full sentence"
        assert "|" not in sent


@pytest.mark.parametrize("lang", [lang for lang in LANGS if examples.sentences(lang)])
def test_no_duplicate_lines(lang: str) -> None:
    seen: set[str] = set()
    for name in [lang] + [f"{lang}_{i}" for i in range(2, 10)]:
        try:
            text = str(__import__(f"{examples.__name__}.{name}", fromlist=["TEXT"]).TEXT)
        except ModuleNotFoundError:
            break
        for line in filter(str.strip, text.splitlines()):
            word = line.partition("|")[0].strip().lower()
            assert word not in seen, f"{lang}: {word!r} has two example lines"
            seen.add(word)
    assert bulk.text(lang)  # a language with examples has a big list
