import tkinter as tk
from tkinter import ttk, messagebox
import os
import sys
import ctypes

def is_admin():
    try: 
        return ctypes.windll.shell32.IsUserAnAdmin()
    except: 
        return False

class MasterLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("RS RotTracker - Master Control")
        self.root.geometry("350x420")
        self.root.configure(bg="#121212")
        
        # Header
        header = tk.Frame(root, bg="#1e1e1e", pady=20)
        header.pack(fill="x")
        tk.Label(header, text="ROT-TRACKER", fg="#00ffcc", bg="#1e1e1e", font=("Impact", 28)).pack()
        
        if not is_admin():
            tk.Label(root, text="⚠️ RUN AS ADMIN RECOMMENDED", fg="#ff4444", bg="#121212", font=("Arial", 8, "bold")).pack(pady=5)

        # Buttons Frame
        btn_frame = tk.Frame(root, bg="#121212")
        btn_frame.pack(expand=True)

        tk.Button(btn_frame, text="OPEN MANAGER", width=22, height=2, bg="#2c3e50", fg="white", 
                  font=("Arial", 10, "bold"), command=lambda: self.launch("manager.py")).pack(pady=15)

        tk.Button(btn_frame, text="LAUNCH OVERLAY", width=22, height=2, bg="#27ae60", fg="white", 
                  font=("Arial", 10, "bold"), command=lambda: self.launch("overlay.py")).pack(pady=15)

        # Status Label
        self.status_lbl = tk.Label(root, text="Waiting for input...", fg="gray", bg="#121212", font=("Arial", 8))
        self.status_lbl.pack(side="bottom", pady=10)

    def launch(self, filename):
        if os.path.exists(filename):
            try:
                # os.startfile tells Windows to handle the script launch
                os.startfile(filename)
                self.status_lbl.config(text=f"Started {filename}", fg="#00ffcc")
            except Exception as e:
                messagebox.showerror("Launch Error", f"Could not start {filename}\n{e}")
        else:
            messagebox.showerror("File Missing", f"Error: {filename} was not found in this folder!")

if __name__ == "__main__":
    root = tk.Tk()
    app = MasterLauncher(root)
    root.mainloop()