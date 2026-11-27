# Mini Task Manager

A small Task Manager for Windows. It is my Operating Systems class project (CS11303).

The project has two versions:

- **Command-line version.** You use it in the terminal.
- **Web version.** You use it in your browser.

Both versions are written in Python. You do not need to install any extra package.

---

## What it can do

- Show the CPU use and the RAM use.
- Show all the running processes.
- Sort the processes by memory or by PID.
- Search for a process by name.
- Kill one process.
- **Select many processes and kill them together.**
- **Select all processes and kill them.**
- **Hide the protected processes with a filter.**
- **Ask for Administrator permission, so more processes can be killed.**
- Refresh the web page every 4 seconds.

---

## Files in this project

| File | What it does |
|------|--------------|
| `mini_task_manager_offline.py` | The command-line version. It also has the main functions. |
| `task_manager_web.py` | The web server. It uses the functions from the offline file. |
| `index.html` | The web page that you see in the browser. |

Keep all 3 files in the same folder.

---

## What you need

- Windows 10 or Windows 11
- Python 3

---

## How to run the command-line version

1. Open a terminal in the project folder.
2. Run this command:

   ```
   python mini_task_manager_offline.py
   ```

3. Choose a number from the menu.

### The menu

| Number | What it does |
|--------|--------------|
| 1 | Show CPU and RAM use |
| 2 | List processes, biggest memory first |
| 3 | List processes, sorted by PID |
| 4 | Search a process by name |
| 5 | Kill one process by PID |
| 6 | Kill selected processes (type many PIDs, like `1234,5678`) |
| 7 | Kill all processes, or all processes with one name |
| 8 | Show or hide the protected processes |
| 9 | Exit |

---

## How to run the web version

1. Open a terminal in the project folder.
2. Run this command:

   ```
   python task_manager_web.py
   ```

3. Type `y` if you want Administrator mode. Then click **Yes** in the Windows pop-up.
4. Open this address in your browser:

   ```
   http://127.0.0.1:8000
   ```

Do not open `index.html` with a double-click. It only works when the Python server is on.

### How to use the web page

- Type in the search box to find a process.
- Click **Kill** on a row to kill one process.
- Click the box in a row to select that process.
- Click the box in the table header to select all processes in the list.
- Click **Kill Selected** to kill all the selected processes.
- Click **Hide protected processes** to show or hide the protected ones.

---

## Protected processes

Some Windows processes are very important. If you kill them, Windows can crash or log you out.
This program does not let you kill these processes. They have a **Protected** tag.

Examples: `System`, `csrss.exe`, `lsass.exe`, `winlogon.exe`, `explorer.exe`, `svchost.exe`.

The program also protects itself and the terminal that runs it.

---

## Administrator mode

Some processes need more permission to kill. Without it, you see "access denied".

When the program starts, it asks: "Run as Administrator?". If you type `y`, Windows asks for your permission.
After you click **Yes**, the program can kill more processes.

---

## Safety

- The web server only works on your own computer (`127.0.0.1`).
- The server makes a new secret token every time it starts. Only the web page that it gives you knows this token.
- Other websites cannot send a kill command to the server.
- The kill commands need a confirmation before they run.

**Warning:** If you kill a process, you lose the unsaved work in that program.
Be careful with "Select all". It can close your browser and other programs.
Try it first with one name, like `notepad`.

---

## Operating System ideas in this project

- **Process management.** Every process has a PID.
- **Memory use.** The program reads how much RAM each process uses.
- **CPU use.** The program measures the CPU use from the system times (kernel, user, and idle).
- **Process termination.** The program ends a process with `taskkill`.
- **Protection.** The program blocks the processes that the system needs.
- **System calls.** The program uses Windows functions through `ctypes`, and the tools `tasklist` and `taskkill`.

---

## Tools used

- Python 3
- HTML, CSS, and JavaScript
- Windows tools: `tasklist`, `taskkill`
- Python modules: `ctypes`, `subprocess`, `http.server`

---

## Note about AI

I used Claude (an AI tool) to help me build this project and to learn how it works.

---

## Author

- Name: [Your name]
- LinkedIn: # Mini Task Manager

A small Task Manager for Windows. It is my Operating Systems class project (CS11303).

