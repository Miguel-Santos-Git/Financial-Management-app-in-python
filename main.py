import sqlite3
from sqlalchemy import create_engine, String, Float
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

class Base(DeclarativeBase):
    pass

class Trasactions(Base):
    __tablename__ = "trasactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    value: Mapped[float] = mapped_column(Float)
    receiver: Mapped[String] = mapped_column(String(50))
    sender: Mapped[String] = mapped_column(String(50))

engine = create_engine("sqlite:///financial.db")
Base.metadata.create_all(engine)


def add_transaction(receiver, sender, value):
    with Session(engine) as session:
        new_transaction = Trasactions(receiver = receiver, sender = sender, value = value)

        session.add(new_transaction)
        session.commit()

def start():
    while True:
        choice = int(input("Enter a number: "))

        match choice:
            case 1:
                receiver = input("Enter receiver: ")
                sender = input("Enter sender: ")
                value = float(input("Enter value: "))
                add_transaction(receiver, sender, value)

if __name__ == "__main__":
    start()