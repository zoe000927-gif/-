import json
import os
from datetime import date, datetime, timedelta

DATA_FILE = "data/habits.json"

def load_habits():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def save_habits(habits):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(habits, f, ensure_ascii=False, indent=4)

def check_in_habit(habit_name, check_date=None):
    """
    習慣打卡：預設為當天 (date.today())。
    habits 結構範例:
    {
       "運動": ["2026-10-31", "2026-11-01"]
    }
    """
    if check_date is None:
        check_date = date.today()
    
    date_str = check_date.strftime("%Y-%m-%d")
    habits = load_habits()
    
    if habit_name not in habits:
        habits[habit_name] = []
        
    # 同一天重複打卡只算一次（防呆）
    if date_str not in habits[habit_name]:
        habits[habit_name].append(date_str)
        # 依日期排序
        habits[habit_name].sort()
        save_habits(habits)
        
    return habits[habit_name]

def calculate_streak(dates_list, ref_date=None):
    """
    計算連續打卡天數
    dates_list: 像是 ["2026-10-31", "2026-11-01", "2026-11-02"]
    """
    if not dates_list:
        return 0
        
    # 轉換成 date 物件並排序去重
    date_objs = sorted(list(set(datetime.strptime(d, "%Y-%m-%d").date() for d in dates_list)))
    
    if ref_date is None:
        ref_date = date.today()
        
    # 如果最後一次打卡的時間距離參考日期超過 1 天且不是今天，連續中斷歸 0
    # 這裡我們用倒推法計算連續天數
    streak = 0
    current_expected = date_objs[-1]
    
    # 如果最後打卡日比參考日期早超過一天（且不是今天或昨天），可能已經中斷
    # 這裡實作嚴格連續計算：從最後一個打卡日往前推
    streak = 1
    for i in range(len(date_objs) - 1, 0, -1):
        prev_day = date_objs[i - 1]
        curr_day = date_objs[i]
        if (curr_day - prev_day).days == 1:
            streak += 1
        elif (curr_day - prev_day).days == 0:
            continue
        else:
            break
            
    return streak