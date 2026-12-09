import json
import os
from datetime import date, datetime

DATA_FILE = "data/tasks.json"

def load_tasks():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_tasks(tasks):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, ensure_ascii=False, indent=4)

def add_task(title, due_date_str, priority="中"):
    """新增待辦事項"""
    tasks = load_tasks()
    new_task = {
        "id": str(len(tasks) + 1),
        "title": title,
        "due_date": due_date_str,  # 格式 "YYYY-MM-DD"
        "priority": priority,
        "completed": False
    }
    tasks.append(new_task)
    save_tasks(tasks)
    return tasks

def categorize_tasks(tasks):
    """依截止日自動分組：今天、本週、之後、已逾期"""
    today = date.today()
    categorized = {
        "今天": [],
        "本週": [],
        "之後": [],
        "已逾期": []
    }
    
    for task in tasks:
        try:
            due_date = datetime.strptime(task["due_date"], "%Y-%m-%d").date()
        except ValueError:
            continue
            
        if task["completed"]:
            pass
            
        if due_date < today and not task["completed"]:
            categorized["已逾期"].append(task)
        elif due_date == today:
            categorized["今天"].append(task)
        elif (due_date - today).days <= 7:
            categorized["本週"].append(task)
        else:
            categorized["之後"].append(task)
            
    return categorized