The project has two versions:

- **Command-line version.** You use it in the terminal.
- **Web version.** You use it in your browser.

Both versions are written in Python. You do not need to install any extra package.

---

## What it can do

- Show the CPU use and the RAM use.
- Show all the running processes.
- Sort the processes by memory or by PID.
- Search for a process by name.
- Kill one process.
- **Select many processes and kill them together.**
- **Select all processes and kill them.**
- **Hide the protected processes with a filter.**
- **Ask for Administrator permission, so more processes can be killed.**
- Refresh the web page every 4 seconds.

---

## Files in this project

| File | What it does |
|------|--------------|
| `mini_task_manager_offline.py` | The command-line version. It also has the main functions. |
| `task_manager_web.py` | The web server. It uses the functions from the offline file. |
| `index.html` | The web page that you see in the browser. |

Keep all 3 files in the same folder.

---

## What you need

- Windows 10 or Windows 11
- Python 3

---

## How to run the command-line version

1. Open a terminal in the project folder.
2. Run this command:

   ```
   python mini_task_manager_offline.py
   ```

3. Choose a number from the menu.

### The menu

| Number | What it does |
|--------|--------------|
| 1 | Show CPU and RAM use |
| 2 | List processes, biggest memory first |
| 3 | List processes, sorted by PID |
| 4 | Search a process by name |
| 5 | Kill one process by PID |
| 6 | Kill selected processes (type many PIDs, like `1234,5678`) |
| 7 | Kill all processes, or all processes with one name |
| 8 | Show or hide the protected processes |
| 9 | Exit |

---

## How to run the web version

1. Open a terminal in the project folder.
2. Run this command:

   ```
   python task_manager_web.py
   ```

3. Type `y` if you want Administrator mode. Then click **Yes** in the Windows pop-up.
4. Open this address in your browser:

   ```
   http://127.0.0.1:8000
   ```

Do not open `index.html` with a double-click. It only works when the Python server is on.

### How to use the web page

- Type in the search box to find a process.
- Click **Kill** on a row to kill one process.
- Click the box in a row to select that process.
- Click the box in the table header to select all processes in the list.
- Click **Kill Selected** to kill all the selected processes.
- Click **Hide protected processes** to show or hide the protected ones.

---

## Protected processes

Some Windows processes are very important. If you kill them, Windows can crash or log you out.
This program does not let you kill these processes. They have a **Protected** tag.

Examples: `System`, `csrss.exe`, `lsass.exe`, `winlogon.exe`, `explorer.exe`, `svchost.exe`.

The program also protects itself and the terminal that runs it.

---

## Administrator mode

Some processes need more permission to kill. Without it, you see "access denied".

When the program starts, it asks: "Run as Administrator?". If you type `y`, Windows asks for your permission.
After you click **Yes**, the program can kill more processes.

---

## Safety

- The web server only works on your own computer (`127.0.0.1`).
- The server makes a new secret token every time it starts. Only the web page that it gives you knows this token.
- Other websites cannot send a kill command to the server.
- The kill commands need a confirmation before they run.

**Warning:** If you kill a process, you lose the unsaved work in that program.
Be careful with "Select all". It can close your browser and other programs.
Try it first with one name, like `notepad`.

---

## Operating System ideas in this project

- **Process management.** Every process has a PID.
- **Memory use.** The program reads how much RAM each process uses.
- **CPU use.** The program measures the CPU use from the system times (kernel, user, and idle).
- **Process termination.** The program ends a process with `taskkill`.
- **Protection.** The program blocks the processes that the system needs.
- **System calls.** The program uses Windows functions through `ctypes`, and the tools `tasklist` and `taskkill`.

---

## Tools used

- Python 3
- HTML, CSS, and JavaScript
- Windows tools: `tasklist`, `taskkill`
- Python modules: `ctypes`, `subprocess`, `http.server`

---

## Note about AI

I used Claude (an AI tool) to help me build this project and to learn how it works.

---

## Author

- Name: Sanaullah
- LinkedIn: https://www.linkedin.com/in/sanaullah-ai-eng/
- Course: Operating Systems 
- Teacher: Sir Abbas Hussain
- Course: Operating Systems (CS11303)
- Teacher: [Teacher name]
