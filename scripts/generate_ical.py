#!/usr/bin/env python3
"""
Chinese Holidays Calendar ICS Generator
=======================================
Generates a macOS Calendar .ics file with:
  1. Traditional Chinese lunar festivals (春节, 端午, 中秋, etc.)
  2. Statutory public holidays with multi-day breaks
  3. Makeup workdays (调休上班)

Data source strategy (in priority order):
  1. lanceliao/china-holiday-calender GitHub ICS
     → well-maintained official holiday + makeup data published
       by the State Council each year
  2. Algorithmic 推算
     → rule-based fallback for future years not yet officially announced

Usage:
  python3 generate_ical.py                  # Current year ±5
  python3 generate_ical.py 2025 2036        # Custom year range
  python3 generate_ical.py -o ~/path.ics    # Custom output path
"""

import argparse
import os
import re
import sys
import urllib.request
import urllib.error
from datetime import date, timedelta
from typing import Dict, List, Optional, Set, Tuple

# ── Auto-install lunardate ──
try:
    import lunardate
except ImportError:
    import subprocess
    print("⚠️  正在安装 lunardate...", flush=True)
    subprocess.check_call([sys.executable, "-m", "pip", "install", "lunardate", "-q"])
    import lunardate


# ====================================================================
#  PART 1: Fetch official holiday data from GitHub ICS
# ====================================================================

GITHUB_ICS_URL = (
    "https://raw.githubusercontent.com/lanceliao/"
    "china-holiday-calender/master/holidayCal.ics"
)

# Cached parsed data: {year: {"holidays": set of dates, "makeup": set of dates}}
_official_data_cache: Optional[Dict[int, Dict[str, Set[date]]]] = None


def _fetch_github_ics() -> Optional[str]:
    """Download the official ICS file from GitHub. Returns raw text or None."""
    try:
        req = urllib.request.Request(GITHUB_ICS_URL, headers={
            "User-Agent": "Newmax-ChineseHolidays/1.0"
        })
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.read().decode("utf-8")
    except Exception as e:
        print(f"   ⚠️  无法获取官方数据: {e}", flush=True)
        return None


def parse_github_ics(ics_text: str) -> Dict[int, Dict[str, Set[date]]]:
    """
    Parse the GitHub ICS file into structured data.

    Returns {year: {"holidays": set(dates), "makeup": set(dates)}}

    The ICS uses CATEGORIES to distinguish:
      - "休假" or "Holidays" → holiday (放假)
      - "补班" or "Workdays" → makeup workday (调休上班)
      - "传统节日" → traditional (we skip these, calculate our own)
    """
    result: Dict[int, Dict[str, Set[date]]] = {}

    # Extract VEVENT blocks
    events = re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", ics_text, re.DOTALL)

    for event in events:
        # Extract DTSTART
        dt_match = re.search(r"DTSTART(?:;VALUE=DATE)?:(\d{8})", event)
        if not dt_match:
            continue
        dt_str = dt_match.group(1)
        try:
            dt = date(int(dt_str[:4]), int(dt_str[4:6]), int(dt_str[6:8]))
        except ValueError:
            continue

        year = dt.year
        if year not in result:
            result[year] = {"holidays": set(), "makeup": set()}

        # Extract CATEGORIES
        cat_match = re.search(r"CATEGORIES:(.+)", event)
        categories = cat_match.group(1) if cat_match else ""
        # Extract SUMMARY (fallback)
        summary_match = re.search(r"SUMMARY:(.+)", event)
        summary = summary_match.group(1) if summary_match else ""

        # Classify
        cat_lower = categories.lower()
        sum_lower = summary.lower()

        # Skip traditional festivals from external source (we calculate our own)
        if "传统" in categories:
            continue

        is_makeup = (
            "补班" in categories
            or "workday" in cat_lower
            or "补班" in summary
            or "上班" in summary
        )

        if is_makeup:
            result[year]["makeup"].add(dt)
        else:
            result[year]["holidays"].add(dt)

    return result


