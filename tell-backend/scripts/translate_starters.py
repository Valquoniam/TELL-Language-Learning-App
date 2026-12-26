"""`make translate-starters`: translate the starter lists' example sentences ahead, into the app's languages.

The app translates each sentence the first time someone sees it, and keeps it for everyone. This does it for all the
starters at once, into the database in .env, with the server's AI (TELL_LLM_MODE) or the one given with --ai (vllm:
your GPU, started with `make vllm`; ollama, claude, openai: with their address or key in .env). It only asks the AI
for what isn't translated yet, so it can be stopped and run again.

    uv run python scripts/translate_starters.py                     # count what's left, change nothing
    uv run python scripts/translate_starters.py --go --ai vllm      # translate it all with your vLLM
    uv run python scripts/translate_starters.py --go --ai vllm de fr  # only German sentences, only into French
"""

import sys

from sqlmodel import Session

from tell_backend.data.seed import SEED, starters
from tell_backend.db import engine
from tell_backend.llm.client import AIChoice, ai_choice, resolve
from tell_backend.llm.providers import PROVIDERS
from tell_backend.services import sentences

TARGETS = ["en", "fr", "de", "it"]


def todo(session: Session, lang: str, target: str) -> list[str]:
    texts = list(
        dict.fromkeys(sentences.norm(s) for e in starters(lang) for s in e.get("sents", "").split("\n") if s.strip())
    )
    have = sentences.cached(session, lang, target, texts)
    return [t for t in texts if t not in have]


def main() -> None:
    args = sys.argv[1:]
    go = "--go" in args
    provider = ""
    if "--ai" in args:
        i = args.index("--ai")
        provider = args[i + 1] if i + 1 < len(args) else ""
        if provider not in PROVIDERS:
            sys.exit(f"--ai: one of {', '.join(PROVIDERS)}")
        del args[i : i + 2]
        ai_choice.set(AIChoice(provider=provider))
    args = [a for a in args if a != "--go"]
    langs = [args[0]] if args else list(SEED)
    targets = [args[1]] if len(args) > 1 else TARGETS
    used, model = resolve()
    if provider and used != provider:
        sys.exit(f"{provider} isn't set up here (its address or key in .env), or isn't running.")
    if go and used == "fake":
        sys.exit("That's the demo AI (TELL_LLM_MODE=fake): choose a real one, e.g. --ai vllm.")
    print(f"AI: {used} {model}".rstrip())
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
