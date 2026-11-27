"""
Mini Task Manager (offline version, Windows only)
Operating Systems Project (CS11303)

No pip install needed. Uses built-in Windows tools:
  tasklist  -> list processes
  taskkill  -> end a process
Run:  python mini_task_manager_offline.py

New in this version (same features as the web version):
  - Kill many processes at once (type several PIDs)
  - Kill ALL processes in the list (or all that match a name)
  - Protected processes are marked [Protected] and can be hidden with a filter
  - The program can ask for Administrator permission, so fewer
    processes give "access denied"
"""

import csv
import ctypes
import os
import subprocess
import sys
import time
from ctypes import wintypes

HERE = os.path.dirname(os.path.abspath(__file__))

# Never allow killing these (Windows would crash or log you out)
PROTECTED = {"system", "system idle process", "registry", "memory compression",
             "secure system", "smss.exe", "csrss.exe", "wininit.exe",
             "winlogon.exe", "services.exe", "lsass.exe", "lsaiso.exe",
             "explorer.exe", "dwm.exe", "svchost.exe", "fontdrvhost.exe",
             "sihost.exe", "ctfmon.exe"}

hide_protected = True  # filter: hide protected processes in the lists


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


# ---------- Administrator permission ----------

def is_admin():
    """True if this program runs with Administrator rights."""
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def ask_for_admin():
    """Ask Windows (UAC pop-up) to restart this program as Administrator."""
    params = f'"{os.path.abspath(__file__)}" --elevated'
    code = ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, HERE, 1)
    return code > 32  # above 32 means the new window started


# ---------- Processes ----------

def show_system_info():
    load, total, used = ram_info()
    print("\n=== SYSTEM INFO ===")
    print(f"CPU use : {cpu_percent()}%")
    print(f"RAM use : {load}%  ({used / 1024 ** 3:.1f} GB of {total / 1024 ** 3:.1f} GB)")
    print(f"Total processes running: {len(get_processes())}")
    print(f"Mode    : {'Administrator' if is_admin() else 'Normal (some processes will say access denied)'}")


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


def is_protected(pid, name):
    """Protected = important Windows process, or this program itself / its terminal."""
    return (name.lower() in PROTECTED
            or pid in (0, 4)
            or pid == os.getpid()
            or pid == os.getppid())


def visible(processes):
    """Apply the 'hide protected' filter."""
    if hide_protected:
        return [p for p in processes if not is_protected(p["pid"], p["name"])]
    return processes


def print_table(processes, limit=20):
    print(f"\n{'PID':<8}{'NAME':<35}{'MEMORY(MB)':<12}{'NOTE'}")
    print("-" * 65)
    for p in processes[:limit]:
        note = "[Protected]" if is_protected(p["pid"], p["name"]) else ""
        print(f"{p['pid']:<8}{p['name'][:33]:<35}{p['memory']:<12.1f}{note}")
    print(f"\nShowing {min(limit, len(processes))} of {len(processes)} processes."
          f"  (Hide protected: {'ON' if hide_protected else 'OFF'})")


def list_by_memory():
    procs = sorted(visible(get_processes()), key=lambda p: p["memory"], reverse=True)
    print_table(procs)


def list_by_pid():
    procs = sorted(visible(get_processes()), key=lambda p: p["pid"])
    print_table(procs)


def search_process():
    word = input("Enter process name to search: ").strip().lower()
    found = [p for p in visible(get_processes()) if word in p["name"].lower()]
    if found:
        print_table(found, limit=len(found))
    else:
        print("No process found with that name.")


def toggle_protected_filter():
    global hide_protected
    hide_protected = not hide_protected
    print(f"Hide protected processes: {'ON' if hide_protected else 'OFF'}")


# ---------- Killing ----------

def kill_pid(pid):
    result = subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True, text=True)
    return result.returncode == 0


