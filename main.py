import customtkinter as ctk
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

# main ctk
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Financial Maagement APP")
        self.geometry("800x550")

        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        self.tabs.add("Home")
        self.tabs.add("Options")
        self.tabs.add("Overview")
        self.tabs.add("Add Transaction")

        self.home = self.tabs.tab("Home")
        self.options = self.tabs.tab("Options")
        self.overview = self.tabs.tab("Overview")
        self.addtransaction = self.tabs.tab("Add Transaction")

        # Home content:
        

app = App()
app.mainloop()