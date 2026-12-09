from datetime import date, timedelta
import streamlit as st

from core.habits import check_in_habit, load_habits
from core.stats import get_habit_stats, get_task_stats
from core.tasks import add_task, categorize_tasks, load_tasks, save_tasks

st.set_page_config(page_title="智慧代辦與習慣打卡小幫手", layout="centered")

# 初始化 session_state 保存畫面狀態
if "active_tab" not in st.session_state:
    st.session_state.active_tab = "待辦事項"
if "week_offset" not in st.session_state:
    st.session_state.week_offset = 0

st.title("智慧代辦與習慣打卡小幫手")

# --- 頂部總覽指標（含無任務零除防呆） ---
task_stats = get_task_stats()
col1, col2, col3 = st.columns(3)
col1.metric("總任務數", task_stats.get("total", 0))
col2.metric("已完成", task_stats.get("completed", 0))
col3.metric("完成率", f"{task_stats.get('rate', 0.0)}%")

# --- 1. 完成率圓環圖（暖橘色圓環 + 中央百分比） ---
st.subheader("待辦完成率")
rate_val = round(float(task_stats.get("rate", 0.0)), 1)
rate_clamped = min(max(rate_val, 0.0), 100.0)
donut_bg = f"conic-gradient(#C44500 0% {rate_clamped}%, #F9E5D8 {rate_clamped}% 100%)"

