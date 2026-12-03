import math
import customtkinter as ctk
from sqlalchemy import create_engine, String, Float, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

class Base(DeclarativeBase):
    pass

class Trasactions(Base):
    __tablename__ = "trasactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    value: Mapped[float] = mapped_column(Float)
    note: Mapped[String] = mapped_column(String)
    receiver: Mapped[String] = mapped_column(String(50))
    sender: Mapped[String] = mapped_column(String(50))

engine = create_engine("sqlite:///financial.db")
Base.metadata.create_all(engine)
session = Session(engine)

def add_transaction(receiver, sender, value, note):
    if not note:
        note = " "

    with session as s:
        new_transaction = Trasactions(receiver = receiver, sender = sender, value = value, note = note)

        s.add(new_transaction)
        s.commit()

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

        #Others:
        def error_mensage(error_text: str):
            print(error_text)

        def success_transaction(sender, receiver):
            if not sender in self.sender_list:
                self.sender_list.append(sender)
                self.at_sender_comboBox.configure(values = self.sender_list)

            if not receiver in self.receiver_list:
                self.receiver_list.append(receiver)
                self.at_receiver_comboBox.configure(values = self.receiver_list)

            print("sucess in transaction")
            changed_balance()

        def changed_balance():
            value = 0
            positives = session.scalars(select(Trasactions).where(Trasactions.receiver == "Me")).all()
            for p in positives:
                value += p.value

            negatives = session.scalars(select(Trasactions).where(Trasactions.sender == "Me")).all()
            for n in negatives:
                value -= n.value

            value = math.trunc(value * 100) / 100
            value = str(value)
            value = value.replace(".", ",")

            self.ov_balance_value_label.configure(text = value)


        # Overview content:

        self.ov_balance_text = ctk.CTkLabel(self.overview, text = "Balance:", font = ("Arial", 52))
        self.ov_balance_text.place(x = 10, y = 50)

        self.ov_balance_value_label = ctk.CTkLabel(self.overview, text = "0", font = ("Arial", 52))
        self.ov_balance_value_label.place(relx = .3, y = 50)
        changed_balance()

        # Add transaction content:

        def Done():
            sender = self.at_sender_comboBox.get()
            receiver = self.at_receiver_comboBox.get()
            value = self.at_value_entry.get()
            note = self.at_note_entry.get()

            value = value.replace(" ", "")
            value = value.replace(".", "")
            value = value.replace(",", ".")

            if sender == receiver:
                error_mensage("The sender can't is equal to receiver.")
                return

            try:
                value = float(value)
            except ValueError:
                error_mensage("The value needs is a number.")
                return
            
            if not value > 0:
                error_mensage("The value needs is positive and bigger than zero.")
                return
            
            add_transaction(receiver = receiver, sender = sender, value = value, note = note)
            success_transaction(sender, receiver)
            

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

        self.at_note_entry = ctk.CTkEntry(self.addtransaction, placeholder_text = "Add a note(Optional): " , font = ("Arial", 22), width = 420, height=50)
        self.at_note_entry.place(x = 10, y = 360)

        self.at_done_button = ctk.CTkButton(self.addtransaction, text = "Done", font = ("Arial",46), command = Done)
        self.at_done_button.place(x = 570, y = 400)

app = App()
app.mainloop()