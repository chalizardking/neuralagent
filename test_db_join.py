from sqlmodel import SQLModel, Field, Relationship, Session, select
from sqlalchemy import create_engine
import datetime
from typing import Optional, List

class Thread(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int
    status: str
    thread_tasks: List["ThreadTask"] = Relationship(back_populates="thread")

class ThreadTask(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    thread_id: int = Field(foreign_key="thread.id")
    task_text: str
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.now)
    thread: Optional[Thread] = Relationship(back_populates="thread_tasks")

engine = create_engine("sqlite:///:memory:")
SQLModel.metadata.create_all(engine)

with Session(engine) as session:
    t = Thread(user_id=1, status="active")
    session.add(t)
    session.commit()
    session.refresh(t)

    tt = ThreadTask(thread_id=t.id, task_text="task")
    session.add(tt)
    session.commit()

    # Test join
    res = session.exec(select(ThreadTask).join(Thread).where(
        Thread.user_id == 1,
        Thread.status == "active"
    ).order_by(ThreadTask.created_at.desc()).limit(10)).all()
    print("Join result:", res)
