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
        
        self.title("Financial Management APP")
        self.geometry("800x550")

        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        self.sender_list = ["Me", "Work", "Gig"]
        self.receiver_list = ["Me", "Weekly Expenses"]

        self.overview = self.tabs.add("Overview")
        self.addtransaction = self.tabs.add("Add Transaction")
        self.options = self.tabs.add("Options")

        # Overview content:

        # Add transaction content:

        self.at_serder_text = ctk.CTkLabel(self.addtransaction, text = "Sender", font = ("Arial", 46))
        self.at_serder_text.place(x = 10, y = 20)

        self.at_sender_comboBox = ctk.CTkComboBox(self.addtransaction, values = self.sender_list, width = 200, height = 50, font = ("Arial", 46))
        self.at_sender_comboBox.place(x = 230, y = 20)

        self.at_receiver_text = ctk.CTkLabel(self.addtransaction, text = "Receiver", font = ("Arial", 46))
        self.at_receiver_text.place(x = 10, y = 150)
        
        self.at_receiver_comboBox = ctk.CTkComboBox(self.addtransaction, values = self.receiver_list, width = 200, height = 50, font = ("Arial", 46))
        self.at_receiver_comboBox.place(x = 230, y = 150)

        self.at_value_entry = ctk.CTkEntry(self.addtransaction, placeholder_text = "Value", font = ("Arial", 42))
        self.at_value_entry.place(x = 570, y = 330)

        self.at_note_label = ctk.CTkEntry(self.addtransaction, placeholder_text = "Add a note(Optional): " , font = ("Arial", 22), width = 420, height=50)
        #self.at_note_label.insert("1.0", "Add a note: (optional) ")
        self.at_note_label.place(x = 10, y = 360)

        self.at_done_button = ctk.CTkButton(self.addtransaction, text = "Done", font = ("Arial",46))
        self.at_done_button.place(x = 570, y = 400)

app = App()
app.mainloop()