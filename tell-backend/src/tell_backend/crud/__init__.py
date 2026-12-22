"""Data access. Routes and services go through these, never through raw queries."""

from . import exam_score, user
from .song import songs
from .word import words

__all__ = ["exam_score", "songs", "user", "words"]
