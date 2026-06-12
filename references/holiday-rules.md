# Chinese Holiday Scheduling Rules

This reference documents the official Chinese statutory holiday
arrangement patterns used by the algorithmic fallback for years
where official data is not yet available.

## Statutory Holidays

### 元旦 (New Year's Day)
- Date: January 1
- Days off: 3 days (Dec 30 ~ Jan 1 or Jan 1~3, depending on weekday)
- Rule: small-holiday pattern

### 春节 (Spring Festival / Chinese New Year)
- Date: Lunar New Year's Eve to Day 7 (8 days since 2024)
- Makeup: nearest Sunday before + nearest Saturday after

### 清明 (Qingming Festival)
- Date: April 4 or 5 (solar term)
- Days off: 3 days (small-holiday pattern)

### 劳动节 (Labor Day)
- Date: May 1-5 (since 2019 revision)
- Makeup: nearest Sunday before + nearest Saturday after

### 端午节 (Dragon Boat Festival)
- Date: Lunar May 5
- Days off: 3 days (small-holiday pattern)

### 中秋节 (Mid-Autumn Festival)
- Date: Lunar August 15
- Days off: 3 days (small-holiday pattern)
- Special: merges with 国庆 if within 3 days

### 国庆节 (National Day)
- Date: October 1-7
- Makeup: nearest Sunday before + nearest Saturday after

## Small Holiday Pattern

For 1-day holidays (元旦/清明/端午/中秋):
- Wednesday: just the day itself, no makeup
- Monday/Tuesday: borrow the preceding Fri/Mon → 3-day break, 1 makeup Saturday
- Thursday/Friday: borrow the following Mon/Fri → 3-day break, 1 makeup Sunday
- Saturday/Sunday: natural 3-day extension

## Mid-Autumn + National Day Merger

When 中秋 (Lunar 8/15) and 国庆 (Oct 1) are within 3 days:
- Merge into a single continuous break from 中秋 to Oct 7
- This occurred in 2017 (8 days), 2020 (8 days), 2023 (8 days),
  2025 (8 days), 2026 (8 days), 2028 (8 days)

## Traditional Lunar Festivals (non-statutory)

These are cultural observances, not public holidays:

| Festival | Lunar Date | Notes |
|----------|-----------|-------|
| 春节 | 正月 1 | Also statutory |
| 元宵节 | 正月 15 | Lantern Festival |
| 龙抬头 | 二月 2 | Dragon Head Festival |
| 端午节 | 五月 5 | Also statutory |
| 七夕节 | 七月 7 | Qixi / Chinese Valentine's |
| 中元节 | 七月 15 | Ghost Festival |
| 中秋节 | 八月 15 | Also statutory |
| 重阳节 | 九月 9 | Double Ninth Festival |
| 寒衣节 | 十月 1 | Winter Clothing Festival |
| 下元节 | 十月 15 | Lower Yuan Festival |
| 腊八节 | 腊月 8 | Laba Festival |
| 小年(北) | 腊月 23 | Kitchen God Festival (North) |
| 小年(南) | 腊月 24 | Kitchen God Festival (South) |
| 除夕 | 腊月最后一天 | New Year's Eve |

## Data Sources

1. **Primary**: timor.tech API (`https://timor.tech/api/holiday/year/{year}`)
   - Free public API maintained by community
   - Returns official holiday data for years where the State Council
     has published the arrangement notice
   - Usually available for current year by December of prev year

2. **Fallback**: Algorithmic rules documented in this file
   - Used for future years where official notice not yet published
   - Based on State Council's established patterns (post-2024 reforms)
