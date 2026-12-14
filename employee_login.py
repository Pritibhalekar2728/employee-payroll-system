import tkinter as tk
from tkinter import messagebox
import mysql.connector
from employee_details import DB_CONFIG
from employee_dashboard import EmployeeDashboard


def create_login_table():
    conn=mysql.connector.connect(host=DB_CONFIG['host'],user=DB_CONFIG['user'],password=DB_CONFIG['password'])
    cur=conn.cursor(); cur.execute("CREATE DATABASE IF NOT EXISTS employeedb"); cur.execute("USE employeedb")
    cur.execute("CREATE TABLE IF NOT EXISTS users(username VARCHAR(100) PRIMARY KEY,password VARCHAR(255) NOT NULL)")
    cur.execute("SELECT username FROM users WHERE username='admin'")
    if cur.fetchone() is None: cur.execute("INSERT INTO users(username,password) VALUES(%s,%s)",("admin","admin123"))
    conn.commit(); cur.close(); conn.close()


def user_login():
    root=tk.Tk(); root.title("Employee Login"); root.geometry("420x420"); root.resizable(False,False); root.configure(bg="#073a4b")
    tk.Label(root,text="EMPLOYEE PAYROLL SYSTEM",font=("Arial",17,"bold"),bg="#073a4b",fg="white").pack(pady=35)
    tk.Label(root,text="Username",bg="#073a4b",fg="white",font=("Arial",11)).pack()
    username=tk.Entry(root,font=("Arial",13),width=28); username.pack(pady=8,ipady=5)
    tk.Label(root,text="Password",bg="#073a4b",fg="white",font=("Arial",11)).pack()
    password=tk.Entry(root,font=("Arial",13),width=28,show="*"); password.pack(pady=8,ipady=5)
    def login():
        u=username.get().strip(); p=password.get()
        if not u or not p: messagebox.showerror("Login Error","Enter username and password",parent=root); return
        try:
            conn=mysql.connector.connect(**DB_CONFIG); cur=conn.cursor()
            cur.execute("SELECT username FROM users WHERE username=%s AND password=%s",(u,p)); result=cur.fetchone()
            cur.close(); conn.close()
            if result:
                messagebox.showinfo("Login","Login successful",parent=root); root.withdraw(); EmployeeDashboard(root)
            else: messagebox.showerror("Login Failed","Incorrect username or password",parent=root)
        except mysql.connector.Error as e: messagebox.showerror("Database Error",str(e),parent=root)
    tk.Button(root,text="Login",command=login,font=("Arial",13,"bold"),bg="#8799ea",fg="white",width=25).pack(pady=25)
    tk.Label(root,text="Default login: admin / admin123",bg="#073a4b",fg="#cde7ef").pack()
    try: create_login_table()
    except mysql.connector.Error as e: messagebox.showerror("Database Error",f"Could not connect to MySQL.\n{e}",parent=root)
    root.mainloop()

if __name__ == "__main__":
    user_login()
