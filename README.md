# 📚 Library Management System (Python + SQLite)

A full-featured **Library Management System** built in **Python** with a **local SQLite database**, completed as my Grade 12 Computer Science final project (ICS4U).  
The system allows users to manage books, borrowers, check-outs, returns, and inventory through a menu-driven interface, with persistent data storage.

---

## ✨ Features

- **SQLite database integration** with automatic table creation  
- **Add, remove, view, and search books**  
- **Track borrowers & checked-out books**  
- **Record check-outs and returns** with timestamped logs  
- **Prevent double check-outs** by validating status  
- **Persistent storage** via `library.db` (created on first run)  
- **Menu-driven interface** for easy navigation  
- **Input validation** for clean and safe user actions  
- Modular functions for each subsystem (database, books, borrowers, loans)

---

## 🛠 Tech Stack

- **Python 3.x**  
- **SQLite** (`sqlite3` module)  
- **Terminal-based UI** (menu + text input)

---

## 📂 Project Structure

```
library_system.py   # Main program with all logic, menus, and database operations
library.db          # (Auto-created) SQLite database storing books & loan records
README.md           # Project documentation
```

---

## ▶️ How to Run

### 1. Ensure Python 3 is installed  
https://www.python.org/downloads/

### 2. Run the project
```bash
python library_system.py
```

> ⚠️ Note:  
> The program uses a **local SQLite database file (`library.db`)**.  
> First run will automatically create it in the project directory.

---

## 🎮 Menu Options

The system includes interactive options such as:

- Add Book  
- Remove Book  
- View All Books  
- Check Out Book  
- Return Book  
- Search Books  
- View Checked-Out Items  
- Manage Borrowers  

Each option uses underlying SQLite queries to read and update records.

---

## 🧠 What I Learned

- Integrating **SQLite** databases into Python applications  
- Designing **CRUD operations** for real-world data  
- Handling persistent data, unique IDs, and validation logic  
- Structuring larger programs with **modular function design**  
- Error handling and defensive programming  
- Building a practical, real-world management system from scratch

---

## 🚀 Future Enhancements

- Add GUI using **Tkinter** or **PyQt**  
- Implement user authentication / admin modes  
- Add due dates & overdue reminders  
- Export records to CSV / PDF  
- Develop a web-based version using Flask or Django

---

## 📄 License
This project is open-source. Feel free to modify or extend it!

