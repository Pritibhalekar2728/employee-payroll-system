import tkinter as tk
from tkinter import messagebox
import mysql.connector
from employee_details import get_connection

class EmployeeSalary:
    def __init__(self):
        self.create_database_and_table()

    def create_database_and_table(self):
        conn=get_connection(); cur=conn.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS salary (
            emp_id INT PRIMARY KEY, basic DECIMAL(12,2) DEFAULT 0,
            hra DECIMAL(12,2) DEFAULT 0, allowances DECIMAL(12,2) DEFAULT 0,
            overtime DECIMAL(12,2) DEFAULT 0, pf DECIMAL(12,2) DEFAULT 0,
            tax DECIMAL(12,2) DEFAULT 0, deductions DECIMAL(12,2) DEFAULT 0,
            gross DECIMAL(12,2) DEFAULT 0, net DECIMAL(12,2) DEFAULT 0,
            FOREIGN KEY(emp_id) REFERENCES employees(emp_id) ON DELETE CASCADE
        )""")
        conn.commit(); cur.close(); conn.close()

    def update_salary_form(self, master):
        win=tk.Toplevel(master); win.title("Calculate / Update Salary"); win.geometry("850x590"); win.resizable(False,False); win.transient(master); win.grab_set()
        tk.Label(win,text="Calculate / Update Salary",font=("Arial",20,"bold"),bg="#183a5a",fg="white",pady=12).pack(fill="x")
        left=tk.Frame(win,padx=15,pady=15); left.place(x=15,y=75,width=390,height=470)
        right=tk.Frame(win,padx=15,pady=15); right.place(x=420,y=75,width=410,height=470)
        tk.Label(left,text="Employee ID").grid(row=0,column=0,sticky="w")
        emp_id=tk.Entry(left); emp_id.grid(row=0,column=1,pady=5)
        info=tk.Text(left,width=42,height=20); info.grid(row=1,column=0,columnspan=2,pady=10)
        names=["Basic","HRA","Allowances","Overtime","PF","Tax","Deductions","Gross","Net"]
        vars={n:tk.StringVar(value="0") for n in names}
        for i,n in enumerate(names):
            tk.Label(right,text=n+":",font=("Arial",10,"bold")).grid(row=i,column=0,sticky="w",pady=8)
            ent=tk.Entry(right,textvariable=vars[n],width=22,state=("readonly" if n in ("Gross","Net") else "normal"))
            ent.grid(row=i,column=1,pady=8)
            if n not in ("Gross","Net"): ent.bind("<KeyRelease>",lambda e: calculate())
        def calculate():
            try:
                nums={n:float(vars[n].get() or 0) for n in names[:7]}
                if any(v<0 for v in nums.values()): raise ValueError
                gross=sum(nums[n] for n in ("Basic","HRA","Allowances","Overtime"))
                net=gross-sum(nums[n] for n in ("PF","Tax","Deductions"))
                vars["Gross"].set(f"{gross:.2f}"); vars["Net"].set(f"{net:.2f}")
            except ValueError:
                vars["Gross"].set("0.00"); vars["Net"].set("0.00")
        def load(event=None):
            v=emp_id.get().strip()
            if not v.isdigit(): messagebox.showerror("Error","Enter a numeric Employee ID",parent=win); return
            conn=get_connection(); cur=conn.cursor(); cur.execute("SELECT emp_id,name,dob,doj,gender,mobile,designation,adress FROM employees WHERE emp_id=%s",(v,)); emp=cur.fetchone()
            info.delete("1.0","end")
            if not emp: info.insert("end","Employee not found"); cur.close(); conn.close(); return
            info.insert("end", "\n".join(f"{k}: {x}" for k,x in zip(["ID","Name","DOB","DOJ","Gender","Mobile","Designation","Address"],emp)))
            cur.execute("SELECT basic,hra,allowances,overtime,pf,tax,deductions,gross,net FROM salary WHERE emp_id=%s",(v,)); sal=cur.fetchone()
            for n,x in zip(names,sal or (0,)*9): vars[n].set(str(x))
            cur.close(); conn.close()
        def save():
            v=emp_id.get().strip()
            if not v.isdigit(): messagebox.showerror("Error","Enter a valid Employee ID",parent=win); return
            try:
                calculate(); values=[float(vars[n].get()) for n in names]
                if any(x<0 for x in values): raise ValueError
                conn=get_connection(); cur=conn.cursor()
                cur.execute("SELECT emp_id FROM employees WHERE emp_id=%s",(v,))
                if not cur.fetchone(): cur.close(); conn.close(); messagebox.showerror("Error","Employee ID does not exist",parent=win); return
                cur.execute("""INSERT INTO salary(emp_id,basic,hra,allowances,overtime,pf,tax,deductions,gross,net)
                    VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    ON DUPLICATE KEY UPDATE basic=VALUES(basic),hra=VALUES(hra),allowances=VALUES(allowances),
                    overtime=VALUES(overtime),pf=VALUES(pf),tax=VALUES(tax),deductions=VALUES(deductions),gross=VALUES(gross),net=VALUES(net)""",(v,*values))
                conn.commit(); cur.close(); conn.close(); messagebox.showinfo("Saved","Salary record saved successfully",parent=win)
            except (ValueError, mysql.connector.Error) as e: messagebox.showerror("Error",f"Enter valid non-negative numeric salary values.\n{e}",parent=win)
        emp_id.bind("<Return>",load)
        tk.Button(left,text="Load Employee",command=load).grid(row=0,column=2,padx=5)
        tk.Button(right,text="Calculate",command=calculate).grid(row=10,column=0,pady=18)
        tk.Button(right,text="Save Salary",command=save,bg="green",fg="white").grid(row=10,column=1,pady=18)
