import datetime
import sqlite3
from tkcalendar import DateEntry
from tkinter import *
import tkinter.messagebox as mb
import tkinter.ttk as ttk
from tkinter import filedialog
import csv

# ------------------------- Database -------------------------
connector = sqlite3.connect("Expense Tracker.db")
connector.execute(
    'CREATE TABLE IF NOT EXISTS ExpenseTracker (ID INTEGER PRIMARY KEY AUTOINCREMENT, Date TEXT, Payee TEXT, Description TEXT, Amount REAL, ModeOfPayment TEXT)'
)
connector.commit()

# ------------------------- Expense Tracker Functions -------------------------
def list_all_expenses():
    table.delete(*table.get_children())
    all_data = connector.execute('SELECT * FROM ExpenseTracker')
    for values in all_data.fetchall():
        table.insert('', END, values=values)

def view_expense_details():
    if not table.selection():
        mb.showerror('No expense selected', 'Please select an expense from the table to view its details')
        return
    values = table.item(table.focus())['values']
    expenditure_date = datetime.datetime.strptime(values[1], '%Y-%m-%d').date()
    date.set_date(expenditure_date)
    payee.set(values[2])
    desc.set(values[3])
    amnt.set(values[4])
    MoP.set(values[5])

def clear_fields():
    today_date = datetime.datetime.now().date()
    desc.set('')
    payee.set('')
    amnt.set(0.0)
    MoP.set('Cash')
    date.set_date(today_date)
    table.selection_remove(*table.selection())

def remove_expense():
    if not table.selection():
        mb.showerror('No record selected!', 'Please select a record to delete!')
        return
    values_selected = table.item(table.focus())['values']
    if mb.askyesno('Are you sure?', f'Delete the record of {values_selected[2]}?'):
        connector.execute('DELETE FROM ExpenseTracker WHERE ID=?', (values_selected[0],))
        connector.commit()
        list_all_expenses()
        mb.showinfo('Record deleted', 'The record has been deleted successfully.')

def remove_all_expenses():
    if mb.askyesno('Are you sure?', 'Delete all expenses from the database?'):
        connector.execute('DELETE FROM ExpenseTracker')
        connector.commit()
        clear_fields()
        list_all_expenses()
        mb.showinfo('All Expenses deleted', 'All expenses were successfully deleted.')

def add_another_expense():
    if not date.get() or not payee.get() or not desc.get() or not amnt.get() or not MoP.get():
        mb.showerror('Fields empty!', "Please fill all the fields!")
    else:
        connector.execute(
            'INSERT INTO ExpenseTracker (Date, Payee, Description, Amount, ModeOfPayment) VALUES (?, ?, ?, ?, ?)',
            (date.get_date(), payee.get(), desc.get(), amnt.get(), MoP.get())
        )
        connector.commit()
        clear_fields()
        list_all_expenses()
        mb.showinfo('Expense added', 'The expense has been added successfully.')

def edit_expense():
    if not table.selection():
        mb.showerror('No expense selected!', 'Please select an expense to edit!')
        return
    values = table.item(table.focus())['values']
    view_expense_details()
    save_btn.place(x=10, y=450)
    save_btn.config(command=lambda: save_edit(values[0]))

def save_edit(expense_id):
    connector.execute('UPDATE ExpenseTracker SET Date=?, Payee=?, Description=?, Amount=?, ModeOfPayment=? WHERE ID=?',
                      (date.get_date(), payee.get(), desc.get(), amnt.get(), MoP.get(), expense_id))
    connector.commit()
    clear_fields()
    list_all_expenses()
    mb.showinfo('Updated', 'Expense updated successfully.')
    save_btn.place_forget()

def selected_expense_to_words():
    if not table.selection():
        mb.showerror('No expense selected!', 'Please select an expense to convert to words!')
        return
    values = table.item(table.focus())['values']
    message = f'You paid {values[4]} to {values[2]} for {values[3]} on {values[1]} via {values[5]}.'
    mb.showinfo('Expense in words', message)

def expense_to_words_before_adding():
    if not date.get() or not payee.get() or not desc.get() or not amnt.get() or not MoP.get():
        mb.showerror('Incomplete data', 'Fill all the fields first!')
        return
    message = f'You paid {amnt.get()} to {payee.get()} for {desc.get()} on {date.get_date()} via {MoP.get()}.'
    if mb.askyesno('Confirm Addition', f'{message}\n\nAdd this to the database?'):
        add_another_expense()

# ------------------------- Import/Export/Report Functions -------------------------
def export_expenses():
    file_path = filedialog.asksaveasfilename(defaultextension=".csv",
                                             filetypes=[("CSV files", "*.csv")])
    if file_path:
        with open(file_path, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['ID', 'Date', 'Payee', 'Description', 'Amount', 'ModeOfPayment'])
            all_data = connector.execute('SELECT * FROM ExpenseTracker')
            for row in all_data.fetchall():
                writer.writerow(row)
        mb.showinfo('Export Successful', f'All expenses exported to {file_path}')