def get_official_data() -> Dict[int, Dict[str, Set[date]]]:
    """Get parsed official holiday data, with caching."""
    global _official_data_cache
    if _official_data_cache is not None:
        return _official_data_cache

    print("   📡 从 GitHub 获取官方放假调休数据...", flush=True)
    ics_text = _fetch_github_ics()
    if ics_text:
        _official_data_cache = parse_github_ics(ics_text)
        if _official_data_cache:
            years = sorted(_official_data_cache.keys())
            print(f"   ✅ 获取成功，覆盖年份: {years[0]}-{years[-1]}", flush=True)
        else:
            _official_data_cache = {}
            print("   ⚠️  解析失败，将使用算法推算", flush=True)
    else:
        _official_data_cache = {}
        print("   ⚠️  获取失败，将全部使用算法推算", flush=True)

    return _official_data_cache


# ====================================================================
#  PART 2: Lunar Festival Calculation
# ====================================================================

LUNAR_FESTIVALS: List[Tuple[str, int, int]] = [
    ("春节",   1,  1),
    ("元宵节", 1, 15),
    ("龙抬头", 2,  2),
    ("端午节", 5,  5),
    ("七夕节", 7,  7),
    ("中元节", 7, 15),
    ("中秋节", 8, 15),
    ("重阳节", 9,  9),
    ("寒衣节", 10,  1),
    ("下元节", 10, 15),
    ("腊八节", 12,  8),
]

LUNAR_SINGLE: List[Tuple[str, int, int]] = [
    ("小年（北方）", 12, 23),
    ("小年（南方）", 12, 24),
]


def lunar_to_solar(year: int, month: int, day: int) -> Optional[date]:
    try:
        return lunardate.LunarDate(year, month, day).toSolarDate()
    except (ValueError, OverflowError):
        return None


def get_chuxi(cj: date) -> date:
    return cj - timedelta(days=1)


def get_qingming(year: int) -> date:
    base = date(2020, 4, 4)
    delta = timedelta(days=0)
    for y in range(2020, year):
        delta += timedelta(days=366 if (y % 4 == 0 and y % 100 != 0) or (y % 400 == 0) else 365)
    approx = base + delta
    for d in [-1, 0, 1]:
        dt = approx + timedelta(days=d)
        if dt.month == 4 and 4 <= dt.day <= 6:
            return dt
    return approx


# ====================================================================
#  PART 3: Algorithmic fallback for years without official data
# ====================================================================

HolidayPlan = Tuple[str, List[date], List[date]]


def _makeup_for_range(off: List[date]) -> List[date]:
    m = []
    ps = off[0]
    while ps.weekday() != 6:
        ps -= timedelta(days=1)
    if ps not in off:
        m.append(ps)
    ns = off[-1]
    while ns.weekday() != 5:
        ns += timedelta(days=1)
    if ns not in off:
        m.append(ns)
    return m


def plan_small(name: str, base: date) -> HolidayPlan:
    w = base.weekday()
    cand = [base]
    if w == 2:
        pass
    elif w == 0:
        cand = [base - timedelta(days=2), base - timedelta(days=1), base]
    elif w == 1:
        cand = [base - timedelta(days=2), base - timedelta(days=1), base]
    elif w == 3:
        cand = [base, base + timedelta(days=1), base + timedelta(days=2)]
    elif w == 4:
        cand = [base, base + timedelta(days=1), base + timedelta(days=2)]
    elif w == 5:
        cand = [base, base + timedelta(days=1), base + timedelta(days=2)]
    elif w == 6:
        cand = [base - timedelta(days=1), base, base + timedelta(days=1)]
    off = sorted(set(cand))
    mk = []
    for d in off:
        if d != base and d.weekday() < 5:
            for o in [1, 2, 3, -1, -2, -3]:
                c = d + timedelta(days=o)
                if c.weekday() >= 5 and c not in off:
                    mk.append(c)
                    break
    mk = sorted(set(mk))[:2]
    rng = f"{off[0].month}/{off[0].day}-{off[-1].month}/{off[-1].day}"
    return (f"{name}（{rng}）", off, mk)


