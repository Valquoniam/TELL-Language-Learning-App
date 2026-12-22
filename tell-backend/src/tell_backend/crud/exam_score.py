from sqlmodel import Session, select

from ..models import ExamScore


def list_for_user(session: Session, user_id: str) -> list[ExamScore]:
    return list(session.exec(select(ExamScore).where(ExamScore.user_id == user_id)).all())


def get(session: Session, user_id: str, level: str, module: str) -> ExamScore | None:
    return session.get(ExamScore, (user_id, level, module))


def record(session: Session, user_id: str, level: str, module: str, score: int) -> ExamScore:
    """Keep the best score."""
    row = get(session, user_id, level, module) or ExamScore(user_id=user_id, level=level, module=module, best=0)
    row.best = max(row.best, score)
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def delete(session: Session, row: ExamScore) -> None:
    session.delete(row)
    session.commit()