def import_expenses():
    file_path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
    if file_path:
        with open(file_path, mode='r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                connector.execute(
                    'INSERT INTO ExpenseTracker (Date, Payee, Description, Amount, ModeOfPayment) VALUES (?, ?, ?, ?, ?)',
                    (row['Date'], row['Payee'], row['Description'], float(row['Amount']), row['ModeOfPayment'])
                )
            connector.commit()
        list_all_expenses()
        mb.showinfo('Import Successful', 'Expenses imported successfully.')

def generate_report():
    if mb.askyesno('Generate Report', 'Do you want to generate a report of all expenses?'):
        file_path = filedialog.asksaveasfilename(defaultextension=".csv",
                                                 filetypes=[("CSV files", "*.csv")])
        if file_path:
            with open(file_path, mode='w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(['ID', 'Date', 'Payee', 'Description', 'Amount', 'ModeOfPayment'])
                all_data = connector.execute('SELECT * FROM ExpenseTracker')
                for row in all_data.fetchall():
                    writer.writerow(row)
            mb.showinfo('Report Generated', f'Report successfully saved to:\n{file_path}')

# ------------------------- Main Expense Tracker GUI -------------------------
def open_main_window():
    global root, desc, amnt, payee, MoP, date, table, data_entry_frame, save_btn, btn_font

    root = Tk()
    root.title('PythonGeeks Expense Tracker')
    root.geometry('1200x550')
    root.resizable(0, 0)

    dataentery_frame_bg = '#87CEFA'
    buttons_frame_bg = '#4682B4'
    hlb_btn_bg = '#1E90FF'

    lbl_font = ('Georgia', 13)
    entry_font = 'Times 13 bold'
    btn_font = ('Gill Sans MT', 13)

    Label(root, text='EXPENSE TRACKER', font=('Noto Sans CJK TC', 15, 'bold'), bg=hlb_btn_bg, fg='white').pack(side=TOP, fill=X)

    # Variables
    desc = StringVar()
    amnt = DoubleVar()
    payee = StringVar()
    MoP = StringVar(value='Cash')

    # Frames
    data_entry_frame = Frame(root, bg=dataentery_frame_bg)
    data_entry_frame.place(x=0, y=30, relheight=0.95, relwidth=0.25)

    buttons_frame = Frame(root, bg=buttons_frame_bg)
    buttons_frame.place(relx=0.25, rely=0.05, relwidth=0.75, relheight=0.21)

    tree_frame = Frame(root)
    tree_frame.place(relx=0.25, rely=0.26, relwidth=0.75, relheight=0.74)

    # Data Entry Widgets
    Label(data_entry_frame, text='Date (M/DD/YY) :', font=lbl_font, bg=dataentery_frame_bg).place(x=10, y=50)
    date = DateEntry(data_entry_frame, date=datetime.datetime.now().date(), font=entry_font)
    date.place(x=160, y=50)

    Label(data_entry_frame, text='Payee:', font=lbl_font, bg=dataentery_frame_bg).place(x=10, y=230)
    Entry(data_entry_frame, font=entry_font, width=31, textvariable=payee).place(x=10, y=260)

    Label(data_entry_frame, text='Description:', font=lbl_font, bg=dataentery_frame_bg).place(x=10, y=100)
    Entry(data_entry_frame, font=entry_font, width=31, textvariable=desc).place(x=10, y=130)

    Label(data_entry_frame, text='Amount:', font=lbl_font, bg=dataentery_frame_bg).place(x=10, y=180)
    Entry(data_entry_frame, font=entry_font, width=14, textvariable=amnt).place(x=160, y=180)

    Label(data_entry_frame, text='Mode of Payment:', font=lbl_font, bg=dataentery_frame_bg).place(x=10, y=310)
    dd1 = OptionMenu(data_entry_frame, MoP, *['Cash', 'Cheque', 'Credit Card', 'Debit Card', 'Paytm', 'Google Pay', 'Razorpay'])
    dd1.place(x=160, y=305)
    dd1.configure(width=10, font=entry_font)

    Button(data_entry_frame, text='Add expense', command=add_another_expense, font=btn_font, width=30, bg=hlb_btn_bg, fg='white').place(x=10, y=395)
    Button(data_entry_frame, text='Convert to words before adding', command=expense_to_words_before_adding, font=btn_font, width=30, bg=hlb_btn_bg, fg='white').place(x=10,y=430)

    # Save Edit button (hidden by default)
    save_btn = Button(data_entry_frame, text='Save Edit', font=btn_font, width=30, bg=hlb_btn_bg, fg='white')
    save_btn.place_forget()

    # Buttons Frame
    # Buttons Frame
    Button(buttons_frame, text='Delete Expense', font=btn_font, width=25, bg=hlb_btn_bg, fg='white', command=remove_expense).place(x=10, y=5)
    Button(buttons_frame, text='Clear Fields', font=btn_font, width=25, bg=hlb_btn_bg, fg='white', command=clear_fields).place(x=220, y=5)
    Button(buttons_frame, text='Generate Report', font=btn_font, width=25, bg=hlb_btn_bg, fg='white', command=generate_report).place(x=430, y=5)  # Replaced Delete All Expenses
    Button(buttons_frame, text='View Selected Expense Details', font=btn_font, width=25, bg=hlb_btn_bg, fg='white', command=view_expense_details).place(x=10, y=65)
    Button(buttons_frame, text='Edit Selected Expense', font=btn_font, width=25, bg=hlb_btn_bg, fg='white', command=edit_expense).place(x=220, y=65)
    Button(buttons_frame, text='Convert Expense to sentence', font=btn_font, width=25, bg=hlb_btn_bg, fg='white', command=selected_expense_to_words).place(x=430, y=65)
    Button(buttons_frame, text='Export Expenses', font=btn_font, width=20, bg=hlb_btn_bg, fg='white', command=export_expenses).place(x=650, y=5)
    Button(buttons_frame, text='Import Expenses', font=btn_font, width=20, bg=hlb_btn_bg, fg='white', command=import_expenses).place(x=650, y=65)

        # Treeview
    global table
    table = ttk.Treeview(tree_frame, selectmode=BROWSE, columns=('ID', 'Date', 'Payee', 'Description', 'Amount', 'ModeOfPayment'))
    X_Scroller = Scrollbar(tree_frame, orient=HORIZONTAL, command=table.xview)
    Y_Scroller = Scrollbar(tree_frame, orient=VERTICAL, command=table.yview)
    table.configure(xscrollcommand=X_Scroller.set, yscrollcommand=Y_Scroller.set)
    X_Scroller.pack(side=BOTTOM, fill=X)
    Y_Scroller.pack(side=RIGHT, fill=Y)
    table.pack(fill=BOTH, expand=1)

    table.heading('ID', text='S No.', anchor=CENTER)
    table.heading('Date', text='Date', anchor=CENTER)
    table.heading('Payee', text='Payee', anchor=CENTER)
    table.heading('Description', text='Description', anchor=CENTER)
    table.heading('Amount', text='Amount', anchor=CENTER)
    table.heading('ModeOfPayment', text='Mode of Payment', anchor=CENTER)

    table.column('#0', width=0, stretch=NO)
    table.column('#1', width=50, stretch=NO)
    table.column('#2', width=95, stretch=NO)
    table.column('#3', width=150, stretch=NO)
    table.column('#4', width=325, stretch=NO)
    table.column('#5', width=135, stretch=NO)
    table.column('#6', width=125, stretch=NO)

    list_all_expenses()
    root.mainloop()

# ------------------------- Login Window -------------------------
def start_login():
    login_win = Tk()
    login_win.title("Login")
    login_win.resizable(0, 0)

    # Center window
    width = 400
    height = 300
    screen_width = login_win.winfo_screenwidth()
    screen_height = login_win.winfo_screenheight()
    x = (screen_width // 2) - (width // 2)
    y = (screen_height // 2) - (height // 2)
    login_win.geometry(f"{width}x{height}+{x}+{y}")

    # Blue background
    login_win.configure(bg="#1E90FF")  # Dodger Blue

    # Fonts
    lbl_font = ("Georgia", 16, "bold")
    entry_font = ("Times New Roman", 14)
    btn_font = ("Gill Sans MT", 14, "bold")

    Label(login_win, text="Expense Tracker Login", font=lbl_font, bg="#1E90FF", fg="white").pack(pady=20)
    Label(login_win, text="Username:", font=entry_font, bg="#1E90FF", fg="white").pack(pady=5)
    username_entry = Entry(login_win, font=entry_font, bg="white", fg="black")
    username_entry.pack(pady=5)
    Label(login_win, text="Password:", font=entry_font, bg="#1E90FF", fg="white").pack(pady=5)
    password_entry = Entry(login_win, font=entry_font, show="*", bg="white", fg="black")
    password_entry.pack(pady=5)

    def check_login():
        if username_entry.get() == "admin" and password_entry.get() == "1234":
            login_win.destroy()
            open_main_window()
        else:
            mb.showerror("Login Failed", "Incorrect username or password!")

    Button(login_win, text="Login", font=btn_font, bg="white", fg="#1E90FF", width=15, command=check_login).pack(pady=20)

    login_win.mainloop()

# ------------------------- Start Program -------------------------
start_login()