def plan_chunjie(year: int) -> HolidayPlan:
    cj = lunar_to_solar(year, 1, 1)
    if not cj:
        return ("春节", [], [])
    cx = get_chuxi(cj)
    off = [cx + timedelta(days=i) for i in range(8)]
    name = f"春节（{cx.month}/{cx.day}-{off[-1].month}/{off[-1].day}）"
    return (name, off, _makeup_for_range(off))


def plan_laodong(year: int) -> HolidayPlan:
    off = [date(year, 5, d) for d in range(1, 6)]
    return ("劳动节（5/1-5/5）", off, _makeup_for_range(off))


def plan_guoqing(year: int) -> HolidayPlan:
    off = [date(year, 10, d) for d in range(1, 8)]
    return ("国庆节（10/1-10/7）", off, _makeup_for_range(off))


def build_algorithmic_plans(year: int) -> List[HolidayPlan]:
    plans: List[Optional[HolidayPlan]] = [
        plan_small("元旦", date(year, 1, 1)),
    ]

    cj = plan_chunjie(year)
    if cj[1]:
        plans.append(cj)

    plans.append(plan_small("清明", get_qingming(year)))
    plans.append(plan_laodong(year))

    dw = lunar_to_solar(year, 5, 5)
    if dw:
        plans.append(plan_small("端午", dw))

    zq = lunar_to_solar(year, 8, 15)
    if zq:
        gap = (date(year, 10, 1) - zq).days
        if gap <= 3:
            # Merge
            end = date(year, 10, 7)
            off = [zq + timedelta(days=i) for i in range((end - zq).days + 1)]
            name = f"中秋·国庆（{zq.month}/{zq.day}-10/7）"
            plans.append((name, off, _makeup_for_range(off)))
        else:
            plans.append(plan_small("中秋", zq))
            plans.append(plan_guoqing(year))
    else:
        plans.append(plan_guoqing(year))

    return [p for p in plans if p and p[1]]


# ====================================================================
#  PART 4: ICS Generation
# ====================================================================

def _escape_ics(s: str) -> str:
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def generate_ics(
    start: int, end: int,
    cal_name: str = "中国传统节日·法定假期",
    cal_color: str = "#C41E3A",
) -> Tuple[str, dict]:
    """Generate complete ICS calendar file."""

    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Newmax//Chinese Festivals & Holidays//CN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"X-WR-CALNAME:{_escape_ics(cal_name)}",
        "X-WR-TIMEZONE:Asia/Shanghai",
        f"X-APPLE-CALENDAR-COLOR:{cal_color}",
    ]

    uid = [0]

    def add(dt: date, summary: str, cat: str):
        uid[0] += 1
        u = f"nm{uid[0]:04d}-{dt.isoformat()}@newmax"
        lines.extend([
            "BEGIN:VEVENT",
            f"DTSTART;VALUE=DATE:{dt.strftime('%Y%m%d')}",
            f"DTEND;VALUE=DATE:{(dt + timedelta(days=1)).strftime('%Y%m%d')}",
            f"SUMMARY:{_escape_ics(summary)}",
            f"UID:{u}",
            f"DTSTAMP:{date.today().strftime('%Y%m%d')}T000000Z",
            f"CATEGORIES:{_escape_ics(cat)}",
            "TRANSP:TRANSPARENT",
            "END:VEVENT",
        ])

    official_data = get_official_data()
    stats = {"api_years": 0, "algo_years": 0}

    for year in range(start, end + 1):
        # ── Traditional lunar festivals (always local) ──
        for name, m, d in LUNAR_FESTIVALS:
            sd = lunar_to_solar(year, m, d)
            if sd:
                add(sd, name, "中国传统节日")
        for name, m, d in LUNAR_SINGLE:
            sd = lunar_to_solar(year, m, d)
            if sd:
                add(sd, name, "中国传统节日")
        cj_sd = lunar_to_solar(year, 1, 1)
        if cj_sd:
            add(get_chuxi(cj_sd), "除夕", "中国传统节日")
        add(get_qingming(year), "清明", "中国传统节日")

        # ── Statutory holidays + makeup ──
        if year in official_data:
            stats["api_years"] += 1
            data = official_data[year]
            # Holidays (official)
            for dt in sorted(data.get("holidays", set())):
                add(dt, "📅 放假", "法定假日")
            # Makeup workdays (official)
            for dt in sorted(data.get("makeup", set())):
                add(dt, "⚠️ 调休上班", "调休上班")
        else:
            stats["algo_years"] += 1
            for pname, off, mk in build_algorithmic_plans(year):
                for d in off:
                    add(d, f"📅 放假·{pname}", "法定假日")
                for d in mk:
                    add(d, f"⚠️ 调休上班·{pname}", "调休上班")

    lines.append("END:VCALENDAR")
    text = "\r\n".join(lines)

    stats["total"] = text.count("BEGIN:VEVENT")
    stats["trad"] = text.count("CATEGORIES:中国传统节日")
    stats["holiday"] = text.count("CATEGORIES:法定假日")
    stats["makeup"] = text.count("CATEGORIES:调休上班")
    return text, stats


