from typing import Literal

from ..data.languages import EntryType, LangCode, Level, UiLang

OptLevel = Level | Literal[""]
ExamModule = Literal["Lesen", "Hören", "Schreiben"]

__all__ = ["EntryType", "ExamModule", "LangCode", "Level", "OptLevel", "UiLang"]
