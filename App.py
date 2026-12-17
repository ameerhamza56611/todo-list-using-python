# To-Do App That Never Forgets - Python (console based)
# Every change is saved instantly to todo_data.json, so your tasks
# are still there after you close the program or restart your PC.

import json
import os
from datetime import datetime, date

DATA_FILE = "todo_data.json"
PRIORITIES = {"1": "High", "2": "Medium", "3": "Low"}
PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}

def load_tasks():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):

        backup = DATA_FILE + ".backup"
        os.replace(DATA_FILE, backup)
        print(f"Data file was damaged. Backup saved as {backup}. Starting fresh.")
        return []

def save_tasks(tasks):
    temp = DATA_FILE + ".tmp"
    with open(temp, "w") as f:
      json.dump(tasks, f, index=4)
    os.replace(temp, DATA_FILE)


def next_id(tasks):
    return max((t["id"] for t in tasks), default=0) + 1

def ask_priority():
    while True:
        print("Priority: 1. High 2. Medium 3. Low")
        choice = input("Choice [1-3] (Enter = Medium): ").strip() or "2"

    if choice in PRIORITIES:
        return PRIORITIES[choice]
    print("Invalid choice")

def ask_due_date():
    while True:
        text = input("Due date YYYY-MM-DD (Enter to skip): ").strip()
        if not text:
            return None
        try:
            datetime.strptime(text, "%y-%m-%d")
            return text
        except ValueError:
            print("Invalid date. Use the format YYYY-MM-DD, e.g.2026-12-31.")

def ask_task_id(tasks):
    try:
        task_id = int(input("Enter task ID: "))
    except ValueError:
        print("Task ID must be a number.")
        return None
    for task in tasks:
        if task["id"] == task_id:
            return task
        print("Task not found.")
        return None


def due_label(task):
    if not task["due"]:
        return "_"
    if task["due"]:
        days_left = (datetime.strptime(task["due"], "%y-%m-%d").date()-date.today()).days
    if days_left < 0:
        return f"{task['due']} (OVERDUE)"
    if days_left == 0:
        return f"{task['due']} (TODAY)"
    return task["due"]

def show_tasks(tasks, title="Your Task"):
    print(f"\n--- {title}---")
    if not tasks:
        print("Nothing here.")
        return
    print("{<5}{:<6}{:<30}{:<10}{}".format("ID", "Done", "Task", "Priority", "Due"))
    print("_" * 70)
    for t in tasks:
        mark = "[x]" if t["done"] else "[ ]"
        print("{:<5}{:<6}{:<30}{:<10}{}".format(
            t["id"], mark, t["title"][:28], t["priority"],
            due_label(t)))

def sorted_tasks(tasks):
    return sorted(tasks, key=lambda t:(
        t["done"], PRIORITY_ORDER[t["PRIORITY"]], t["due"] or "9999-12-31"))

def add_tasks(tasks):
    title = input("Task: ").strip()
    if not title:
        print("Task cannot be empty.")
        return
    tasks.append({
        "id": next_id(tasks),
        "title": "title",
        "priority": ask_priority(),
        "due" : ask_due_date(),
        "done" : False,
        "created" :datetime.now().strftime("%y-%m-%d"),
    })
    save_tasks(tasks)
    print("Task added and saved!")


def toggle_done(tasks):
    task = ask_task_id(tasks)
    if task:
        task["done"] = not task["done"]
        save_tasks(tasks)
        print("Marked as", "Completed!" if task["done"] else "pending again.")

def edit_task(tasks):
    task = ask_task_id(tasks)
    if not task:
        return
    print(f"Editing: {task['title']} (press Enter to keep the current value)")
    new_title = input("New title: ").strip()
    if new_title:
        task["title"] = new_title
    if input("Change priority? (y/n): ").lower() == "y":
        task["priority"] = ask_priority()
    if input("Change due date? (y/n): ").lower() == "y":
        task["due"] = ask_due_date()
    save_tasks(tasks)
    print("Task updated!")


def delete_task(tasks):
    task = ask_task_id(tasks)
    if task and input(f"Delete '{task['title']}'? (y/n): ").lower() == "y":
        tasks.remove(task)
        save_tasks(tasks)
        print("Task deleted.")

def search_tasks(tasks):
    keyword = input("Search for: ").strip().lower()
    found = [t for t in tasks if keyword in t["title"].lower()]
    show_tasks(sorted_tasks(found), f"Result for '{keyword}'")

def clear_completed(tasks):
    done_count = sum(t["done"] for t in tasks)
    if done_count == 0:
        print("No completed tasks to clear.")
    elif input(f"Remove {done_count} completed task(s)? (y/n):").lower() == "y":
        tasks[:] = [t for t in tasks if not t["done"]]
        save_tasks(tasks)
        print("Completed tasks cleared.")

def reminders(tasks):
    """Show automatically on startup: overdue and due-today tasks."""
    today = date.today().isoformat()
    overdue = [t for t in tasks if not t["done"] and t["due"] < today]
    due_today = [t for t in tasks if not t["done"] and t["due"] == today]
    if overdue or due_today:
        print("\n*** REMINDER ***")
        for t in overdue:
            print(f" OVERDUE : {t['title']} (due {t['due']})")
        for t in due_today:
            print(f" DUE TODAY: {t['title']}")

def main():
    tasks = load_tasks()
    pending = sum(not t["done"] for t in tasks)
    print("=== To Do App That Never Forgets ===")
    print(f"Welcome back! You have {pending} pending tasks(s).")
    reminders(tasks)

    while True:
        print("\n1. Add task")
        print("\n2. View all task")
        print("\n3. View Pending only")
        print("\n4. Mark done / undo")
        print("\n5. Edit task")
        print("\n6. Delete task")
        print("\n7. Search")
        print("\n8. Clear Completed")
        print("\n9. Exit")

        choice = input("Enter Your choice [1-9]: ").strip()

        if choice == "1":
            add_tasks(tasks)
        elif choice == "2":
            show_tasks(sorted_tasks(tasks))
        elif choice == "3":
            show_tasks(sorted_tasks([t for t in tasks if not t["done"]]), "Pending Tasks")
        elif choice == "4":
            toggle_done(tasks)
        elif choice == "5":
            edit_task(tasks)
        elif choice == "6":
            delete_task(tasks)
        elif choice == "7":
            search_tasks(tasks)
        elif choice == "8":
            clear_completed(tasks)
        elif choice == "9":
            print("All tasks are saved. See you soon!")
            break
        else:
            print("Invalid choice! Enter a number between 1 and 9.")

if __name__ == "__main__":
    main()                        
