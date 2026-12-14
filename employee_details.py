import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import mysql.connector

DB_CONFIG = {"host": "localhost", "user": "root", "password": "", "database": "employeedb"}

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

class EmployeeManager:
    def __init__(self):
        self.create_database_and_table()

    def create_database_and_table(self):
        conn = mysql.connector.connect(host=DB_CONFIG['host'], user=DB_CONFIG['user'], password=DB_CONFIG['password'])
        cur = conn.cursor()
        cur.execute("CREATE DATABASE IF NOT EXISTS employeedb")
        cur.execute("USE employeedb")
        cur.execute("""CREATE TABLE IF NOT EXISTS employees (
            emp_id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL, dob DATE NOT NULL, doj DATE NOT NULL,
            gender VARCHAR(30) NOT NULL, mobile VARCHAR(15) NOT NULL,
            designation VARCHAR(80) NOT NULL, adress TEXT NOT NULL
        )""")
        conn.commit(); cur.close(); conn.close()

    def _window(self, master, title, size):
        win = tk.Toplevel(master); win.title(title); win.geometry(size); win.resizable(False, False)
        win.transient(master); win.grab_set()
        tk.Label(win, text=title, font=("Arial", 19, "bold"), bg="#183a5a", fg="white", pady=12).pack(fill="x")
        return win

    def adding_new_emp(self, master):
        win = self._window(master, "Add New Employee", "520x610")
        fields = ["Name", "Date of Birth (YYYY-MM-DD)", "Date of Joining (YYYY-MM-DD)", "Gender", "Mobile Number", "Designation", "Address"]
        entries = {}
        frame = tk.Frame(win, padx=18, pady=15); frame.pack(fill="both", expand=True)
        for i, field in enumerate(fields):
            tk.Label(frame, text=field, font=("Arial", 10, "bold")).grid(row=i, column=0, sticky="w", pady=9)
            if field == "Address":
                w = tk.Text(frame, width=28, height=4); w.grid(row=i, column=1, pady=5)
            else:
                default = date.today().isoformat() if field == "Date of Joining (YYYY-MM-DD)" else ("2000-01-01" if field == "Date of Birth (YYYY-MM-DD)" else "")
                w = tk.Entry(frame, width=31); w.grid(row=i, column=1, pady=5); w.insert(0, default)
            entries[field] = w
        def save():
            vals = {k: (v.get("1.0", "end").strip() if k == "Address" else v.get().strip()) for k,v in entries.items()}
            if any(not x for x in vals.values()):
                messagebox.showerror("Input Error", "Please fill all fields.", parent=win); return
            if not vals['Mobile Number'].isdigit() or len(vals['Mobile Number']) != 10:
                messagebox.showerror("Input Error", "Mobile number must contain exactly 10 digits.", parent=win); return
            try:
                dob = date.fromisoformat(vals['Date of Birth (YYYY-MM-DD)'])
                doj = date.fromisoformat(vals['Date of Joining (YYYY-MM-DD)'])
                if dob >= doj or doj > date.today(): raise ValueError
            except ValueError:
                messagebox.showerror("Date Error", "Enter valid dates. DOB must be before joining date, and joining date cannot be in the future.", parent=win); return
            conn = get_connection(); cur = conn.cursor()
            cur.execute("INSERT INTO employees(name,dob,doj,gender,mobile,designation,adress) VALUES(%s,%s,%s,%s,%s,%s,%s)",
                (vals['Name'], dob, doj, vals['Gender'], vals['Mobile Number'], vals['Designation'], vals['Address']))
            conn.commit(); new_id = cur.lastrowid; cur.close(); conn.close()
            messagebox.showinfo("Saved", f"Employee saved successfully. Employee ID: {new_id}", parent=win); win.destroy()
        tk.Button(win, text="Save Employee", command=save, bg="green", fg="white", font=("Arial", 12, "bold")).pack(pady=12)

    def searching_employee(self, master):
        win = self._window(master, "Search Employee", "520x480")
        self._search_window(win, allow_delete=False)

    def deleting_employee(self, master):
        win = self._window(master, "Delete Employee", "520x480")
        self._search_window(win, allow_delete=True)

    def _search_window(self, win, allow_delete):
        top = tk.Frame(win, padx=15, pady=12); top.pack(fill="x")
        tk.Label(top, text="Employee ID:").pack(side="left")
        emp_id = tk.Entry(top, width=15); emp_id.pack(side="left", padx=8)
        output = tk.Text(win, width=58, height=15); output.pack(padx=15, pady=8)
        def fetch():
            value = emp_id.get().strip()
            if not value.isdigit():
                messagebox.showerror("Input Error", "Enter a valid numeric Employee ID.", parent=win); return
            conn = get_connection(); cur = conn.cursor()
            cur.execute("SELECT emp_id,name,dob,doj,gender,mobile,designation,adress FROM employees WHERE emp_id=%s", (value,))
            row = cur.fetchone(); cur.close(); conn.close()
            output.delete("1.0", "end")
            if row:
                labels = ["Employee ID", "Name", "Date of Birth", "Date of Joining", "Gender", "Mobile", "Designation", "Address"]
                output.insert("end", "\n".join(f"{a}: {b}" for a,b in zip(labels,row)))
            else: output.insert("end", "Employee not found.")
        def delete():
            value = emp_id.get().strip()
            if not value.isdigit():
                messagebox.showerror("Input Error", "Enter a valid numeric Employee ID.", parent=win); return
            if not messagebox.askyesno("Confirm", f"Delete employee {value}? Salary record will also be deleted.", parent=win): return
            conn = get_connection(); cur = conn.cursor()
            cur.execute("DELETE FROM salary WHERE emp_id=%s", (value,))
            cur.execute("DELETE FROM employees WHERE emp_id=%s", (value,))
            count = cur.rowcount; conn.commit(); cur.close(); conn.close()
            if count: messagebox.showinfo("Deleted", "Employee record deleted.", parent=win); output.delete("1.0", "end")
            else: messagebox.showerror("Not Found", "Employee ID not found.", parent=win)
        tk.Button(top, text="Show", command=fetch).pack(side="left", padx=5)
        if allow_delete: tk.Button(top, text="Delete", command=delete, bg="#b3261e", fg="white").pack(side="left", padx=5)
        tk.Button(top, text="Close", command=win.destroy).pack(side="right")

    def update_employee(self, master):
        win = self._window(master, "Update Employee", "520x600")
        frame = tk.Frame(win, padx=18, pady=12); frame.pack(fill="both", expand=True)
        tk.Label(frame, text="Employee ID").grid(row=0,column=0,sticky="w",pady=6)
        id_entry=tk.Entry(frame); id_entry.grid(row=0,column=1)
        labels=["Name","DOB (YYYY-MM-DD)","DOJ (YYYY-MM-DD)","Gender","Mobile","Designation","Address"]
        entries={}
        for i,label in enumerate(labels,1):
            tk.Label(frame,text=label).grid(row=i,column=0,sticky="w",pady=6)
            w=tk.Text(frame,width=27,height=3) if label=="Address" else tk.Entry(frame,width=30)
            w.grid(row=i,column=1,pady=4); entries[label]=w
        def load():
            v=id_entry.get().strip()
            if not v.isdigit(): messagebox.showerror("Error","Enter a valid Employee ID",parent=win); return
            conn=get_connection(); cur=conn.cursor(); cur.execute("SELECT name,dob,doj,gender,mobile,designation,adress FROM employees WHERE emp_id=%s",(v,)); row=cur.fetchone(); cur.close(); conn.close()
            if not row: messagebox.showerror("Not Found","Employee not found",parent=win); return
            for label,value in zip(labels,row):
                w=entries[label]
                if label=="Address": w.delete("1.0","end"); w.insert("1.0",str(value))
                else: w.delete(0,"end"); w.insert(0,str(value))
        def save():
            v=id_entry.get().strip()
            if not v.isdigit(): messagebox.showerror("Error","Enter a valid Employee ID",parent=win); return
            data=[(entries[k].get("1.0","end").strip() if k=="Address" else entries[k].get().strip()) for k in labels]
            if not all(data): messagebox.showerror("Error","Fill all fields",parent=win); return
            try:
                dob=date.fromisoformat(data[1]); doj=date.fromisoformat(data[2])
                if dob>=doj or not data[4].isdigit() or len(data[4])!=10: raise ValueError
            except ValueError: messagebox.showerror("Error","Check dates and 10-digit mobile number",parent=win); return
            conn=get_connection(); cur=conn.cursor(); cur.execute("UPDATE employees SET name=%s,dob=%s,doj=%s,gender=%s,mobile=%s,designation=%s,adress=%s WHERE emp_id=%s",(*data,v)); changed=cur.rowcount; conn.commit(); cur.close(); conn.close()
            messagebox.showinfo("Updated","Employee updated successfully" if changed else "No changes made",parent=win); win.destroy()
        tk.Button(frame,text="Load Details",command=load).grid(row=0,column=2,padx=5)
        tk.Button(win,text="Save Changes",command=save,bg="green",fg="white").pack(pady=10)

    def view_all_employees(self, master):
        win=self._window(master,"All Employees","1000x550")
        cols=("ID","Name","DOB","DOJ","Gender","Mobile","Designation","Address")
        tree=ttk.Treeview(win,columns=cols,show="headings")
        for c in cols: tree.heading(c,text=c); tree.column(c,width=115 if c!="Address" else 180)
        tree.pack(fill="both",expand=True,padx=10,pady=10)
        conn=get_connection(); cur=conn.cursor(); cur.execute("SELECT emp_id,name,dob,doj,gender,mobile,designation,adress FROM employees ORDER BY emp_id")
        for row in cur.fetchall(): tree.insert("","end",values=row)
        cur.close(); conn.close()
