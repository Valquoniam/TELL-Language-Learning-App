"""Songs: lyrics the learner pasted from their own copy."""

import json

from fastapi import APIRouter, Depends

from ... import crud
from ...llm.pipeline import run_task
from ...schemas.ai import Entry
from ...schemas.common import LangCode
from ...schemas.song import SongCreate, SongRead, SongTranslateIn, SongTranslation, SongUpdate
from ...services.vocab import UI_NAME, lang_vars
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
    if data.text is not None and data.text != song.text:
        song.translations = None  # made for the old lyrics
    return crud.songs.update(session, song, data)


@router.delete("/{song_id}", status_code=204)
def delete_song(song: OwnedSong, session: SessionDep):
    crud.songs.delete(session, song)


@router.post("/{song_id}/key-vocab", response_model=list[Entry])
def key_vocab(song: OwnedSong):
    """The 10 most useful words and expressions of the song (never whole lines)."""
    return run_task("key_vocab", text=song.text[:6000], **lang_vars(song.lang))


_VERSION = 2  # of the stored translations


@router.post("/{song_id}/translate", response_model=SongTranslation)
def translate_song(song: OwnedSong, data: SongTranslateIn, session: SessionDep):
    """The lyrics translated line by line into the page language (English for a song in that language), to read
    beside the original. Made once, then kept with the song."""
    target = "en" if data.ui == song.lang else data.ui
    done = song.translations or {}
    if done.get("v") != _VERSION:
        done = {"v": _VERSION}  # made before the lines were numbered: they could be one line off
    if target not in done:
        rows = song.text.split("\n")
        full = [i for i, line in enumerate(rows) if line.strip()]
        lines = [rows[i].strip() for i in full]
        numbered = {str(n + 1): line for n, line in enumerate(lines)}
        args = {"lines": json.dumps(numbered, ensure_ascii=False), "count": len(lines), "target_name": UI_NAME[target]}
        out = run_task("song_translation", **args, **lang_vars(song.lang)) if lines else []
        put = [""] * len(rows)
        for i, line in zip(full, out, strict=True):
            put[i] = line.strip()
        done = done | {target: put}  # a new dict, so the JSON column is saved
        song.translations = done
        crud.songs.save(session, song)
    return SongTranslation(target=target, lines=done[target])
