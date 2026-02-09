import sys
import time
import subprocess
import os
import psutil
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from datetime import datetime

# --- CONFIGURATION ---
# The folder we want to watch for changes (Usually the current folder)
MONITOR_DIR = "." 

class BehaviorHandler(FileSystemEventHandler):
    """Logs file system events."""
    def on_created(self, event):
        print(f"[+] FILE CREATED: {event.src_path}")
    
    def on_modified(self, event):
        # Filter out common noise
        if "log.txt" not in event.src_path:
            print(f"[*] FILE MODIFIED: {event.src_path}")

    def on_deleted(self, event):
        print(f"[-] FILE DELETED: {event.src_path}")

def start_file_monitor():
    event_handler = BehaviorHandler()
    observer = Observer()
    observer.schedule(event_handler, path=MONITOR_DIR, recursive=True)
    observer.start()
    return observer

def run_target(target_path):
    try:
        # If it's a .py file, run it using Python
        if target_path.endswith(".py"):
            process = subprocess.Popen([sys.executable, target_path])
        else:
            process = subprocess.Popen(target_path)
        return process
    except Exception as e:
        print(f"Error starting file: {e}")
        return None

def monitor_network(proc):
    # Simple check to see if the process opens any ports
    try:
        p = psutil.Process(proc.pid)
        connections = p.net_connections()
        for conn in connections:
            print(f"[!] NETWORK ACTIVITY: {conn.laddr} -> {conn.raddr} ({conn.status})")
    except:
        pass

if __name__ == "__main__":
    print("🛡️  PYTHON DYNAMIC SANDBOX 🛡️")
    print("WARNING: Only run trusted files or use a VM!")
    
    target = input("Enter the full path of the executable to analyze: ")
    
    # Remove quotes if user dragged and dropped file path
    target = target.strip('"')

    if not os.path.exists(target):
        print("Error: File not found.")
        sys.exit()

    # 1. Start Watchers
    print("[*] Starting File System Monitor...")
    observer = start_file_monitor()

    # 2. Run the "Malware"
    malware_process = run_target(target)

    if malware_process:
        print(f"[*] Process Started with PID: {malware_process.pid}")
        print("[*] Monitoring behavior for 10 seconds... (Press Ctrl+C to stop early)")
        
        try:
            # Loop for 10 seconds to watch behavior
            for i in range(10):
                time.sleep(1)
                monitor_network(malware_process)
        except KeyboardInterrupt:
            print("\nStopping analysis...")
        
        # 3. Cleanup
        print("-" * 50)
        print("Analysis Complete. Killing process...")
        try:
            malware_process.terminate()
            malware_process.wait()
            print("[*] Process Terminated.")
        except:
            print("[!] Could not kill process (it might have closed itself).")

    observer.stop()
    observer.join()