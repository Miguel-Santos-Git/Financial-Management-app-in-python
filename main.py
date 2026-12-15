import customtkinter as ctk

from sqlalchemy import create_engine, String, Float, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

import math, json

class Base(DeclarativeBase):
    pass

class Trasactions(Base):
    __tablename__ = "trasactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    value: Mapped[float] = mapped_column(Float)
    note: Mapped[String | None] = mapped_column(String(31), nullable = True)
    receiver: Mapped[String] = mapped_column(String(31))
    sender: Mapped[String] = mapped_column(String(31))

engine = create_engine("sqlite:///financial.db")
Base.metadata.create_all(engine)

def add_transaction(receiver, sender, value, note):
    with Session(engine) as session:
        new_transaction = Trasactions(receiver = receiver, sender = sender, value = value, note = note)

        session.add(new_transaction)
        session.commit()

def get_list_by_json(json_name):
    with open(json_name, "r", encoding = "utf-8") as file:
        return json.load(file)

def update_list_in_json(json_name, element):
    list = get_list_by_json(json_name)
    list.append(element)

    with open(json_name, "w", encoding = "utf-8") as file:
        json.dump(list, file, indent = 4, ensure_ascii = False)

# main ctk
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Financial Management APP")
        self.geometry("800x550")

        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(padx=20, pady=20, expand=True, fill = "both")

        self.overview = self.tabs.add("Overview")
        self.addtransaction = self.tabs.add("Add Transaction")
        self.options = self.tabs.add("Options")

        self.ov_list_transactions = []

        #Others:
        def sucess_mensage(sucess_text: str):
            print(sucess_text)

        def error_mensage(error_text: str):
            print(error_text)

        def success_transaction(sender, receiver):
            if not sender in get_list_by_json("lists/sender.json"):
                update_list_in_json("lists/sender.json", sender)
                self.at_sender_comboBox.configure(values = get_list_by_json("lists/sender.json"))

            if not receiver in get_list_by_json("lists/receiver.json"):
                update_list_in_json("lists/receiver.json", receiver)
                self.at_receiver_comboBox.configure(values = get_list_by_json("lists/receiver.json"))

            changed_balance()
            sucess_mensage("The transaction as a sucess!")

        # Overview content:

        self.ov_balance_text = ctk.CTkLabel(self.overview, text = "Balance:", font = ("Arial", 46))
        self.ov_balance_text.place(x = 10, y = 20)

        self.ov_balance_value_label = ctk.CTkLabel(self.overview, text = "0", font = ("Arial", 46))
        self.ov_balance_value_label.place(relx = .3, y = 20)
        

        self.ov_view_frame = ctk.CTkScrollableFrame(self.overview, height = 350, width = 700)
        self.ov_view_frame.place(x=10, y=100)

        def changed_balance():
            for f in self.ov_list_transactions: f.destroy()

            value = 0

            for object in Session(engine).scalars(select(Trasactions)).all():
                if object.receiver == "Me":
                    value += object.value
                else:
                    value -= object.value
                            
                base_frame = ctk.CTkFrame(self.ov_view_frame, height = 30, width = 700, fg_color="#3D67D9")
                base_frame.pack_propagate(False)
                base_frame.pack(pady = 5,padx = 5)
                
                self.ov_list_transactions.append(base_frame)
                
                receiver_label = ctk.CTkLabel(base_frame, text= f"Receiver: {object.receiver}", font = ("Arial", 22), height = 30, width = 50)
                receiver_label.pack(side = "left", padx = 10)
                
                sender_label = ctk.CTkLabel(base_frame, text= f"Sender: {object.sender}", font = ("Arial", 22), height = 30, width = 50)
                sender_label.pack(side = "left", padx = 10)
                
                value_label = ctk.CTkLabel(base_frame, text= f"Value: {f"{object.value:g}".replace(".", ",")}", font = ("Arial", 22), height = 30, width = 30)
                value_label.pack(side = "left", padx = 10)
                
                if not object.note == "":
                    note_label = ctk.CTkLabel(base_frame, text= f"Note: {object.note}", font = ("Arial", 22), height = 30, width = 100)
                    note_label.pack(side = "left", padx = 10)
                        
        
            value = math.trunc(value * 100) / 100
            value = f"{value:g}"
            value = value.replace(".", ",")
        
            self.ov_balance_value_label.configure(text = value)
        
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
                error_mensage("You can't register transactions for other people.")
                return

            try:
                value = float(value)
                if not value > 0:
                    error_mensage("The value needs is positive and bigger than zero.")
                    return
                
            except ValueError:
                error_mensage("The value needs is a number.")
                return
            
            add_transaction(receiver = receiver, sender = sender, value = value, note = note)
            success_transaction(sender, receiver)
            

        self.at_serder_text = ctk.CTkLabel(self.addtransaction, text = "Sender", font = ("Arial", 46))
        self.at_serder_text.place(x = 10, y = 20)

        self.at_sender_comboBox = ctk.CTkComboBox(self.addtransaction, values = get_list_by_json("lists/sender.json"), width = 300, height = 50, font = ("Arial", 46))
        self.at_sender_comboBox.place(x = 230, y = 20)

        self.at_receiver_text = ctk.CTkLabel(self.addtransaction, text = "Receiver", font = ("Arial", 46))
        self.at_receiver_text.place(x = 10, y = 150)
        
        self.at_receiver_comboBox = ctk.CTkComboBox(self.addtransaction, values = get_list_by_json("lists/receiver.json"), width = 300, height = 50, font = ("Arial", 46))
        self.at_receiver_comboBox.place(x = 230, y = 150)

        self.at_value_entry = ctk.CTkEntry(self.addtransaction, placeholder_text = "Value", font = ("Arial", 42))
        self.at_value_entry.place(x = 570, y = 330)

        self.at_note_entry = ctk.CTkEntry(self.addtransaction, placeholder_text = "Add a note(Optional): " , font = ("Arial", 22), width = 420, height=50)
        self.at_note_entry.place(x = 10, y = 360)

        self.at_done_button = ctk.CTkButton(self.addtransaction, text = "Done", font = ("Arial",46), command = Done)
        self.at_done_button.place(x = 570, y = 400)

        # Options configs
            

App().mainloop()