def kill_many(pids):
    """Kill a list of PIDs. Protected or missing ones are skipped."""
    names = {p["pid"]: p["name"] for p in get_processes()}
    killed = denied = skipped = 0
    for pid in pids:
        name = names.get(pid)
        if name is None or is_protected(pid, name):
            skipped += 1          # gone already, or protected
        elif kill_pid(pid):
            killed += 1
            print(f"  killed  : {name} (PID {pid})")
        else:
            denied += 1           # access denied or already closed
            print(f"  failed  : {name} (PID {pid})")

    print(f"\nTerminated {killed} process(es).", end="")
    if skipped:
        print(f" Skipped {skipped} (protected or already closed).", end="")
    if denied:
        print(f" {denied} failed (access denied).", end="")
        if not is_admin():
            print(" Restart as Administrator to kill more.", end="")
    print()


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
    if is_protected(pid, name):
        print("This is a protected process. It cannot be killed.")
        return

    if input(f"Kill '{name}' (PID {pid})? (y/n): ").strip().lower() != "y":
        print("Cancelled.")
        return

    if kill_pid(pid):
        print(f"Process '{name}' was terminated.")
    else:
        print("Could not kill it (access denied). Try again as Administrator.")


def kill_selected():
    """Select several processes by typing their PIDs, then kill them together."""
    text = input("Enter PIDs separated by commas (example: 1234,5678,9012): ")
    try:
        pids = sorted({int(x) for x in text.replace(" ", "").split(",") if x})
    except ValueError:
        print("Invalid input. Use numbers separated by commas.")
        return
    if not pids:
        print("No PIDs entered.")
        return

    names = {p["pid"]: p["name"] for p in get_processes()}
    print("\nYou selected:")
    for pid in pids:
        name = names.get(pid, "(not found)")
        note = "  [Protected - will be skipped]" if name in names.values() and is_protected(pid, name) else ""
        print(f"  {pid:<8}{name}{note}")

    if input(f"\nKill {len(pids)} selected process(es)? (y/n): ").strip().lower() != "y":
        print("Cancelled.")
        return
    kill_many(pids)


def kill_all():
    """Select ALL processes in the list (or all matching a name) and kill them."""
    word = input("Kill all processes matching this name (press Enter for EVERY killable process): ").strip().lower()
    targets = [p for p in get_processes()
               if word in p["name"].lower() and not is_protected(p["pid"], p["name"])]

    if not targets:
        print("No killable process found.")
        return

    print_table(sorted(targets, key=lambda p: p["memory"], reverse=True), limit=len(targets))
    print(f"\nWARNING: {len(targets)} process(es) will be killed. Unsaved work will be lost.")
    if not word:
        print("You did not enter a name, so this can close your browser and other programs!")

    if input("Type YES (in capital letters) to continue: ").strip() != "YES":
        print("Cancelled.")
        return
    kill_many([p["pid"] for p in targets])


def main():
    # Ask for permission (Administrator) once, when the program starts
    if os.name == "nt" and not is_admin() and "--elevated" not in sys.argv:
        if input("Run as Administrator to kill more processes? (y/n): ").strip().lower() == "y":
            if ask_for_admin():
                sys.exit(0)  # the new Administrator window takes over
            print("Permission was not given. Continuing in normal mode.")

    while True:
        print("\n========== MINI TASK MANAGER ==========")
        print(f"Mode: {'Administrator' if is_admin() else 'Normal'}"
              f"   |   Hide protected: {'ON' if hide_protected else 'OFF'}")
        print("1. Show CPU and RAM use")
        print("2. List processes (biggest memory first)")
        print("3. List processes (sorted by PID)")
        print("4. Search a process by name")
        print("5. Kill a process by PID")
        print("6. Kill selected processes (many PIDs)")
        print("7. Kill ALL processes (all, or all matching a name)")
        print("8. Show / hide protected processes")
        print("9. Exit")
        choice = input("Choose (1-9): ").strip()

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
            kill_selected()
        elif choice == "7":
            kill_all()
        elif choice == "8":
            toggle_protected_filter()
        elif choice == "9":
            print("Goodbye!")
            break
        else:
            print("Wrong choice. Enter a number from 1 to 9.")


if __name__ == "__main__":
    main()
