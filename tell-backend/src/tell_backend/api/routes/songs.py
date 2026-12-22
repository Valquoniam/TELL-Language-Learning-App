"""Songs: lyrics the learner pasted from their own copy."""

from fastapi import APIRouter, Depends

from ... import crud
from ...llm.pipeline import run_task
from ...schemas.ai import Entry
from ...schemas.common import LangCode
from ...schemas.song import SongCreate, SongRead, SongUpdate
from ...services.vocab import lang_vars
from ..deps import CurrentUser, OwnedSong, SessionDep, bind_ai_choice

router = APIRouter(prefix="/songs", tags=["songs"], dependencies=[Depends(bind_ai_choice)])


@router.get("", response_model=list[SongRead])
def list_songs(session: SessionDep, user: CurrentUser, lang: LangCode = "de"):
    return crud.songs.for_lang(session, user.id, lang)


@router.post("", response_model=SongRead, status_code=201)
def create_song(data: SongCreate, session: SessionDep, user: CurrentUser):
    return crud.songs.create(session, user.id, data)


@router.get("/{song_id}", response_model=SongRead)
def get_song(song: OwnedSong):
    return song


@router.patch("/{song_id}", response_model=SongRead)
def update_song(song: OwnedSong, data: SongUpdate, session: SessionDep):
    return crud.songs.update(session, song, data)


@router.delete("/{song_id}", status_code=204)
def delete_song(song: OwnedSong, session: SessionDep):
    crud.songs.delete(session, song)


@router.post("/{song_id}/key-vocab", response_model=list[Entry])
def key_vocab(song: OwnedSong):
    """The 10 most useful words and expressions of the song (never whole lines)."""
    return run_task("key_vocab", text=song.text[:6000], **lang_vars(song.lang))
