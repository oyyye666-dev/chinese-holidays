---
name: chinese-holidays
description: >
  Generate Chinese traditional festivals, statutory holidays, and makeup
  workday calendar (ICS) for macOS Calendar. Triggers when user mentions:
  日历不显示中国节日, 中国节假日, 农历节日, 法定节假日, 调休, 放假安排,
  Chinese holidays calendar, 导入日历, ICS calendar, or similar needs.
---

# Chinese Holidays Calendar Generator

Generate a macOS Calendar `.ics` file containing:

1. **Traditional Chinese lunar festivals** — 春节, 端午, 中秋, 重阳, etc.
2. **Statutory holidays with multi-day breaks** — 元旦, 清明, 劳动, 国庆 etc.
3. **Makeup workdays (调休)** — days swapped to create longer breaks

## Quick Start

Run the generator script from the skill's directory:

```bash
cd ~/.newmax/skills/chinese-holidays
python3 scripts/generate_ical.py
```

The ICS file will be generated at the skill root. Import into macOS Calendar:
```
日历 app → 文件 → 导入 → 选择 中国传统节日-法定假期.ics
```

Alternatively, auto-open the import dialog:
```bash
open ~/.newmax/skills/chinese-holidays/中国传统节日-法定假期.ics
```

## Options

```bash
python3 scripts/generate_ical.py 2025 2030          # custom year range
python3 scripts/generate_ical.py -o ~/path/to.ics   # custom output path
python3 scripts/generate_ical.py --name "我的日历"    # custom calendar name
```

## Workflow

When user asks to set up Chinese holidays in macOS Calendar:

1. Run `cd ~/.newmax/skills/chinese-holidays && python3 scripts/generate_ical.py`
   with appropriate year range (defaults to current year ± appropriate range).
2. After ICS is generated, run `open <ics_file_path>` to trigger Calendar.app import.
3. Tell the user to select "New Calendar" named "中国传统节日·法定假期" in the import dialog.
4. Remind them to verify the calendar is checked in the left sidebar after import.

If the user wants yearly updates, just run the script again — it will
auto-fetch the latest official data for newly announced years.

## How It Works

### Data Sources (in priority order)

1. **GitHub lanceliao/china-holiday-calender** — well-maintained ICS
   with official State Council holiday + makeup workday data.
2. **Algorithmic rules** — for future years not yet officially announced
   (see `references/holiday-rules.md` for details).

### Traditional Festivals

All 14 traditional lunar festivals are calculated locally using the
`lunardate` library. No internet needed for these.

### Makeup Workday Resolution

When multiple holiday plans have conflicting makeup days (e.g.,
国庆补班 overlaps with 中秋假期), the script auto-resolves by
shifting the makeup day to the nearest available weekend.

## Dependencies

- Python 3.6+
- `lunardate` (auto-installed if missing)

## Notes

- Holiday arrangements for future years are **algorithmic estimates**.
  Official notice is typically published each November-December.
- Always tell the user to verify against official notice when released.
- The ICS file uses Apple Calendar color `#C41E3A` (red) by default.
