from core.habits import calculate_streak

def test_habits():
    # 1. 連續打卡 10/1、10/2、10/3 -> 應為 3 天
    assert calculate_streak(["2026-10-01", "2026-10-02", "2026-10-03"]) == 3

    # 2. 中斷一天（10/4 沒打，10/5 再打卡）-> 應重新從 1 天起算
    assert calculate_streak(["2026-10-01", "2026-10-02", "2026-10-03", "2026-10-05"]) == 1

    # 3. 跨月 10/31 -> 11/1 仍算連續（應為 2 天）
    assert calculate_streak(["2026-10-31", "2026-11-01"]) == 2

    # 4. 同一天重複打卡只算一次（應為 2 天）
    assert calculate_streak(["2026-10-31", "2026-10-31", "2026-11-01"]) == 2

    # 5. 完全沒紀錄 -> 應為 0 天
    assert calculate_streak([]) == 0

    print("✅ test_habits 全部通過！")

if __name__ == "__main__":
    test_habits()

import os

os.makedirs("data", exist_ok=True)