import customtkinter as ctk 
import tkinter as tk 
from tkinter import filedialog, messagebox
import subprocess
import sys
import os
import threading
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# --- CONFIGURATION ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("green") 
MONITOR_DIR = "."

# --- COLORS ---
COLOR_TEXT_NEON = "#39ff14" 
COLOR_DANGER = "#ff5555"    
COLOR_WARN = "#ffb86c"      
COLOR_BG_DARK = "#1a1a1a"   

class UltimateSandboxApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Basic Window Setup
        self.title("PROTOCOL // MALWARE_ANALYZER_V3")
        self.geometry("900x650")
        self.configure(fg_color=COLOR_BG_DARK) 

        self.observer = None
        self.target_process = None
        self.is_running = False

        # --- UI LAYOUT ---

        # 1. Header Section
        self.header_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="#222")
        self.header_frame.pack(fill="x", pady=(0, 10))

        self.title_lbl = ctk.CTkLabel(self.header_frame, text="☣ DYNAMIC BEHAVIOR SANDBOX ☣", font=("Courier New", 20, "bold"), text_color=COLOR_TEXT_NEON)
        self.title_lbl.pack(side="left", padx=20, pady=15)

        self.status_lbl = ctk.CTkLabel(self.header_frame, text="STATUS: SYSTEM IDLE", font=("Consolas", 12), text_color="gray")
        self.status_lbl.pack(side="right", padx=20)

        # 2. Control Panel
        self.control_frame = ctk.CTkFrame(self, corner_radius=15)
        self.control_frame.pack(fill="x", padx=20, pady=10)

        self.path_entry = ctk.CTkEntry(self.control_frame, width=400, placeholder_text="Select executable target...", font=("Consolas", 12))
        self.path_entry.pack(side="left", padx=(20, 10), pady=20)

        self.btn_browse = ctk.CTkButton(self.control_frame, text="📂 Load Target", command=self.browse_file, width=120, fg_color="#444", hover_color="#555")
        self.btn_browse.pack(side="left", padx=5)

        self.btn_run = ctk.CTkButton(self.control_frame, text="▶ EXECUTE & ANALYZE", command=self.start_analysis, font=("Consolas", 12, "bold"), width=180, fg_color=COLOR_TEXT_NEON, text_color="black", hover_color="#32cd32")
        self.btn_run.pack(side="left", padx=(20, 5))

        self.btn_stop = ctk.CTkButton(self.control_frame, text="⏹ ABORT", command=self.stop_analysis, width=100, fg_color=COLOR_DANGER, hover_color="#cc4444", state="disabled")
        self.btn_stop.pack(side="left", padx=5)

        # 3. The Terminal Log
        log_label = ctk.CTkLabel(self, text=">> REAL-TIME EVENT STREAM:", font=("Consolas", 12), anchor="w")
        log_label.pack(fill="x", padx=25, pady=(10,0))

        self.log_area = ctk.CTkTextbox(self, font=("Consolas", 11), fg_color="#0d0d0d", text_color="#cccccc", activate_scrollbars=True)
        self.log_area.pack(fill="both", expand=True, padx=20, pady=(5, 20))
        
        # --- FIXED SECTION: Removed 'font' argument ---
        self.log_area.tag_config('created', foreground=COLOR_TEXT_NEON)
        self.log_area.tag_config('modified', foreground=COLOR_WARN)
        self.log_area.tag_config('deleted', foreground=COLOR_DANGER)
        # Note: We removed 'font' here to fix the scaling error
        self.log_area.tag_config('alert', foreground=COLOR_DANGER, background="#330000")

        # Initial Message
        self.log("INITIALIZING SANDBOX ENVIRONMENT...", "system")
        self.log("WAITING FOR TARGET SELECTION.\n", "system")


    def browse_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Executables & Scripts", "*.exe *.py *.bat *.sh *.ps1")])
        if file_path:
            self.path_entry.delete(0, "end")
            self.path_entry.insert(0, file_path)

    def log(self, message, tag="system"):
        timestamp = time.strftime("%H:%M:%S")
        full_msg = f"[{timestamp}] {message}\n"
        self.after(0, lambda: self._insert_log(full_msg, tag))

    def _insert_log(self, msg, tag):
        self.log_area.configure(state="normal")
        self.log_area.insert("end", msg, tag)
        self.log_area.see("end") 

    # --- WATCHDOG "BRAIN" ---
    class Handler(FileSystemEventHandler):
        def __init__(self, app):
            self.app = app
        
        def check_malware_rules(self, filepath):
            name = os.path.basename(filepath).lower()
            ransom_keywords = ["ransom", "decrypt", "bitcoin", "restore"]
            for word in ransom_keywords:
                if word in name:
                    self.app.log(f"!!! HEURISTIC ALERT: RANSOMWARE INDICATOR DETECTED ({name})", "alert")
                    self.app.status_lbl.configure(text="STATUS: CRITICAL THREAT DETECTED", text_color=COLOR_DANGER)

        def on_created(self, event):
            self.app.log(f"[+] FILE CREATED: {event.src_path}", "created")
            self.check_malware_rules(event.src_path)
        
        def on_modified(self, event):
            if "log" not in event.src_path and os.path.isfile(event.src_path): 
                self.app.log(f"[*] FILE MODIFIED: {event.src_path}", "modified")
        
        def on_deleted(self, event):
            self.app.log(f"[-] FILE DELETED: {event.src_path}", "deleted")

    # --- MAIN LOGIC ---
    def start_analysis(self):
        target = self.path_entry.get()
        if not os.path.exists(target):
            messagebox.showerror("Error", "Target file not found!")
            return

        self.is_running = True
        self.btn_run.configure(state="disabled")
        self.btn_stop.configure(state="normal")
        self.status_lbl.configure(text="STATUS: MONITORING ACTIVE (SANDBOX ENGAGED)", text_color=COLOR_TEXT_NEON)
        
        self.log_area.configure(state="normal")
        self.log_area.delete("1.0", "end")
        self.log("-" * 60, "system")
        self.log(f">>> INITIATING EXECUTION OF: {target}", "created")
        self.log("-" * 60 + "\n", "system")

        self.observer = Observer()
        self.observer.schedule(self.Handler(self), path=MONITOR_DIR, recursive=False)
        self.observer.start()

        threading.Thread(target=self.execute_malware, args=(target,), daemon=True).start()

    def execute_malware(self, target_path):
        try:
            if target_path.endswith(".py"):
                cmd = [sys.executable, target_path]
            else:
                cmd = [target_path]

            creation_flags = 0
            if os.name == 'nt': creation_flags = subprocess.CREATE_NO_WINDOW

            self.target_process = subprocess.Popen(cmd, creationflags=creation_flags)
            self.log(f"[!] PROCESS SPAWNED (PID: {self.target_process.pid})", "modified")

            while self.is_running and self.target_process.poll() is None:
                time.sleep(0.5)
            
            self.log("\n>>> TARGET PROCESS TERMINATED NATURALLY.", "system")
            self.stop_analysis()

        except Exception as e:
            self.log(f"EXECUTION ERROR: {e}", "deleted")
            self.stop_analysis()

    def stop_analysis(self):
        self.is_running = False
        if self.observer:
            self.observer.stop()
            self.observer.join()
            self.observer = None
        
        if self.target_process and self.target_process.poll() is None:
            try:
                self.target_process.terminate()
                self.log("[!] PROCESS FORCEFULLY TERMINATED BY USER.", "deleted")
            except:
                pass
        
        self.after(0, lambda: self._reset_ui())

    def _reset_ui(self):
        self.btn_run.configure(state="normal")
        self.btn_stop.configure(state="disabled")
        self.status_lbl.configure(text="STATUS: SESSION ENDED", text_color="gray")
        self.log("-" * 60, "system")
        self.log("ANALYSIS SESSION COMPLETE.", "system")

if __name__ == "__main__":
    app = UltimateSandboxApp()
    app.mainloop()