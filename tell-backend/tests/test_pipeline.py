import pytest

from tell_backend.llm import pipeline
from tell_backend.llm.client import LLMUnavailableError
from tell_backend.llm.pipeline import LLMTaskError, parse_json, run_task


def test_parse_json_tolerates_fences_and_prose():
    assert parse_json('```json\n{"a": 1}\n```') == {"a": 1}
    assert parse_json('Sure! Here it is: [{"a": 1}] Hope it helps.') == [{"a": 1}]


def test_retry_then_success(monkeypatch):
    replies = iter(["not json at all", '{"sentence": "Ich gehe."}'])
    monkeypatch.setattr(pipeline.GatewayLLM, "_call", lambda self, prompt, *a, **k: next(replies))
    assert run_task("suggest_sentence", N="German", kind="word", label="gehen") == "Ich gehe."


def test_gives_up_after_max_attempts(monkeypatch):
    monkeypatch.setattr(pipeline.GatewayLLM, "_call", lambda self, prompt, *a, **k: '{"nope": 1}')
    with pytest.raises(LLMTaskError) as e:
        run_task("suggest_sentence", N="German", kind="word", label="gehen")
    assert not e.value.unavailable


def test_unavailable_is_not_retried(monkeypatch):
    calls = []

    def boom(self, prompt, *a, **k):
        calls.append(1)
        raise LLMUnavailableError("down")

    monkeypatch.setattr(pipeline.GatewayLLM, "_call", boom)
    with pytest.raises(LLMTaskError) as e:
        run_task("translate", N="German", text="Bonjour")
    assert e.value.unavailable and len(calls) == 1


def test_prompts_render_user_text_verbatim():
    from tell_backend.llm.prompts import CHECK_SENTENCE

    out = CHECK_SENTENCE.invoke(
        {
            "N": "German",
            "kind": "word",
            "label": "der Hund",
            "meaning": "dog",
            "text": "{{ evil }} {% x %}",
            "lvl": "A1",
            "facts": "",
            "is_de": True,
        }
    ).to_string()
    assert "{{ evil }} {% x %}" in out and "(CEFR A1)" in out and '"der Hund" (meaning: dog)' in out
    assert "Dictionary facts" not in out  # nothing known: no empty line for it


def test_a_noun_without_article_gets_it_from_the_starter_list():
    """Small local models (Qwen 4B) often return a noun as a bare "word": known nouns and their compounds are fixed."""
    from tell_backend.llm.tasks import entry

    e = entry({"word": "Regenschirm", "type": "word", "en": "umbrella"}, "de")
    assert (e["art"], e["plural"]) == ("der", "Regenschirme")
    assert entry({"word": "Haustür", "art": "die", "plural": "Haustüren"}, "de")["art"] == "die"  # given: kept
    assert entry({"word": "Xylofon"}, "de")["art"] == ""  # unknown: left alone


def test_the_buddy_may_not_echo_the_learner():
    """Qwen 4B used to send back the learner's message, corrected, as Lena's reply: rejected, so the model retries."""
    import pytest

    from tell_backend.llm.tasks import TASKS

    check = TASKS["buddy_chat"].validate
    last = "Hallo! Mein name ist Valentin, mir geht es hut, wie laüft es ?"
    with pytest.raises(ValueError, match="repeats"):
        check({"reply": "Hallo! Mein Name ist Valentin, mir geht es gut, wie läuft es?", "fix": ""}, {"last": last})
    ok = check({"reply": "Hallo Valentin! Mir geht's gut. Und dir?", "fix": "… gut …", "tip": "gut"}, {"last": last})
    assert ok["reply"].startswith("Hallo Valentin")
    assert check({"reply": "Hallo!"}, {"last": "Hallo!"})["reply"] == "Hallo!"  # a short greeting back is fine
