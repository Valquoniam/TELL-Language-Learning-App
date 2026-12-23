"""`make translate-starters`: translate the starter lists' example sentences ahead, into the app's languages.

The app translates each sentence the first time someone sees it, and keeps it for everyone. This does it for all the
starters at once, with the server's AI (TELL_LLM_MODE and its key in .env), into the database in .env. It only asks
the AI for what isn't translated yet, so it can be stopped and run again.

    uv run python scripts/translate_starters.py              # count what's left, change nothing
    uv run python scripts/translate_starters.py --go         # translate it all
    uv run python scripts/translate_starters.py --go de fr   # only German sentences, only into French
"""

import sys

from sqlmodel import Session

from tell_backend.data.seed import SEED, starters
from tell_backend.db import engine
from tell_backend.llm.client import resolve
from tell_backend.services import sentences

TARGETS = ["en", "fr", "de", "it"]


def todo(session: Session, lang: str, target: str) -> list[str]:
    texts = list(
        dict.fromkeys(sentences.norm(s) for e in starters(lang) for s in e.get("sents", "").split("\n") if s.strip())
    )
    have = sentences.cached(session, lang, target, texts)
    return [t for t in texts if t not in have]


def main() -> None:
    args = [a for a in sys.argv[1:] if a != "--go"]
    go = "--go" in sys.argv
    langs = [args[0]] if args else list(SEED)
    targets = [args[1]] if len(args) > 1 else TARGETS
    if go and resolve()[0] == "fake":
        sys.exit("The server's AI is the demo (TELL_LLM_MODE=fake): set a real one in .env first.")
    total = 0
    with Session(engine) as session:
        for lang in langs:
            for target in targets:
                if target == lang:
                    continue
                left = todo(session, lang, target)
                total += len(left)
                print(f"{lang} → {target}: {len(left)} sentences to translate")
                for i in range(0, len(left) if go else 0, sentences.MAX):
                    done = sentences.translate(session, lang, target, left[i : i + sentences.MAX])
                    print(f"  {min(i + sentences.MAX, len(left))}/{len(left)} ({len(done)} in this part)")
    calls = -(-total // sentences.BATCH)
    print(f"{'Done' if go else 'Left'}: {total} sentences, about {calls} AI calls of {sentences.BATCH}.")
    if not go and total:
        print("Run again with --go to translate them.")


if __name__ == "__main__":
    main()
