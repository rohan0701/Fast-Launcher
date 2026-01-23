"""
launcher.py - Main Entry Point
Hacker-themed Application Launcher with Advanced Effects
"""
import tkinter as tk
from gui_components import AppLauncherGUI, AppManager
import random

class AppLauncher:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("◉ CYBER LAUNCHER v2.1 ◉")
        self.root.geometry("700x850")
        self.root.minsize(600, 650)
        
        # Hacker/Cyberpunk Theme Colors
        self.colors = {
            'bg_dark': '#0a0e1a',        # Deep space black
            'bg_medium': '#141821',      # Dark navy
            'bg_light': '#1a1f2e',       # Lighter navy
            'accent': '#00ff41',         # Matrix green
            'accent_hover': '#00cc33',   # Darker matrix green
            'success': '#00ff88',        # Cyan-green
            'danger': '#ff0055',         # Hot pink/red
            'text_primary': '#00ff41',   # Matrix green
            'text_secondary': '#4aff88', # Light green
            'border': '#00ff41',         # Matrix green
            'glow': '#0dff00',           # Bright neon green
            'warning': '#ffaa00',        # Orange
            'cyber_blue': '#00d4ff',     # Neon blue
            'cyber_purple': '#aa00ff'    # Neon purple
        }
        
        self.root.configure(bg=self.colors['bg_dark'])
        
        # Initialize Logic and UI
        self.app_manager = AppManager()
        self.gui = AppLauncherGUI(self.root, self.colors, self.app_manager)
        
        # Responsive Layout Binding
        self.root.bind('<Configure>', self.on_resize)
        
        # Advanced hacker effects
        self.setup_hacker_effects()
        
    def setup_hacker_effects(self):
        """Initialize all hacker-style visual effects"""
        # Matrix rain effect on title
        self.animate_title()
        
        # Random glitch effect
        self.glitch_effect()
        
        # Scanning line effect
        self.scanning_line()
        
    def animate_title(self):
        """Animated matrix-style title with random characters"""
        title_variations = [
            "◉ CYBER LAUNCHER v2.1 ◉",
            "◎ CYBER LAUNCHER v2.1 ◎",
            "◉ CYBER LAUNCHER v2.1 ◉",
            "⦿ CYBER LAUNCHER v2.1 ⦿",
        ]
        
        def update_title():
            self.root.title(random.choice(title_variations))
            self.root.after(3000, update_title)
        
        update_title()
    
    def glitch_effect(self):
        """Random glitch effect - subtle color shift"""
        def glitch():
            # Randomly trigger visual glitches
            if random.random() < 0.05:  # 5% chance every check
                # Brief color shift
                original_bg = self.root.cget('bg')
                glitch_colors = ['#0a0e1f', '#0a0f1a', '#0b0e1a']
                self.root.configure(bg=random.choice(glitch_colors))
                self.root.after(50, lambda: self.root.configure(bg=original_bg))
            
            self.root.after(2000, glitch)
        
        glitch()
    
    def scanning_line(self):
        """Creates a scanning line effect in the status bar"""
        # This will be handled by GUI component
        pass
    
    def on_resize(self, event):
        """Adjusts internal canvas width to match window width"""
        if event.widget == self.root:
            self.gui.adjust_layout(self.root.winfo_width(), self.root.winfo_height())
    
    def run(self):
        # Boot sequence animation
        self.show_boot_sequence()
        self.root.mainloop()
    
    def show_boot_sequence(self):
        """Display a boot sequence splash screen"""
        splash = tk.Toplevel(self.root)
        splash.title("SYSTEM BOOT")
        splash.geometry("500x300")
        splash.configure(bg=self.colors['bg_dark'])
        splash.overrideredirect(True)  # Remove window decorations
        
        # Center the splash screen
        splash.update_idletasks()
        x = (splash.winfo_screenwidth() // 2) - (500 // 2)
        y = (splash.winfo_screenheight() // 2) - (300 // 2)
        splash.geometry(f"500x300+{x}+{y}")
        
        # Boot text
        boot_frame = tk.Frame(splash, bg=self.colors['bg_dark'])
        boot_frame.pack(expand=True, fill='both', padx=30, pady=30)
        
        boot_text = tk.Text(boot_frame, bg=self.colors['bg_dark'], 
                           fg=self.colors['accent'], font=("Consolas", 9),
                           bd=0, highlightthickness=0, wrap='word')
        boot_text.pack(fill='both', expand=True)
        
        boot_sequence = [
            "INITIALIZING CYBER LAUNCHER v2.1...",
            "[ ✓ ] Loading core modules",
            "[ ✓ ] Establishing secure connection",
            "[ ✓ ] Scanning system resources",
            "[ ✓ ] Decrypting configuration files",
            "[ ✓ ] Mounting virtual drives",
            "[ ✓ ] Authenticating user credentials",
            "[ ✓ ] Activating neural interface",
            "",
            "SYSTEM READY. ACCESS GRANTED.",
            "",
            "◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤◢◤"
        ]
        
        def type_line(index=0):
            if index < len(boot_sequence):
                boot_text.insert('end', boot_sequence[index] + '\n')
                boot_text.see('end')
                delay = 150 if index < len(boot_sequence) - 3 else 300
                splash.after(delay, lambda: type_line(index + 1))
            else:
                splash.after(500, splash.destroy)
        
        type_line()

if __name__ == "__main__":
    app = AppLauncher()
    app.run()