from datetime import date, timedelta
from core.tasks import categorize_tasks
from core.stats import get_task_stats
import core.tasks as tasks_module

def test_tasks_and_stats():
    today = date.today()
    yesterday = today - timedelta(days=1)
    next_3_days = today + timedelta(days=3)

    sample_tasks = [
        {"id": "1", "title": "今天要交的作業", "due_date": today.strftime("%Y-%m-%d"), "priority": "高", "completed": False},
        {"id": "2", "title": "昨天沒寫完的報告", "due_date": yesterday.strftime("%Y-%m-%d"), "priority": "高", "completed": False},
        {"id": "3", "title": "三天後的任務", "due_date": next_3_days.strftime("%Y-%m-%d"), "priority": "中", "completed": False},
    ]

    result = categorize_tasks(sample_tasks)

    # 1. 截止日是今天的任務歸在「今天」
    assert len(result["今天"]) == 1 and result["今天"][0]["title"] == "今天要交的作業"

    # 2. 昨天截止且未完成 -> 歸在「已逾期」
    assert len(result["已逾期"]) == 1 and result["已逾期"][0]["title"] == "昨天沒寫完的報告"

    # 3. 三天後的任務 -> 歸在「本週」
    assert len(result["本週"]) == 1 and result["本週"][0]["title"] == "三天後的任務"

    # 4. 測試沒有任何任務時，完成率不可出現除以 0 錯誤（暫時模擬空清單）
    original_load = tasks_module.load_tasks
    tasks_module.load_tasks = lambda: []
    try:
        stats = get_task_stats()
        assert stats["rate"] == 0.0
    finally:
        tasks_module.load_tasks = original_load

    print("✅ test_tasks 與零除防呆全部通過！")

if __name__ == "__main__":
    test_tasks_and_stats()

import os

os.makedirs("data", exist_ok=True)