# ====================================================================
#  PART 5: Main
# ====================================================================

def main():
    parser = argparse.ArgumentParser(
        description="生成中国节假日日历 ICS 文件，可导入 macOS 日历",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python3 generate_ical.py                        # 当前年前后各5年
  python3 generate_ical.py 2025 2030              # 指定年份
  python3 generate_ical.py -o ~/Downloads/cal.ics # 指定输出
        """
    )
    parser.add_argument("start_year", nargs="?", type=int, help="起始年份")
    parser.add_argument("end_year", nargs="?", type=int, help="结束年份")
    parser.add_argument("-o", "--output", type=str, help="输出文件路径")
    parser.add_argument("--name", type=str, default="中国传统节日·法定假期", help="日历名称")
    parser.add_argument("--color", type=str, default="#C41E3A", help="日历颜色")

    args = parser.parse_args()
    today = date.today()

    start = args.start_year or (today.year - 1)
    end = args.end_year or (today.year + 3)
    if start > end:
        start, end = end, start

    print(f"🔍 中国节假日日历生成器")
    print(f"📆 年份范围: {start} ~ {end}")
    print(f"📡 数据源: GitHub lanceliao/china-holiday-calender（官方） + 本地推算（未公布年份）")
    print()

    text, stats = generate_ics(start, end, args.name, args.color)

    # Output path
    out = os.path.expanduser(args.output) if args.output else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "../../../中国传统节日-法定假期.ics"
    )
    out = os.path.abspath(out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)

    print(f"✅ 文件: {out}")
    print(f"📊 总计 {stats['total']} 个事件:")
    print(f"   ├─ 🏮 传统节日: {stats['trad']} 个")
    print(f"   ├─ 📅 法定放假: {stats['holiday']} 个")
    print(f"   └─ ⚠️  调休上班: {stats['makeup']} 个")
    if stats['api_years']:
        print(f"📡 {stats['api_years']} 年使用官方数据")
    if stats['algo_years']:
        print(f"🧮 {stats['algo_years']} 年使用算法推算（官方尚未公布）")

    # Quick current-year overview
    curr = today.year
    if start <= curr <= end:
        print(f"\n📋 {curr} 年概览：")
        od = get_official_data()
        if curr in od:
            hs = sorted(od[curr].get("holidays", set()))
            ms = sorted(od[curr].get("makeup", set()))
            print(f"   放假 {len(hs)} 天: {hs[0].strftime('%m/%d')} ~ {hs[-1].strftime('%m/%d')}")
            if ms:
                print(f"   调休 {len(ms)} 天: {', '.join(d.strftime('%m/%d') for d in ms)}")
        else:
            for pname, off, mk in build_algorithmic_plans(curr):
                offs = f"{off[0].strftime('%m/%d')}-{off[-1].strftime('%m/%d')}"
                mks = ", ".join(d.strftime("%m/%d(%a)") for d in mk) if mk else "无"
                print(f"   {pname}: 放假 {offs}  补班 {mks}")

    print(f"\n💡 下一步: open '{out}'  # 双击导入 macOS 日历")
    return 0


if __name__ == "__main__":
    sys.exit(main())
