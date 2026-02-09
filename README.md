# Dynamic Malware Analysis Sandbox environment setup

## 📌 Project Description
This project is a custom-built automated analysis environment designed to safely execute and monitor suspicious files. It runs within an isolated Virtual Machine (Windows 11 Guest) and utilizes heuristic analysis to detect ransomware behavior in real-time.

The tool solves the problem of analyzing potential threats without exposing the host operating system to risk. It monitors file system events (such as mass file creation or renaming) and process activity to flag malicious actions the moment they occur.

## 🛠️ Tools Used
* **Language:** Python 3.10+
* **GUI Framework:** CustomTkinter (Modern, dark-mode interface)
* **System Monitoring:** Watchdog (Real-time file system event detection)
* **Process Management:** Psutil (Process ID tracking and resource monitoring)
* **Virtualization:** Oracle VirtualBox (configured with Host-Only Adapter for isolation)
* **Target Environment:** Windows 11

## 🚀 How to Run the Project
**⚠️ WARNING: Only run this tool inside an isolated Virtual Machine.**

### Prerequisites
1.  **VirtualBox:** Set up a Windows VM with a "Host-Only" network adapter to prevent internet access during analysis.
2.  **Python:** Ensure Python 3 is installed inside the VM.

### Installation
1.  **Clone/Download:** Place the project files (`sandbox_ultimate.py`) on the VM Desktop.
2.  **Install Dependencies:**
    Open Command Prompt and run:
    ```bash
    python -m pip install customtkinter watchdog psutil packaging
    ```

### Execution
1.  **Isolate the VM:** Ensure the VM network is set to "Host-Only Adapter" (disconnect from the internet).
2.  **Start the Tool:**
    ```bash
    cd Desktop
    python sandbox_ultimate.py
    ```
3.  **Analyze a File:**
    * Click **"Load Target"** and select the suspicious file (e.g., `fake_virus.py`).
    * Click **"EXECUTE & ANALYZE"**.
    * Watch the "Real-Time Event Stream" for red heuristic alerts (e.g., "RANSOMWARE INDICATOR DETECTED").

## 🧠 What I Learned
* **Sandboxing & Isolation:** How to configure air-gapped network environments to contain malware.
* **Heuristic Detection:** Developed logic to identify malware based on *behavior* (e.g., creating `RANSOM_NOTE.txt`) rather than just static signatures.
* **System Internals:** Gained deep understanding of monitoring file system events (FileModified, FileCreated) and managing process handles programmatically in Windows.
* **GUI Development:** Built a responsive security tool interface using Python.