st.markdown(
    f"""
    <div style="display:flex; justify-content:center; align-items:center; padding:12px 0 8px 0;">
        <div style="
            position:relative;
            width:156px;
            height:156px;
            border-radius:50%;
            background:{donut_bg};
            display:flex;
            align-items:center;
            justify-content:center;
            box-shadow:0 3px 10px rgba(0,0,0,0.06);
        ">
            <div style="
                width:104px;
                height:104px;
                border-radius:50%;
                background:#FFFFFF;
                display:flex;
                flex-direction:column;
                align-items:center;
                justify-content:center;
            ">
                <span style="font-size:28px; font-weight:800; color:#7A2800; line-height:1.1;">
                    {rate_clamped:g}%
                </span>
                <span style="font-size:12px; color:#8C6D5D; margin-top:2px;">
                    已完成
                </span>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()

# --- 2. 每週習慣打卡追蹤矩陣與總結數據 ---
st.subheader("每週習慣打卡追蹤")

today = date.today()
current_monday = today - timedelta(days=today.weekday()) + timedelta(weeks=st.session_state.week_offset)
week_dates = [current_monday + timedelta(days=i) for i in range(7)]
week_end = week_dates[-1]

nav_c1, nav_c2, nav_c3 = st.columns([0.22, 0.56, 0.22])
with nav_c1:
    if st.button("◀ 上一週", key="prev_week_btn"):
        st.session_state.week_offset -= 1
        st.rerun()
with nav_c2:
    st.markdown(
        f"<div style='text-align:center; font-weight:700; font-size:16px; padding-top:6px;'>"
        f"{current_monday.strftime('%m.%d')} ~ {week_end.strftime('%m.%d')}"
        f"</div>",
        unsafe_allow_html=True,
    )
with nav_c3:
    if st.button("下一週 ▶", key="next_week_btn"):
        st.session_state.week_offset += 1
        st.rerun()

habits_raw = load_habits()
habit_stats_all = get_habit_stats()

# 將 habits_raw 統一轉成「習慣名稱 -> 已打卡日期集合」
habit_date_map = {}
if isinstance(habits_raw, dict):
    for h_name, h_val in habits_raw.items():
        if isinstance(h_val, dict):
            dates_list = h_val.get("dates") or h_val.get("checkins") or h_val.get("history") or []
        elif isinstance(h_val, list):
            dates_list = h_val
        else:
            dates_list = []
        habit_date_map[h_name] = {str(d)[:10] for d in dates_list}
elif isinstance(habits_raw, list):
    for item in habits_raw:
        if isinstance(item, dict):
            h_name = item.get("name") or item.get("title") or item.get("habit")
            dates_list = item.get("dates") or item.get("checkins") or item.get("history") or []
            if h_name:
                habit_date_map[h_name] = {str(d)[:10] for d in dates_list}

if not habit_date_map:
    st.info("目前還沒有習慣紀錄，先在下方「習慣打卡」新增習慣並打卡吧！")
else:
    palette = ["#25C2A0", "#1FB2E6", "#5E7CE2", "#F47C3C", "#9B5DE5"]
    day_labels = ["一", "二", "三", "四", "五", "六", "日"]

    rows_html = []
    perfect_days_count = 0
    week_checkins_count = 0
    all_time_checkins = 0
    max_streak_all = 0

    for idx, (h_name, date_set) in enumerate(habit_date_map.items()):
        color = palette[idx % len(palette)]
        stat_info = habit_stats_all.get(h_name, {}) if isinstance(habit_stats_all, dict) else {}
        all_time_checkins += int(stat_info.get("total_checkins", len(date_set)))
        max_streak_all = max(
            max_streak_all,
            int(stat_info.get("max_streak", stat_info.get("current_streak", 0))),
        )

        cells_html = []
        done_in_week = 0
        for d_obj in week_dates:
            d_str = d_obj.strftime("%Y-%m-%d")
            if d_str in date_set:
                done_in_week += 1
                cells_html.append(
                    f"<td style='padding:8px 4px; text-align:center;'>"
                    f"<div style='width:24px; height:24px; border-radius:6px; background:{color}; margin:0 auto;'></div>"
                    f"</td>"
                )
            else:
                cells_html.append(
                    f"<td style='padding:8px 4px; text-align:center;'>"
                    f"<div style='width:24px; height:24px; border-radius:50%; border:2px solid #E2E6EA; margin:0 auto;'></div>"
                    f"</td>"
                )

        week_checkins_count += done_in_week
        badge_html = (
            "<span style='background:#3B9EFF; color:#fff; font-size:11px; font-weight:700; "
            "padding:3px 7px; border-radius:999px;'>👍 PERFECT</span>"
            if done_in_week == 7
            else ""
        )

        rows_html.append(
            f"<tr style='border-bottom:1px solid #F0F2F5;'>"
            f"<td style='padding:10px 12px; font-weight:600; color:#2B2D42; white-space:nowrap;'>{h_name}</td>"
            f"{''.join(cells_html)}"
            f"<td style='padding:8px 6px; text-align:center; white-space:nowrap;'>{badge_html}</td>"
            f"</tr>"
        )

    # 計算本週「完美打卡日」（當天所有習慣皆完成）
    perfect_cells = []
    num_habits = len(habit_date_map)
    for d_obj in week_dates:
        d_str = d_obj.strftime("%Y-%m-%d")
        all_done_today = sum(1 for ds in habit_date_map.values() if d_str in ds) == num_habits
        if all_done_today:
            perfect_days_count += 1
            perfect_cells.append(
                "<td style='padding:8px 4px; text-align:center; font-size:18px;'>🏅</td>"
            )
        else:
            perfect_cells.append("<td style='padding:8px 4px; text-align:center;'></td>")

    header_cells = "".join(
        f"<th style='padding:8px 4px; text-align:center; color:#5A5F73; font-size:13px;'>"
        f"<span style='background:#FFF6E5; padding:4px 8px; border-radius:999px;'>{lbl}</span></th>"
        for lbl in day_labels
    )

    table_html = f"""
    <div style="overflow-x:auto; background:#FFFFFF; border:1px solid #ECEEF2; border-radius:12px; padding:8px;">
        <table style="width:100%; border-collapse:collapse;">
            <thead>
                <tr style="border-bottom:1px solid #ECEEF2;">
                    <th style="padding:8px 12px; text-align:left;"></th>
                    {header_cells}
                    <th style="padding:8px 6px; text-align:center;"></th>
                </tr>
            </thead>
            <tbody>
                {''.join(rows_html)}
                <tr style="background:#FFFBF0;">
                    <td style="padding:10px 12px; font-weight:700; color:#7A5C1E;">完美打卡</td>
                    {''.join(perfect_cells)}
                    <td></td>
                </tr>
            </tbody>
        </table>
    </div>
    """
    st.markdown(table_html, unsafe_allow_html=True)

    # 底部四格大字統計（本週打卡率、完美打卡、總完成數、最高連續）
    total_possible_week = max(1, num_habits * 7)
    week_rate = round((week_checkins_count / total_possible_week) * 100)

    s1, s2, s3, s4 = st.columns(4)
    s1.markdown(
        f"<div style='text-align:center; padding-top:12px;'>"
        f"<div style='font-size:32px; font-weight:800; color:#FF4D4F; line-height:1.1;'>"
        f"{week_rate}<span style='font-size:16px; color:#8C8C8C;'>%</span></div>"
        f"<div style='font-size:13px; color:#8C8C8C; margin-top:4px;'>本週打卡率</div></div>",
        unsafe_allow_html=True,
    )
    s2.markdown(
        f"<div style='text-align:center; padding-top:12px;'>"
        f"<div style='font-size:32px; font-weight:800; color:#1890FF; line-height:1.1;'>"
        f"{perfect_days_count}<span style='font-size:16px; color:#8C8C8C;'> 天</span></div>"
        f"<div style='font-size:13px; color:#8C8C8C; margin-top:4px;'>完美打卡</div></div>",
        unsafe_allow_html=True,
    )
    s3.markdown(
        f"<div style='text-align:center; padding-top:12px;'>"
        f"<div style='font-size:32px; font-weight:800; color:#25C2A0; line-height:1.1;'>"
        f"{all_time_checkins}</div>"
        f"<div style='font-size:13px; color:#8C8C8C; margin-top:4px;'>總完成數</div></div>",
        unsafe_allow_html=True,
    )
    s4.markdown(
        f"<div style='text-align:center; padding-top:12px;'>"
        f"<div style='font-size:32px; font-weight:800; color:#FFA940; line-height:1.1;'>"
        f"{max_streak_all}<span style='font-size:16px; color:#8C8C8C;'> 天</span></div>"
        f"<div style='font-size:13px; color:#8C8C8C; margin-top:4px;'>最高連續</div></div>",
        unsafe_allow_html=True,
    )

st.divider()

# --- 3. 習慣打卡操作區塊 ---
st.header("習慣打卡")

with st.form("add_habit_form", clear_on_submit=True):
    habit_input = st.text_input("新增或打卡習慣名稱", placeholder="例如：每天喝水 2000ml")
    check_btn = st.form_submit_button("今日打卡")
    if check_btn:
        clean_habit = habit_input.strip()
        if not clean_habit:
            st.warning("請輸入習慣名稱，不可為空白。")
        else:
            check_in_habit(clean_habit, date.today())
            st.success(f"「{clean_habit}」今日打卡完成！")
            st.rerun()

if habit_stats_all:
    for habit_name, info in habit_stats_all.items():
        h_c1, h_c2, h_c3 = st.columns([0.5, 0.25, 0.25])
        h_c1.write(f"**{habit_name}**")
        h_c2.write(f"連續：{info.get('current_streak', 0)} 天")
        if h_c3.button("今日打卡", key=f"checkin_{habit_name}"):
            check_in_habit(habit_name, date.today())
            st.rerun()

st.divider()

# --- 4. 待辦事項操作區塊 ---
st.header("待辦事項")

with st.form("add_task_form", clear_on_submit=True):
    title = st.text_input("任務名稱", placeholder="例如：完成程式設計作業")
    c1, c2 = st.columns(2)
    due_date = c1.date_input("截止日期", value=date.today())
    priority = c2.selectbox("優先級", ["高", "中", "低"], index=1)
    submitted = st.form_submit_button("新增任務")

    if submitted:
        clean_title = title.strip()
        if not clean_title:
            st.warning("請先輸入任務名稱，不可為空白。")
        else:
            add_task(clean_title, due_date.strftime("%Y-%m-%d"), priority)
            st.success("已新增任務！")
            st.rerun()

tasks = load_tasks()
if not tasks:
    st.info("目前沒有待辦事項，先新增一筆試試看吧！")
else:
    grouped = categorize_tasks(tasks)
    tasks_changed = False

    for group_name in ["已逾期", "今天", "本週", "之後"]:
        group_items = grouped.get(group_name, [])
        if not group_items:
            continue
        st.subheader(f"{group_name}（{len(group_items)}）")
        for item in group_items:
            row_c1, row_c2, row_c3 = st.columns([0.65, 0.2, 0.15])
            checked = row_c1.checkbox(
                f"[{item.get('priority', '中')}] {item['title']}（截止：{item['due_date']}）",
                value=bool(item.get("completed", False)),
                key=f"chk_{item['id']}",
            )
            if checked != bool(item.get("completed", False)):
                for t in tasks:
                    if t["id"] == item["id"]:
                        t["completed"] = checked
                        tasks_changed = True

            row_c2.caption("已完成" if checked else "進行中")
            if row_c3.button("刪除", key=f"del_{item['id']}"):
                tasks = [t for t in tasks if t["id"] != item["id"]]
                tasks_changed = True

    if tasks_changed:
        for idx, t in enumerate(tasks, start=1):
            t["id"] = str(idx)
        save_tasks(tasks)
        st.rerun()