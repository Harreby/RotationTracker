import sys, json, os, time
try:
    import tkinter as tk
    from tkinter import ttk
    from PIL import Image, ImageTk
    from pynput import keyboard
except ImportError:
    print("Error: Missing libraries. Run: pip install pillow pynput")
    sys.exit()

class Overlay:
    def __init__(self, root):
        self.root = root
        self.root.attributes("-topmost", True)
        self.root.overrideredirect(True) 
        self.root.configure(bg="black")

        self.presets = {}
        self.config = {"binds": {}}
        self.rotation = []
        self.index = 0
        self.last_press_time = 0
        self.cooldown_duration = 1.8 
        self.mods = {'ctrl': False, 'shift': False, 'alt': False}
        
        self.preset_var = tk.StringVar(value="Select...")
        self.image_cache = [] 

        self.load_data()

        # UI Layout
        self.top_bar = tk.Frame(self.root, bg="#1a1a1a")
        self.top_bar.pack(fill="x")
        
        self.selector = ttk.Combobox(self.top_bar, textvariable=self.preset_var, state="readonly", width=15)
        self.refresh_preset_list()
        self.selector.pack(side="left", padx=5, pady=2)
        self.selector.bind("<<ComboboxSelected>>", self.change_preset)

        tk.Button(self.top_bar, text="X", bg="#c0392b", fg="white", bd=0, 
                  command=self.root.destroy, font=("Arial", 7, "bold"), padx=8).pack(side="right")

        # HEIGHT INCREASED TO 220: Plenty of room for 4+ stacked abilities
        self.canvas = tk.Canvas(self.root, bg="black", highlightthickness=0, width=380, height=220)
        self.canvas.pack()
        
        for widget in [self.top_bar, self.canvas]:
            widget.bind("<Button-1>", self.start_drag)
            widget.bind("<B1-Motion>", self.do_drag)

        self.render_icons()
        
        self.listener = keyboard.Listener(on_press=self.on_press, on_release=self.on_release)
        self.listener.start()

        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.root.geometry(f"+{int(sw/2 - 190)}+{int(sh - 350)}")

    def load_data(self):
        try:
            if os.path.exists("presets.json"):
                with open("presets.json", "r") as f: self.presets = json.load(f)
            if os.path.exists("config.json"):
                with open("config.json", "r") as f: self.config = json.load(f)
        except: pass
        target = self.config.get("last_preset")
        if target and target in self.presets:
            self.preset_var.set(target)
            self.set_rotation(target)

    def set_rotation(self, name):
        raw_data = self.presets.get(name, []) if name else []
        self.rotation = [item if isinstance(item, list) else [item] for item in raw_data]
        self.index = 0

    def refresh_preset_list(self):
        self.selector['values'] = sorted([k for k in self.presets.keys() if k != "+ New Preset"])

    def get_clean_key(self, key):
        """Maps physical keys including ½, ¨, and ´ directly to bypass OS buffering."""
        if hasattr(key, 'vk'):
            # VK mapping for European/Nordic Special Keys
            if key.vk in [220, 192]: return "½" # The key left of '1'
            if key.vk == 222: return "¨"
            if key.vk == 186: return "´"
            
            if 48 <= key.vk <= 57: return chr(key.vk)
            if 65 <= key.vk <= 90: return chr(key.vk).lower()
            if 96 <= key.vk <= 105: return str(key.vk - 96)
            if 112 <= key.vk <= 123: return f"f{key.vk - 111}"
            
        k_str = str(key).replace("Key.", "").replace("'", "").lower()
        if "ctrl" in k_str: return "ctrl"
        if "shift" in k_str: return "shift"
        if "alt" in k_str: return "alt"
        return k_str

    def on_press(self, key):
        k = self.get_clean_key(key)
        if k == 'ctrl': self.mods['ctrl'] = True
        if k == 'shift': self.mods['shift'] = True
        if k == 'alt': self.mods['alt'] = True

        if not self.rotation: return
        now = time.time()
        if now - self.last_press_time < self.cooldown_duration: return

        active = []
        if self.mods['ctrl']: active.append('ctrl')
        if self.mods['shift']: active.append('shift')
        if self.mods['alt']: active.append('alt')
        if k not in ['ctrl', 'shift', 'alt']: active.append(k)
        
        current_press = "+".join(active)
        current_group = self.rotation[self.index]
        binds = self.config.get("binds", {})
        
        for abil in current_group:
            if binds.get(abil, "").lower() == current_press:
                self.last_press_time = now
                self.index = (self.index + 1) % len(self.rotation)
                self.root.after(0, self.render_icons)
                break

    def on_release(self, key):
        k = self.get_clean_key(key)
        if k == 'ctrl': self.mods['ctrl'] = False
        if k == 'shift': self.mods['shift'] = False
        if k == 'alt': self.mods['alt'] = False

    def render_icons(self):
        self.canvas.delete("all")
        self.image_cache = []
        if not self.rotation: return
        visible = [self.rotation[(self.index + i) % len(self.rotation)] for i in range(3)]
        x_offset = 20
        binds = self.config.get("binds", {})
        
        for i, group in enumerate(visible):
            # y_base at 200 allows a massive amount of room for vertical stacking
            y_base, size = 200, (75 if i == 0 else 55)
            for icon_name in reversed(group):
                for root, _, files in os.walk("icons"):
                    if icon_name in files:
                        img = Image.open(os.path.join(root, icon_name)).convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
                        photo = ImageTk.PhotoImage(img)
                        self.image_cache.append(photo)
                        self.canvas.create_image(x_offset + size//2, y_base - (size//2), image=photo)
                        kb = binds.get(icon_name, "").upper()
                        if kb:
                            self.canvas.create_text(x_offset + size//2, y_base + 12, text=kb, fill="#f1c40f", font=("Arial", 9, "bold"))
                        y_base -= (size + 5)
                        break
            x_offset += size + 40
            if i < 2: self.canvas.create_text(x_offset - 20, 120, text="➔", fill="#333", font=("Arial", 18, "bold"))

    def change_preset(self, event):
        self.set_rotation(self.preset_var.get())
        self.render_icons()
        self.config["last_preset"] = self.preset_var.get()
        with open("config.json", "w") as f: json.dump(self.config, f, indent=4)

    def start_drag(self, event): self.offset_x, self.offset_y = event.x, event.y
    def do_drag(self, event):
        x, y = self.root.winfo_x() + (event.x - self.offset_x), self.root.winfo_y() + (event.y - self.offset_y)
        self.root.geometry(f"+{x}+{y}")

if __name__ == "__main__":
    root = tk.Tk(); app = Overlay(root); root.mainloop()