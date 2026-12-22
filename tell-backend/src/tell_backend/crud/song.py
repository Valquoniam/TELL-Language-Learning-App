from sqlmodel import Session, col

from ..models import Song
from .base import OwnedRepository


class SongRepository(OwnedRepository[Song]):
    def for_lang(self, session: Session, user_id: str, lang: str) -> list[Song]:
        return self.list(session, user_id, Song.lang == lang, order_by=col(Song.created_at))


songs = SongRepository(Song)
