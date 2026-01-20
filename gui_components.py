"""
gui_components.py - Backend and UI Logic with Advanced Animations
Hacker-themed GUI Components with Matrix Effects
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import subprocess
import webbrowser
import json
import os
import threading
import random
import time

class AppManager:
    CONFIG_FILE = "launcher_config.json"
    
    def __init__(self):
        self.config = self.load_config()
        
    def load_config(self):
        if os.path.exists(self.CONFIG_FILE):
            try:
                with open(self.CONFIG_FILE, "r") as f:
                    data = json.load(f)
                    # Ensure all keys exist
                    for key in ["exe_apps", "store_apps", "urls", "launch_count"]:
                        if key not in data:
                            data[key] = [] if key != "launch_count" else 0
                    return data
            except:
                return self.default_config()
        return self.default_config()
    
    def default_config(self):
        return {"exe_apps": [], "store_apps": [], "urls": [], "launch_count": 0}
    
    def save_config(self):
        try:
            with open(self.CONFIG_FILE, "w") as f:
                json.dump(self.config, f, indent=4)
            return True
        except Exception as e:
            messagebox.showerror("⚠ SYSTEM ERROR", f"Save failed: {e}")
            return False

    def get_system_apps(self):
        """Scans Windows for installed apps (Store + Win32) using PowerShell."""
        apps = []
        try:
            # Get-StartApps retrieves names and AppIDs for both Store apps and Shortcuts
            cmd = "powershell -Command \"Get-StartApps | ConvertTo-Json\""
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, 
                                     startupinfo=startupinfo, shell=True)
            out, err = process.communicate()
            
            if out:
                data = json.loads(out)
                # Handle single result vs list result
                if isinstance(data, dict): data = [data]
                
                for item in data:
                    apps.append({
                        "name": item["Name"],
                        "id": item["AppID"],
                        "type": "system"
                    })
        except Exception as e:
            print(f"Scanning error: {e}")
        
        # Sort alphabetically
        return sorted(apps, key=lambda x: x['name'].lower())

    def launch_all(self):
        launched = 0
        errors = []
        
        # Launch Custom EXEs
        for app in self.config.get("exe_apps", []):
            try:
                subprocess.Popen(app["path"])
                launched += 1
            except Exception as e: errors.append(f"EXE {app['name']}: {e}")
        
        # Launch Store/System Apps
        for app in self.config.get("store_apps", []):
            try:
                subprocess.Popen(f'explorer shell:AppsFolder\\{app["id"]}', shell=True)
                launched += 1
            except Exception as e: errors.append(f"Store {app['name']}: {e}")
            
        # Launch URLs
        for url_data in self.config.get("urls", []):
            try:
                webbrowser.open(url_data["url"])
                launched += 1
            except Exception as e: errors.append(f"URL {url_data['name']}: {e}")
            
        self.config["launch_count"] = self.config.get("launch_count", 0) + 1
        self.save_config()
        return launched, errors

class AppLauncherGUI:
    def __init__(self, root, colors, app_manager):
        self.root = root
        self.colors = colors
        self.app_manager = app_manager
        
        # UI Lists
        self.listbox_map = {}
        
        # Animation states
        self.matrix_chars = ['0', '1', 'ア', 'イ', 'ウ', 'エ', 'オ', 'カ', 'キ', '▓', '▒', '░']
        self.scanning = False
        
        # Main Layout
        self.setup_layout()
        self.create_ui()
        self.load_data()
        
        # Start animations
        self.start_animations()

    def setup_layout(self):
        self.container = tk.Frame(self.root, bg=self.colors['bg_dark'])
        self.container.pack(fill='both', expand=True)
        
        # Search Bar Area with animated border
        search_frame = tk.Frame(self.container, bg=self.colors['bg_dark'], pady=12)
        search_frame.pack(fill='x', padx=20)
        
        # Animated search icon
        self.search_icon_label = tk.Label(search_frame, text="⚡", bg=self.colors['bg_dark'], 
                fg=self.colors['accent'], font=("Consolas", 14, "bold"))
        self.search_icon_label.pack(side='left', padx=(0,5))
        
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self.filter_lists)
        self.search_entry = tk.Entry(search_frame, textvariable=self.search_var, 
                                     bg=self.colors['bg_light'], 
                                     fg=self.colors['accent'], 
                                     insertbackground=self.colors['accent'], 
                                     bd=2, 
                                     relief='flat',
                                     font=("Consolas", 11))
        self.search_entry.pack(side='left', fill='x', expand=True, padx=10, ipady=6)
        self.search_entry.configure(highlightthickness=1, highlightbackground=self.colors['accent'], 
                                    highlightcolor=self.colors['glow'])
        
        # Scrollable Content
        self.canvas = tk.Canvas(self.container, bg=self.colors['bg_dark'], highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.container, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=self.colors['bg_dark'])
        
        self.scrollable_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas_frame = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        # Style the scrollbar
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Vertical.TScrollbar", 
                       background=self.colors['bg_medium'],
                       troughcolor=self.colors['bg_dark'],
                       bordercolor=self.colors['bg_dark'],
                       arrowcolor=self.colors['accent'])

    def adjust_layout(self, width, height):
        self.canvas.itemconfig(self.canvas_frame, width=width)

    def create_ui(self):
        # Animated header with matrix rain effect
        header_frame = tk.Frame(self.scrollable_frame, bg=self.colors['bg_dark'])
        header_frame.pack(pady=(15, 5))
        
        # Matrix rain decoration (top)
        self.matrix_top = tk.Label(header_frame, text="◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤", 
                font=("Consolas", 10), bg=self.colors['bg_dark'], 
                fg=self.colors['cyber_blue'])
        self.matrix_top.pack()
        
        # Main title with glitch effect
        self.title_label = tk.Label(header_frame, text="⟨⟨ CYBER LAUNCHER ⟩⟩", 
                font=("Consolas", 26, "bold"), bg=self.colors['bg_dark'], 
                fg=self.colors['accent'])
        self.title_label.pack(pady=2)
        
        # Subtitle with typing effect
        self.subtitle_label = tk.Label(header_frame, text="[ SYSTEM ACCESS GRANTED ]", 
                font=("Consolas", 9), bg=self.colors['bg_dark'], 
                fg=self.colors['text_secondary'])
        self.subtitle_label.pack()
        
        # Matrix rain decoration (bottom)
        self.matrix_bottom = tk.Label(header_frame, text="◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤", 
                font=("Consolas", 10), bg=self.colors['bg_dark'], 
                fg=self.colors['cyber_blue'])
        self.matrix_bottom.pack()
        
        # Animated scanning line
        self.scan_line = tk.Label(header_frame, text="", 
                                 font=("Consolas", 8), bg=self.colors['bg_dark'], 
                                 fg=self.colors['accent'])
        self.scan_line.pack()
        
        # Stats with animated display
        stats_frame = tk.Frame(self.scrollable_frame, bg=self.colors['bg_medium'], 
                              bd=1, relief='solid', highlightbackground=self.colors['accent'], 
                              highlightthickness=1)
        stats_frame.pack(pady=(10, 15), padx=50, fill='x')
        
        self.stats_label = tk.Label(stats_frame, text="", bg=self.colors['bg_medium'], 
                                    fg=self.colors['warning'], font=("Consolas", 10, "bold"))
        self.stats_label.pack(pady=8)

        # Launch Button with pulse animation
        launch_frame = tk.Frame(self.scrollable_frame, bg=self.colors['bg_dark'])
        launch_frame.pack(pady=10, fill='x', padx=50)
        
        self.launch_btn = tk.Button(launch_frame, text="▶ EXECUTE LAUNCH SEQUENCE ◀", 
                  bg=self.colors['bg_light'], 
                  activebackground=self.colors['success'], 
                  activeforeground=self.colors['bg_dark'],
                  fg=self.colors['accent'], 
                  font=("Consolas", 12, "bold"), 
                  bd=2, 
                  relief='raised',
                  padx=20, 
                  pady=12,
                  cursor="hand2",
                  command=self.launch)
        self.launch_btn.pack(fill='x')
        self.launch_btn.configure(highlightthickness=2, highlightbackground=self.colors['accent'])

        # Lists with animated borders
        self.exe_list = self.create_section("[ EXECUTABLE MODULES ]", "exe", "▣")
        self.store_list = self.create_section("[ SYSTEM APPLICATIONS ]", "store", "⬢")
        self.url_list = self.create_section("[ NETWORK RESOURCES ]", "url", "⚡")
        
    def create_section(self, title, type_key, icon):
        # Outer frame with animated border
        outer_frame = tk.Frame(self.scrollable_frame, bg=self.colors['accent'], bd=0)
        outer_frame.pack(fill='x', padx=20, pady=8)
        
        frame = tk.Frame(outer_frame, bg=self.colors['bg_medium'], bd=0)
        frame.pack(fill='x', padx=1, pady=1)
        
        # Header with animated icon
        header = tk.Frame(frame, bg=self.colors['bg_light'], bd=0)
        header.pack(fill='x')
        
        header_label = tk.Label(header, text=f"{icon} {title}", bg=self.colors['bg_light'], 
                fg=self.colors['accent'], font=("Consolas", 10, "bold"), 
                anchor='w', padx=10, pady=8)
        header_label.pack(fill='x')
        
        # Store header label for animation
        if type_key == "exe":
            self.exe_header = header_label
        elif type_key == "store":
            self.store_header = header_label
        else:
            self.url_header = header_label
        
        # Listbox with Scrollbar
        lb_frame = tk.Frame(frame, bg=self.colors['bg_medium'])
        lb_frame.pack(fill='x', padx=8, pady=8)
        
        lb = tk.Listbox(lb_frame, bg=self.colors['bg_dark'], 
                       fg=self.colors['text_secondary'], 
                       bd=0, 
                       height=4, 
                       selectbackground=self.colors['accent'], 
                       selectforeground=self.colors['bg_dark'],
                       font=("Consolas", 10),
                       highlightthickness=1,
                       highlightbackground=self.colors['border'],
                       highlightcolor=self.colors['glow'])
        lb.pack(side='left', fill='both', expand=True)
        
        sb = ttk.Scrollbar(lb_frame, orient='vertical', command=lb.yview)
        sb.pack(side='right', fill='y')
        lb.config(yscrollcommand=sb.set)
        
        # Right Click Menu with hacker theme
        context_menu = tk.Menu(self.root, tearoff=0, 
                              bg=self.colors['bg_light'], 
                              fg=self.colors['accent'],
                              activebackground=self.colors['danger'],
                              activeforeground='white',
                              font=("Consolas", 9))
        context_menu.add_command(label="✖ DELETE TARGET", 
                                command=lambda: self.delete_item(lb, type_key))
        lb.bind("<Button-3>", lambda event: self.show_context_menu(event, context_menu, lb))

        # Buttons with hover effects
        btn_f = tk.Frame(frame, bg=self.colors['bg_medium'])
        btn_f.pack(fill='x', pady=(0, 8), padx=8)
        
        if type_key == "store":
            btn = tk.Button(btn_f, text="⊕ SCAN SYSTEM", 
                          bg=self.colors['bg_dark'], 
                          fg=self.colors['cyber_blue'], 
                          activebackground=self.colors['accent'],
                          activeforeground=self.colors['bg_dark'],
                          bd=1, 
                          relief='solid',
                          font=("Consolas", 9, "bold"),
                          padx=12, 
                          pady=4,
                          cursor="hand2",
                          command=self.open_system_app_picker)
            btn.pack(side='left')
            self.bind_hover_effect(btn)
        elif type_key == "exe":
            btn = tk.Button(btn_f, text="⊕ ADD MODULE", 
                          bg=self.colors['bg_dark'], 
                          fg=self.colors['cyber_blue'], 
                          activebackground=self.colors['accent'],
                          activeforeground=self.colors['bg_dark'],
                          bd=1, 
                          relief='solid',
                          font=("Consolas", 9, "bold"),
                          padx=12, 
                          pady=4,
                          cursor="hand2",
                          command=self.add_exe)
            btn.pack(side='left')
            self.bind_hover_effect(btn)
        else:
            btn = tk.Button(btn_f, text="⊕ ADD LINK", 
                          bg=self.colors['bg_dark'], 
                          fg=self.colors['cyber_blue'], 
                          activebackground=self.colors['accent'],
                          activeforeground=self.colors['bg_dark'],
                          bd=1, 
                          relief='solid',
                          font=("Consolas", 9, "bold"),
                          padx=12, 
                          pady=4,
                          cursor="hand2",
                          command=self.add_url)
            btn.pack(side='left')
            self.bind_hover_effect(btn)

        self.listbox_map[type_key] = lb
        return lb
    
    def bind_hover_effect(self, button):
        """Add glow effect on hover"""
        def on_enter(e):
            button['fg'] = self.colors['glow']
        def on_leave(e):
            button['fg'] = self.colors['cyber_blue']
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)

    def start_animations(self):
        """Start all background animations"""
        self.animate_search_icon()
        self.animate_matrix_borders()
        self.animate_scan_line()
        self.pulse_launch_button()
        self.glitch_title()
        self.animate_section_headers()
    
    def animate_search_icon(self):
        """Rotating search icon animation"""
        icons = ['⚡', '⚡', '⚡', '◈']
        current = [0]
        
        def rotate():
            self.search_icon_label.config(text=icons[current[0] % len(icons)])
            current[0] += 1
            self.root.after(1000, rotate)
        
        rotate()
    
    def animate_matrix_borders(self):
        """Animate the matrix border decorations"""
        patterns = [
            "◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤",
            "◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢",
            "◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤",
        ]
        current = [0]
        
        def update():
            pattern = patterns[current[0] % len(patterns)]
            self.matrix_top.config(text=pattern)
            self.matrix_bottom.config(text=pattern[::-1])
            current[0] += 1
            self.root.after(2000, update)
        
        update()
    
    def animate_scan_line(self):
        """Animated scanning line effect"""
        scan_patterns = [
            "▓▓▓▓▓▓▓░░░░░░░░░░░░░░░░",
            "░░▓▓▓▓▓▓▓░░░░░░░░░░░░░░",
            "░░░░▓▓▓▓▓▓▓░░░░░░░░░░░░",
            "░░░░░░▓▓▓▓▓▓▓░░░░░░░░░░",
            "░░░░░░░░▓▓▓▓▓▓▓░░░░░░░░",
            "░░░░░░░░░░▓▓▓▓▓▓▓░░░░░░",
            "░░░░░░░░░░░░▓▓▓▓▓▓▓░░░░",
            "░░░░░░░░░░░░░░▓▓▓▓▓▓▓░░",
            "░░░░░░░░░░░░░░░░▓▓▓▓▓▓▓",
        ]
        current = [0]
        
        def scan():
            self.scan_line.config(text=scan_patterns[current[0] % len(scan_patterns)])
            current[0] += 1
            self.root.after(100, scan)
        
        scan()
    
    def pulse_launch_button(self):
        """Pulsing glow effect on launch button"""
        colors = [self.colors['bg_light'], self.colors['bg_medium'], self.colors['bg_light']]
        current = [0]
        
        def pulse():
            if not self.scanning:  # Don't pulse during launch
                self.launch_btn.config(bg=colors[current[0] % len(colors)])
                current[0] += 1
            self.root.after(800, pulse)
        
        pulse()
    
    def glitch_title(self):
        """Random glitch effect on title"""
        normal_title = "⟨⟨ CYBER LAUNCHER ⟩⟩"
        glitch_titles = [
            "⟨⟨ CYB3R L4UNCH3R ⟩⟩",
            "⟨⟨ ▓▓▓▓▓ LAUNCHER ⟩⟩",
            "⟨⟨ CYBER ▓▓▓▓▓▓▓ ⟩⟩",
            normal_title
        ]
        
        def glitch():
            if random.random() < 0.1:  # 10% chance
                glitch_text = random.choice(glitch_titles)
                self.title_label.config(text=glitch_text)
                self.root.after(100, lambda: self.title_label.config(text=normal_title))
            self.root.after(3000, glitch)
        
        glitch()
    
    def animate_section_headers(self):
        """Pulse effect on section icons"""
        icons = {
            'exe': ['▣', '▢', '▣'],
            'store': ['⬢', '⬡', '⬢'],
            'url': ['⚡', '◈', '⚡']
        }
        current = [0]
        
        def pulse_icons():
            idx = current[0] % 3
            self.exe_header.config(text=f"{icons['exe'][idx]} [ EXECUTABLE MODULES ]")
            self.store_header.config(text=f"{icons['store'][idx]} [ SYSTEM APPLICATIONS ]")
            self.url_header.config(text=f"{icons['url'][idx]} [ NETWORK RESOURCES ]")
            current[0] += 1
            self.root.after(1500, pulse_icons)
        
        pulse_icons()

    def show_context_menu(self, event, menu, listbox):
        try:
            listbox.selection_clear(0, tk.END)
            listbox.selection_set(listbox.nearest(event.y))
            listbox.activate(listbox.nearest(event.y))
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def delete_item(self, listbox, type_key):
        selection = listbox.curselection()
        if not selection: return
        index = selection[0]
        
        item_name = listbox.get(index).replace("▸ ", "")
        
        key_map = {"exe": "exe_apps", "store": "store_apps", "url": "urls"}
        config_list = self.app_manager.config[key_map[type_key]]
        
        for i, item in enumerate(config_list):
            if item['name'] == item_name:
                del config_list[i]
                break
                
        self.app_manager.save_config()
        self.load_data()

    def open_system_app_picker(self):
        picker = tk.Toplevel(self.root)
        picker.title("◉ SYSTEM SCANNER")
        picker.geometry("550x650")
        picker.configure(bg=self.colors['bg_dark'])
        
        # Animated header
        header_frame = tk.Frame(picker, bg=self.colors['bg_dark'])
        header_frame.pack(pady=10)
        
        tk.Label(header_frame, text="◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤", 
                fg=self.colors['cyber_blue'], bg=self.colors['bg_dark'], 
                font=("Consolas", 10)).pack()
        
        tk.Label(header_frame, text="[ SCANNING SYSTEM APPLICATIONS ]", 
                fg=self.colors['accent'], bg=self.colors['bg_dark'], 
                font=("Consolas", 12, "bold")).pack(pady=5)
        
        tk.Label(header_frame, text="◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤", 
                fg=self.colors['cyber_blue'], bg=self.colors['bg_dark'], 
                font=("Consolas", 10)).pack()
        
        scan_status = tk.Label(picker, text="⟳ Initializing scan...", 
                              fg=self.colors['warning'], bg=self.colors['bg_dark'],
                              font=("Consolas", 9))
        scan_status.pack(pady=5)
        
        # Animated progress
        progress_label = tk.Label(picker, text="", fg=self.colors['accent'], 
                                 bg=self.colors['bg_dark'], font=("Consolas", 8))
        progress_label.pack()
        
        # Search for picker
        search_frame = tk.Frame(picker, bg=self.colors['bg_dark'])
        search_frame.pack(fill='x', padx=15, pady=8)
        
        tk.Label(search_frame, text="⚡ FILTER:", bg=self.colors['bg_dark'], 
                fg=self.colors['text_secondary'], font=("Consolas", 9)).pack(side='left')
        
        entry = tk.Entry(search_frame, bg=self.colors['bg_light'], 
                        fg=self.colors['accent'], insertbackground=self.colors['accent'],
                        font=("Consolas", 10), bd=1, relief='solid')
        entry.pack(side='left', fill='x', expand=True, padx=8, ipady=4)
        
        # Listbox
        lb_frame = tk.Frame(picker, bg=self.colors['bg_dark'])
        lb_frame.pack(fill='both', expand=True, padx=15, pady=5)
        
        lb = tk.Listbox(lb_frame, bg=self.colors['bg_dark'], fg=self.colors['text_secondary'], 
                       selectbackground=self.colors['accent'], 
                       selectforeground=self.colors['bg_dark'],
                       font=("Consolas", 10), bd=1, relief='solid',
                       highlightthickness=1, highlightbackground=self.colors['accent'])
        lb.pack(side='left', fill='both', expand=True)
        
        sb = ttk.Scrollbar(lb_frame, orient='vertical', command=lb.yview)
        sb.pack(side='right', fill='y')
        lb.config(yscrollcommand=sb.set)
        
        all_apps = []
        
        def animate_progress():
            patterns = ["⣾", "⣽", "⣻", "⢿", "⡿", "⣟", "⣯", "⣷"]
            idx = [0]
            def update():
                if not all_apps:
                    progress_label.config(text=f"{patterns[idx[0] % len(patterns)]} Scanning...")
                    idx[0] += 1
                    picker.after(100, update)
            update()

        def load_apps():
            nonlocal all_apps
            animate_progress()
            scan_status.config(text="⟳ Scanning system...")
            all_apps = self.app_manager.get_system_apps()
            scan_status.config(text=f"✓ Found {len(all_apps)} applications")
            progress_label.config(text="")
            update_list()
        
        def update_list(*args):
            search = entry.get().lower()
            lb.delete(0, tk.END)
            for app in all_apps:
                if search in app['name'].lower():
                    lb.insert(tk.END, f"▸ {app['name']}")

        entry.bind("<KeyRelease>", update_list)
        
        def add_selected():
            sel = lb.curselection()
            if not sel: return
            name = lb.get(sel[0]).replace("▸ ", "")
            app_data = next((a for a in all_apps if a['name'] == name), None)
            if app_data:
                self.app_manager.config["store_apps"].append(app_data)
                self.app_manager.save_config()
                self.load_data()
                picker.destroy()

        btn = tk.Button(picker, text="⊕ ADD SELECTED", bg=self.colors['success'], 
                       fg=self.colors['bg_dark'], font=("Consolas", 10, "bold"),
                       bd=0, padx=20, pady=8, cursor="hand2", command=add_selected)
        btn.pack(pady=15)
        
        threading.Thread(target=load_apps, daemon=True).start()

    def add_exe(self):
        path = filedialog.askopenfilename(title="Select Executable", 
                                         filetypes=[("Executables", "*.exe")])
        if path:
            name = simpledialog.askstring("Module Name", "Enter module identifier:", 
                                         initialvalue=os.path.basename(path))
            if name: 
                self.app_manager.config["exe_apps"].append({"path": path, "name": name})
                self.app_manager.save_config()
                self.load_data()

    def add_url(self):
        url = simpledialog.askstring("Network Resource", "Enter URL:", 
                                     initialvalue="https://")
        if url:
            name = simpledialog.askstring("Resource Name", "Enter identifier:")
            if name:
                self.app_manager.config["urls"].append({"url": url, "name": name})
                self.app_manager.save_config()
                self.load_data()

    def load_data(self):
        self.populate_list(self.exe_list, self.app_manager.config["exe_apps"])
        self.populate_list(self.store_list, self.app_manager.config["store_apps"])
        self.populate_list(self.url_list, self.app_manager.config["urls"])
        
        count = self.app_manager.config.get("launch_count", 0)
        total_items = (len(self.app_manager.config["exe_apps"]) + 
                      len(self.app_manager.config["store_apps"]) + 
                      len(self.app_manager.config["urls"]))
        self.stats_label.config(text=f"⟨ LAUNCH COUNT: {count} | MODULES LOADED: {total_items} ⟩")
        
        self.filter_lists()

    def populate_list(self, listbox, data):
        listbox.delete(0, tk.END)
        for item in data:
            listbox.insert(tk.END, f"▸ {item['name']}")

    def filter_lists(self, *args):
        query = self.search_var.get().lower()
        
        def filter_lb(lb, data_key):
            lb.delete(0, tk.END)
            source = self.app_manager.config.get(data_key, [])
            for item in source:
                if query in item['name'].lower():
                    lb.insert(tk.END, f"▸ {item['name']}")
        
        filter_lb(self.exe_list, "exe_apps")
        filter_lb(self.store_list, "store_apps")
        filter_lb(self.url_list, "urls")

    def launch(self):
        self.scanning = True
        
        # Multi-stage launch animation
        stages = [
            ("⟳ INITIALIZING...", self.colors['warning'], 300),
            ("⟳ DECRYPTING MODULES...", self.colors['cyber_blue'], 400),
            ("⟳ ESTABLISHING CONNECTIONS...", self.colors['cyber_purple'], 400),
            ("⟳ EXECUTING SEQUENCE...", self.colors['accent'], 500),
        ]
        
        def animate_stage(index=0):
            if index < len(stages):
                text, color, delay = stages[index]
                self.launch_btn.config(text=text, bg=self.colors['bg_dark'], fg=color)
                self.root.after(delay, lambda: animate_stage(index + 1))
            else:
                execute_launch()
        
        def execute_launch():
            c, err = self.app_manager.launch_all()
            
            # Success animation
            self.launch_btn.config(text="✓ LAUNCH COMPLETE", bg=self.colors['success'], 
                                  fg=self.colors['bg_dark'])
            
            self.root.after(1000, lambda: self.launch_btn.config(
                text="▶ EXECUTE LAUNCH SEQUENCE ◀", 
                bg=self.colors['bg_light'],
                fg=self.colors['accent']))
            
            self.scanning = False
            
            if err:
                messagebox.showwarning("⚠ PARTIAL SUCCESS", 
                                      f"Launched {c} modules.\n\n[ ERRORS DETECTED ]\n" + "\n".join(err))
            else:
                messagebox.showinfo("✓ LAUNCH SUCCESS", 
                                   f"Successfully executed {c} modules.")
            self.load_data()
        
        animate_stage()