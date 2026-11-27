"""
Mini Task Manager (offline version, Windows only)
Operating Systems Project (CS11303)

No pip install needed. Uses built-in Windows tools:
  tasklist  -> list processes
  taskkill  -> end a process
Run:  python mini_task_manager_offline.py
"""

import csv
import ctypes
import subprocess
import time
from ctypes import wintypes


class MemoryStatus(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


def ram_info():
    """Ask Windows for RAM use."""
    m = MemoryStatus()
    m.dwLength = ctypes.sizeof(m)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.dwMemoryLoad, m.ullTotalPhys, m.ullTotalPhys - m.ullAvailPhys


def _cpu_times():
    idle, kernel, user = wintypes.FILETIME(), wintypes.FILETIME(), wintypes.FILETIME()
    ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user))
    to_int = lambda t: (t.dwHighDateTime << 32) | t.dwLowDateTime
    return to_int(idle), to_int(kernel), to_int(user)


def cpu_percent():
    """Measure CPU use over 1 second."""
    i1, k1, u1 = _cpu_times()
    time.sleep(1)
    i2, k2, u2 = _cpu_times()
    total = (k2 - k1) + (u2 - u1)  # kernel time already includes idle time
    idle = i2 - i1
    return 0.0 if total == 0 else round(100 * (total - idle) / total, 1)


def show_system_info():
    load, total, used = ram_info()
    print("\n=== SYSTEM INFO ===")
    print(f"CPU use : {cpu_percent()}%")
    print(f"RAM use : {load}%  ({used / 1024 ** 3:.1f} GB of {total / 1024 ** 3:.1f} GB)")
    print(f"Total processes running: {len(get_processes())}")


def get_processes():
    """Read the process list from Windows."""
    out = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout
    processes = []
    for row in csv.reader(out.splitlines()):
        if len(row) < 5:
            continue
        try:
            digits = "".join(c for c in row[4] if c.isdigit())
            processes.append({
                "pid": int(row[1]),
                "name": row[0],
                "memory": int(digits or 0) / 1024,  # KB to MB
            })
        except ValueError:
            continue
    return processes


def print_table(processes, limit=20):
    print(f"\n{'PID':<8}{'NAME':<35}{'MEMORY(MB)':<12}")
    print("-" * 55)
    for p in processes[:limit]:
        print(f"{p['pid']:<8}{p['name'][:33]:<35}{p['memory']:<12.1f}")
    print(f"\nShowing {min(limit, len(processes))} of {len(processes)} processes.")


def list_by_memory():
    procs = sorted(get_processes(), key=lambda p: p["memory"], reverse=True)
    print_table(procs)


def list_by_pid():
    procs = sorted(get_processes(), key=lambda p: p["pid"])
    print_table(procs)


def search_process():
    word = input("Enter process name to search: ").strip().lower()
    found = [p for p in get_processes() if word in p["name"].lower()]
    if found:
        print_table(found, limit=len(found))
    else:
        print("No process found with that name.")


def kill_process():
    try:
        pid = int(input("Enter the PID to kill: "))
    except ValueError:
        print("Invalid PID. Please enter a number.")
        return

    name = next((p["name"] for p in get_processes() if p["pid"] == pid), None)
    if name is None:
        print("No process with that PID.")
        return

    if input(f"Kill '{name}' (PID {pid})? (y/n): ").strip().lower() != "y":
        print("Cancelled.")
        return

    result = subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True, text=True)
    if result.returncode == 0:
        print(f"Process '{name}' was terminated.")
    else:
        print("Could not kill it (protected process or access denied).")


def main():
    while True:
        print("\n========== MINI TASK MANAGER ==========")
        print("1. Show CPU and RAM use")
        print("2. List processes (biggest memory first)")
        print("3. List processes (sorted by PID)")
        print("4. Search a process by name")
        print("5. Kill a process by PID")
        print("6. Exit")
        choice = input("Choose (1-6): ").strip()

        if choice == "1":
            show_system_info()
        elif choice == "2":
            list_by_memory()
        elif choice == "3":
            list_by_pid()
        elif choice == "4":
            search_process()
        elif choice == "5":
            kill_process()
        elif choice == "6":
            print("Goodbye!")
            break
        else:
            print("Wrong choice. Enter a number from 1 to 6.")


if __name__ == "__main__":
    main()
