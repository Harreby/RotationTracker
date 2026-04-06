import sys, json, os, ctypes
try:
    import tkinter as tk
    from tkinter import messagebox, ttk, simpledialog
    from PIL import Image, ImageTk
except ImportError:
    print("Error: Missing libraries. Run: pip install pillow")
    sys.exit()

# Windows API for "Ghost Alt" Fix
VK_CONTROL, VK_SHIFT, VK_MENU = 0x11, 0x10, 0x12
def is_key_pressed(vk):
    return (ctypes.windll.user32.GetKeyState(vk) & 0x8000) != 0

STYLE_CONFIG = {
    "Necro": "#8e44ad", "Melee": "#c0392b", "Range": "#27ae60",
    "Magic": "#2980b9", "Defence": "#7f8c8d", "Movement": "#f1c40f",
    "Gear": "#e67e22", "Other": "#2c3e50"
}

TYPE_COLORS = {"b": "#ffffff", "t": "#3498db", "u": "#f1c40f"}

class Manager:
    def __init__(self, root):
        self.root = root
        self.root.title("RS RotTracker - Master Suite")
        self.root.geometry("1300x900")
        self.root.configure(bg="#121212")
        
        self.ensure_folders()
        self.load_data()
        self.current_build_list = [] 
        self.style_frames = {}
        self.setup_ui()

    def clean_name(self, filename):
        name = filename.replace(".png", "").replace("_", " ")
        if len(name) > 2 and name[1] == " ": name = name[2:]
        return name.title()

    def ensure_folders(self):
        if not os.path.exists("icons"): os.makedirs("icons")
        for folder in STYLE_CONFIG.keys():
            path = os.path.join("icons", folder)
            if not os.path.exists(path): os.makedirs(path)
        for f in ["config.json", "presets.json"]:
            if not os.path.exists(f) or os.stat(f).st_size == 0:
                d = {"timer": 10, "binds": {}, "off_gcd": []} if f == "config.json" else {"Default": []}
                with open(f, 'w') as file: json.dump(d, file)

    def load_data(self):
        try:
            with open("config.json", 'r') as f: self.config = json.load(f)
            if "off_gcd" not in self.config: self.config["off_gcd"] = []
            if "binds" not in self.config: self.config["binds"] = {}
            with open("presets.json", 'r') as f: self.presets = json.load(f)
        except:
            self.config = {"timer": 10, "binds": {}, "off_gcd": []}
            self.presets = {"Default": []}

    def setup_ui(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TNotebook", background="#121212", borderwidth=0)
        style.configure("TNotebook.Tab", background="#333", foreground="white", padding=[10, 5])
        style.map("TNotebook.Tab", background=[("selected", "#2980b9")])

        self.main_tabs = ttk.Notebook(self.root)
        self.tab_binds = tk.Frame(self.main_tabs, bg="#121212")
        self.tab_builder = tk.Frame(self.main_tabs, bg="#121212")
        self.main_tabs.add(self.tab_binds, text="  KEYBINDS  ")
        self.main_tabs.add(self.tab_builder, text="  ROTATION BUILDER  ")
        self.main_tabs.pack(expand=True, fill="both")
        
        self.setup_binds_tab()
        self.setup_builder_tab()
        self.refresh_bind_list()

    def setup_binds_tab(self):
        top = tk.Frame(self.tab_binds, bg="#1e1e1e", pady=10); top.pack(fill="x")
        tk.Label(top, text="CLICK BOX & PRESS KEY | ESC TO CLEAR", fg="#00ffcc", bg="#1e1e1e", font=("Arial", 10, "bold")).pack()
        tk.Button(top, text="💾 SAVE ALL SETTINGS", bg="#27ae60", fg="white", font=("Arial", 10, "bold"), 
                  command=self.save_config, padx=20, borderwidth=0).pack(pady=5)

        self.bind_tabs = ttk.Notebook(self.tab_binds)
        for style_name in STYLE_CONFIG.keys():
            f = tk.Frame(self.bind_tabs, bg="#1a1a1a"); self.bind_tabs.add(f, text=style_name)
            canvas = tk.Canvas(f, bg="#1a1a1a", highlightthickness=0)
            sb = ttk.Scrollbar(f, orient="vertical", command=canvas.yview)
            sf = tk.Frame(canvas, bg="#1a1a1a")
            sf.bind("<Configure>", lambda e, c=canvas: c.configure(scrollregion=c.bbox("all")))
            canvas.create_window((0,0), window=sf, anchor="nw", width=1100)
            canvas.configure(yscrollcommand=sb.set)
            canvas.pack(side="left", fill="both", expand=True); sb.pack(side="right", fill="y")
            self.style_frames[style_name] = sf
        self.bind_tabs.pack(expand=True, fill="both", padx=10, pady=10)

    def refresh_bind_list(self):
        for style_name, color in STYLE_CONFIG.items():
            path = os.path.join("icons", style_name)
            if not os.path.exists(path): continue
            frame = self.style_frames[style_name]
            for widget in frame.winfo_children(): widget.destroy()
            for icon_file in sorted(os.listdir(path)):
                if not icon_file.endswith(".png"): continue
                row = tk.Frame(frame, bg="#222", pady=5); row.pack(fill="x", pady=2, padx=10)
                try:
                    img = Image.open(os.path.join(path, icon_file)).resize((32, 32))
                    photo = ImageTk.PhotoImage(img)
                    lbl = tk.Label(row, image=photo, bg="#222"); lbl.image = photo; lbl.pack(side="left", padx=10)
                except: tk.Label(row, text="[IMG]", bg="#222", fg="red").pack(side="left", padx=10)
                tk.Label(row, text=self.clean_name(icon_file), bg="#222", fg="white", width=25, anchor="w", font=("Arial", 10)).pack(side="left")
                var = tk.BooleanVar(value=icon_file in self.config.get("off_gcd", []))
                tk.Checkbutton(row, text="Off-GCD", variable=var, bg="#222", fg="#00ffcc", selectcolor="#121212",
                                command=lambda f=icon_file, v=var: self.toggle_gcd(f, v)).pack(side="left", padx=10)
                e = tk.Entry(row, width=18, bg="#333", fg=color, font=("Courier New", 11, "bold"), justify="center", insertbackground="white")
                e.insert(0, self.config.get("binds", {}).get(icon_file, "")); e.pack(side="right", padx=15)
                e.bind("<KeyPress>", lambda ev, f=icon_file: self.capture_key(ev, f))
                e.bind("<Alt_L>", lambda e: "break"); e.bind("<Alt_R>", lambda e: "break")

    def capture_key(self, event, filename):
        key = event.keysym.lower()
        if key == 'escape':
            event.widget.delete(0, tk.END); self.config["binds"][filename] = ""; return "break"
        if key in ['control_l', 'control_r', 'alt_l', 'alt_r', 'shift_l', 'shift_r']: return "break"
        combo = []
        if is_key_pressed(VK_CONTROL): combo.append("ctrl")
        if is_key_pressed(VK_SHIFT): combo.append("shift")
        if is_key_pressed(VK_MENU): combo.append("alt")
        combo.append(key)
        final_string = "+".join(combo)
        event.widget.delete(0, tk.END); event.widget.insert(0, final_string)
        self.config["binds"][filename] = final_string; event.widget.focus_set()
        return "break"

    def toggle_gcd(self, filename, var):
        if var.get():
            if filename not in self.config["off_gcd"]: self.config["off_gcd"].append(filename)
        else:
            if filename in self.config["off_gcd"]: self.config["off_gcd"].remove(filename)

    def save_config(self):
        with open("config.json", "w") as f: json.dump(self.config, f, indent=4)
        messagebox.showinfo("Success", "Settings Saved!")

    def setup_builder_tab(self):
        top_bar = tk.Frame(self.tab_builder, bg="#1e1e1e", pady=10); top_bar.pack(fill="x")
        
        self.preset_var = tk.StringVar(value="Select Preset...")
        self.preset_menu = ttk.Combobox(top_bar, textvariable=self.preset_var, state="readonly", width=30)
        self.update_preset_dropdown()
        self.preset_menu.pack(side="left", padx=15)
        self.preset_menu.bind("<<ComboboxSelected>>", self.on_preset_select)
        
        tk.Button(top_bar, text="💾 SAVE CURRENT PRESET", bg="#27ae60", fg="white", font=("Arial", 9, "bold"), command=self.save_preset).pack(side="left", padx=5)
        tk.Button(top_bar, text="🗑️ DELETE PRESET", bg="#c0392b", fg="white", font=("Arial", 9), command=self.delete_preset).pack(side="left", padx=5)
        tk.Button(top_bar, text="CLEAR BOARD", bg="#333", fg="white", command=self.clear_rot).pack(side="right", padx=15)
        
        paned = tk.PanedWindow(self.tab_builder, orient="horizontal", bg="#121212", sashwidth=4); paned.pack(fill="both", expand=True)
        
        # Gallery
        self.gal_container = tk.Frame(paned, bg="#1a1a1a"); paned.add(self.gal_container, width=480)
        self.gal_canvas = tk.Canvas(self.gal_container, bg="#1a1a1a", highlightthickness=0)
        self.gal_sb = ttk.Scrollbar(self.gal_container, orient="vertical", command=self.gal_canvas.yview)
        self.gal_inner = tk.Frame(self.gal_canvas, bg="#1a1a1a")
        self.gal_inner.bind("<Configure>", lambda e: self.gal_canvas.configure(scrollregion=self.gal_canvas.bbox("all")))
        self.gal_canvas.create_window((0,0), window=self.gal_inner, anchor="nw")
        self.gal_canvas.configure(yscrollcommand=self.gal_sb.set)
        
        self.gal_canvas.bind_all("<MouseWheel>", lambda e: self.gal_canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        self.gal_canvas.pack(side="left", fill="both", expand=True); self.gal_sb.pack(side="right", fill="y")
        
        # Rotation
        self.rot_container = tk.Frame(paned, bg="#0d0d0d"); paned.add(self.rot_container)
        self.rot_canvas = tk.Canvas(self.rot_container, bg="#0d0d0d", highlightthickness=0)
        self.rot_scrollbar = ttk.Scrollbar(self.rot_container, orient="vertical", command=self.rot_canvas.yview)
        self.rot_display = tk.Frame(self.rot_canvas, bg="#0d0d0d")
        self.rot_display.bind("<Configure>", lambda e: self.rot_canvas.configure(scrollregion=self.rot_canvas.bbox("all")))
        self.rot_canvas.create_window((0,0), window=self.rot_display, anchor="nw")
        self.rot_canvas.configure(yscrollcommand=self.rot_scrollbar.set)
        self.rot_canvas.pack(side="left", fill="both", expand=True); self.rot_scrollbar.pack(side="right", fill="y")
        
        self.refresh_gallery()

    def update_preset_dropdown(self):
        vals = ["+ New Preset"] + sorted([k for k in self.presets.keys() if k != "Default"])
        self.preset_menu['values'] = vals

    def on_preset_select(self, event):
        choice = self.preset_var.get()
        if choice == "+ New Preset":
            new_name = simpledialog.askstring("New Preset", "Enter name for the new preset:")
            if new_name:
                new_name = new_name.strip()
                self.presets[new_name] = []
                self.update_preset_dropdown()
                self.preset_var.set(new_name)
                self.current_build_list = []
                self.render_rotation()
            else:
                self.preset_var.set("Select Preset...")
        else:
            self.load_preset_by_name(choice)

    def load_preset_by_name(self, name):
        if name in self.presets:
            raw_data = self.presets[name]
            # Repair legacy flat lists to nested lists
            if raw_data and not isinstance(raw_data[0], list):
                self.current_build_list = [[item] for item in raw_data]
            else:
                self.current_build_list = [list(group) for group in raw_data]
            self.render_rotation()

    def save_preset(self):
        current_name = self.preset_var.get()
        if current_name in ["Select Preset...", "+ New Preset"]:
            messagebox.showwarning("Warning", "Please select or create a preset first!")
            return
        
        self.presets[current_name] = self.current_build_list
        with open("presets.json", "w") as f:
            json.dump(self.presets, f, indent=4)
        messagebox.showinfo("Saved", f"Preset '{current_name}' updated successfully!")

    def delete_preset(self):
        current_name = self.preset_var.get()
        if current_name in ["Select Preset...", "+ New Preset"]: return
        if messagebox.askyesno("Delete", f"Are you sure you want to delete '{current_name}'?"):
            del self.presets[current_name]
            with open("presets.json", "w") as f: json.dump(self.presets, f, indent=4)
            self.update_preset_dropdown()
            self.preset_var.set("Select Preset...")
            self.current_build_list = []
            self.render_rotation()

    def refresh_gallery(self):
        for widget in self.gal_inner.winfo_children(): widget.destroy()
        r, c = 0, 0
        for style_name in STYLE_CONFIG.keys():
            tk.Label(self.gal_inner, text=f"--- {style_name.upper()} ---", fg="#555", bg="#1a1a1a", font=("Arial", 9, "bold")).grid(row=r, column=0, columnspan=7, pady=(10, 5))
            r += 1; c = 0
            path = os.path.join("icons", style_name)
            if not os.path.exists(path): continue
            for icon_file in sorted(os.listdir(path)):
                if icon_file.endswith(".png"):
                    img = Image.open(os.path.join(path, icon_file)).resize((48, 48))
                    photo = ImageTk.PhotoImage(img)
                    prefix = icon_file[0].lower() if len(icon_file) > 2 and icon_file[1] == "_" else ""
                    btn = tk.Button(self.gal_inner, image=photo, bg="#222", borderwidth=2, highlightbackground=TYPE_COLORS.get(prefix, "#333"), relief="flat",
                                    command=lambda f=icon_file: self.add_to_rot(f))
                    btn.image = photo; btn.grid(row=r, column=c, padx=3, pady=3); c += 1
                    if c > 6: c = 0; r += 1
            r += 1

    def add_to_rot(self, filename):
        if filename in self.config.get("off_gcd", []) and self.current_build_list:
            self.current_build_list[-1].append(filename)
        else:
            self.current_build_list.append([filename])
        self.render_rotation()

    def render_rotation(self):
        for widget in self.rot_display.winfo_children(): widget.destroy()
        r, c = 0, 0
        max_per_row = 6
        for i, icon_group in enumerate(self.current_build_list):
            slot_frame = tk.Frame(self.rot_display, bg="#0d0d0d")
            slot_frame.grid(row=r, column=c*2, padx=5, pady=10)
            for j, icon in enumerate(icon_group):
                prefix = icon[0].lower() if len(icon) > 2 and icon[1] == "_" else ""
                f = tk.Frame(slot_frame, bg=TYPE_COLORS.get(prefix, "#1e1e1e"), bd=2, relief="solid")
                f.pack(pady=1)
                p = next((os.path.join("icons", s, icon) for s in STYLE_CONFIG if os.path.exists(os.path.join("icons", s, icon))), "")
                if p:
                    img = Image.open(p).resize((55, 55))
                    photo = ImageTk.PhotoImage(img)
                    tk.Label(f, image=photo, bg="#121212").image = photo
                    tk.Label(f, image=photo, bg="#121212").pack()
                if j == len(icon_group) - 1:
                    ctrl = tk.Frame(slot_frame, bg="#0d0d0d")
                    ctrl.pack(fill="x")
                    if i > 0: tk.Button(ctrl, text="<", bg="#34495e", fg="white", font=("Arial", 6), command=lambda idx=i: self.move_item(idx, -1)).pack(side="left", fill="x", expand=True)
                    tk.Button(ctrl, text="×", bg="#c0392b", fg="white", font=("Arial", 6), command=lambda idx=i: self.remove_icon(idx)).pack(side="left", fill="x", expand=True)
                    if i < len(self.current_build_list) - 1: tk.Button(ctrl, text=">", bg="#34495e", fg="white", font=("Arial", 6), command=lambda idx=i: self.move_item(idx, 1)).pack(side="left", fill="x", expand=True)
            if i < len(self.current_build_list) - 1 and (i + 1) % max_per_row != 0:
                tk.Label(self.rot_display, text="➔", fg="#444", bg="#0d0d0d", font=("Arial", 16)).grid(row=r, column=(c*2)+1, padx=2)
            c += 1
            if c >= max_per_row: c = 0; r += 1

    def move_item(self, index, direction):
        new_index = index + direction
        self.current_build_list[index], self.current_build_list[new_index] = self.current_build_list[new_index], self.current_build_list[index]
        self.render_rotation()

    def remove_icon(self, index):
        self.current_build_list.pop(index); self.render_rotation()

    def clear_rot(self):
        self.current_build_list = []; self.render_rotation()

if __name__ == "__main__":
    root = tk.Tk(); app = Manager(root); root.mainloop()