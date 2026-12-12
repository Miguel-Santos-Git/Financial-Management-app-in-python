import customtkinter as ctk

from sqlalchemy import create_engine, String, Float, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

import math
import json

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

def get_list_by_json(json_name):
    with open(json_name, "r", encoding = "utf-8") as file:
        return json.load(file)

def update_list_in_json(json_name, list):
    with open(json_name, "w", encoding = "utf-8") as file:
        json.dump(list, file, indent = 4, ensure_ascii = False)

print(get_list_by_json("lists/sender.json"))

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

        self.sender_list = get_list_by_json("lists/sender.json")
        self.receiver_list = get_list_by_json("lists/receiver.json")

        self.overview = self.tabs.add("Overview")
        self.addtransaction = self.tabs.add("Add Transaction")
        self.options = self.tabs.add("Options")

        #Others:
        def error_mensage(error_text: str):
            print(error_text)

        def success_transaction(sender, receiver):
            if not sender in self.sender_list:
                self.sender_list.append(sender)
                update_list_in_json("lists/sender.json", self.sender_list)

                self.at_sender_comboBox.configure(values = self.sender_list)

            if not receiver in self.receiver_list:
                self.receiver_list.append(receiver)
                update_list_in_json("lists/receiver.json", self.receiver_list)

                self.at_receiver_comboBox.configure(values = self.receiver_list)

            print("sucess in transaction")
            changed_balance()

        def new_transactions_frame(object):
            base_frame = ctk.CTkFrame(self.ov_view_frame, height = 30, width = 700, fg_color="#3D67D9")
            base_frame.pack_propagate(False)
            base_frame.pack(pady = 5,padx = 5)

            self.ov_list_transactions.append(base_frame)

            receiver_label = ctk.CTkLabel(base_frame, text= f"Receiver: {object.receiver}", font = ("Arial", 22), height = 30, width = 50)
            receiver_label.pack(side = "left", padx = 10)

            sender_label = ctk.CTkLabel(base_frame, text= f"Sender: {object.sender}", font = ("Arial", 22), height = 30, width = 50)
            sender_label.pack(side = "left", padx = 10)

            v = f"{object.value:g}"
            value_label = ctk.CTkLabel(base_frame, text= f"Value: {v.replace(".", ",")}", font = ("Arial", 22), height = 30, width = 30)
            value_label.pack(side = "left", padx = 10)

            if object.note != " ":
                note_label = ctk.CTkLabel(base_frame, text= f"Note: {object.note}", font = ("Arial", 22), height = 30, width = 100)
                note_label.pack(side = "left", padx = 10)

        def changed_balance():
            for f in self.ov_list_transactions:
                f.destroy()

            value = 0

            totals = session.scalars(select(Trasactions)).all()
            for t in totals:
                if t.receiver == "Me":
                    value += t.value
                else:
                    value -= t.value

                new_transactions_frame(t)

            value = math.trunc(value * 100) / 100
            value = str(value)
            value = value.replace(".", ",")

            self.ov_balance_value_label.configure(text = value)


        # Overview content:

        self.ov_balance_text = ctk.CTkLabel(self.overview, text = "Balance:", font = ("Arial", 46))
        self.ov_balance_text.place(x = 10, y = 20)

        self.ov_balance_value_label = ctk.CTkLabel(self.overview, text = "0", font = ("Arial", 46))
        self.ov_balance_value_label.place(relx = .3, y = 20)
        

        self.ov_view_frame = ctk.CTkScrollableFrame(self.overview, height = 350, width = 700)
        self.ov_view_frame.place(x=10, y=100)
        
        self.ov_list_transactions = []

        changed_balance()

        # Add transaction content:

        def Done():
            sender = self.at_sender_comboBox.get()
            receiver = self.at_receiver_comboBox.get()
            value = self.at_value_entry.get()
            note = self.at_note_entry.get()

            value = value.replace(" ", "")
            value = value.replace(",", ".")

            if not sender or not receiver:
                error_mensage("The sender and receiver can't be none")
                return

            if sender == receiver:
                error_mensage("The sender can't be equal to receiver.")
                return

            if sender != "Me" and receiver != "Me":
                error_mensage("You can't register others transactions.")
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

        self.at_sender_comboBox = ctk.CTkComboBox(self.addtransaction, values = self.sender_list, width = 300, height = 50, font = ("Arial", 46))
        self.at_sender_comboBox.place(x = 230, y = 20)

        self.at_receiver_text = ctk.CTkLabel(self.addtransaction, text = "Receiver", font = ("Arial", 46))
        self.at_receiver_text.place(x = 10, y = 150)
        
        self.at_receiver_comboBox = ctk.CTkComboBox(self.addtransaction, values = self.receiver_list, width = 300, height = 50, font = ("Arial", 46))
        self.at_receiver_comboBox.place(x = 230, y = 150)

        self.at_value_entry = ctk.CTkEntry(self.addtransaction, placeholder_text = "Value", font = ("Arial", 42))
        self.at_value_entry.place(x = 570, y = 330)

        self.at_note_entry = ctk.CTkEntry(self.addtransaction, placeholder_text = "Add a note(Optional): " , font = ("Arial", 22), width = 420, height=50)
        self.at_note_entry.place(x = 10, y = 360)

        self.at_done_button = ctk.CTkButton(self.addtransaction, text = "Done", font = ("Arial",46), command = Done)
        self.at_done_button.place(x = 570, y = 400)

app = App()
app.mainloop()