import time
import os

print("--- MALWARE STARTED ---")
time.sleep(1)

# Action 1: Create a "Ransom Note"
print("[*] Dropping ransom note...")
with open("RANSOM_NOTE.txt", "w") as f:
    f.write("ALL YOUR FILES ARE ENCRYPTED! SEND BITCOIN NOW!")
time.sleep(2)

# Action 2: Simulate "Stealing Data" (Creating a hidden file)
print("[*] Stealing passwords...")
with open("stealing_data.tmp", "w") as f:
    f.write("user: admin, pass: 12345")
time.sleep(2)

print("--- MALWARE FINISHED ---")