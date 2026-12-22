from sqlalchemy import func
from sqlmodel import Session, col, select

from ..models import Word
from .base import OwnedRepository


def same_key(word: str, art: str) -> tuple[str, str]:
    """Two entries are the same word when spelled alike (ignoring case) with the same article: "die Bank" twice,
    but not "der See" and "die See", nor the verb "essen" and the noun "das Essen"."""
    return " ".join(word.split()).lower(), art.strip()


class WordRepository(OwnedRepository[Word]):
    def for_lang(self, session: Session, user_id: str, lang: str) -> list[Word]:
        return self.list(session, user_id, Word.lang == lang, order_by=col(Word.word))

    def changes(self, session: Session, user_id: str, lang: str, since: int) -> tuple[list[Word], int]:
        """Entries changed after `since` (epoch ms), and how many entries the deck has."""
        mine = (Word.user_id == user_id, Word.lang == lang)
        changed = self.list(session, user_id, Word.lang == lang, Word.updated_at > since)
        count = session.exec(select(func.count()).select_from(Word).where(*mine)).one()
        return changed, count

    def find_same(self, session: Session, user_id: str, lang: str, word: str, art: str) -> Word | None:
        """The entry the deck already has for this word (same spelling, any case, and same article)."""
        text, art = same_key(word, art)
        query = select(Word).where(
            Word.user_id == user_id, Word.lang == lang, func.lower(Word.word) == text, Word.art == art
        )
        return session.exec(query).first()

    def add_new(self, session: Session, user_id: str, lang: str, entries: list[dict]) -> list[Word]:
        """Add entries in one commit, skipping words the deck already holds."""
        rows = session.exec(select(Word.word, Word.art).where(Word.user_id == user_id, Word.lang == lang)).all()
        have = {same_key(word, art) for word, art in rows}
        added: list[Word] = []
        for e in entries:
            key = same_key(e["word"], e.get("art", ""))
            if key in have:
                continue
            have.add(key)
            w = self.build(user_id, {**e, "lang": lang})
            session.add(w)
            added.append(w)
        # Every value is set here (ids, timestamps…): no need to read each row back (one round trip per row on Neon)
        keep, session.expire_on_commit = session.expire_on_commit, False
        try:
            session.commit()
        finally:
            session.expire_on_commit = keep
        return added


words = WordRepository(Word)
