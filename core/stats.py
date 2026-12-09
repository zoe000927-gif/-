from core.tasks import load_tasks
from core.habits import load_habits, calculate_streak

def get_task_stats():
    """計算待辦事項完成率與統計數據（含零除防呆）"""
    tasks = load_tasks()
    total = len(tasks)
    
    # 零除防呆：若沒有任務，完成率回傳 0.0%
    if total == 0:
        return {
            "total": 0,
            "completed": 0,
            "rate": 0.0
        }
        
    completed_count = sum(1 for t in tasks if t.get("completed", False))
    rate = round((completed_count / total) * 100, 1)
    
    return {
        "total": total,
        "completed": completed_count,
        "rate": rate
    }

def get_habit_stats():
    """計算習慣打卡的統計資訊"""
    habits = load_habits()
    stats = {}
    
    for name, dates in habits.items():
        streak = calculate_streak(dates)
        stats[name] = {
            "total_checkins": len(dates),
            "current_streak": streak
        }
        
    return stats