# 🗓️ Chinese Holidays for macOS Calendar

一键解决 macOS 日历不显示中国传统节日、法定节假日和调休安排的问题。

## ✨ 功能

生成可直接导入 macOS 日历的 `.ics` 文件，包含三类事件：

| 类别 | 内容 | 示例 |
|------|------|------|
| 🏮 传统节日 | 14 个农历传统节日 | 春节、端午、中秋、重阳… |
| 📅 法定放假 | 带连休安排的全部法定假期 | 元旦 3 天、春节 8 天、国庆 7 天… |
| ⚠️ 调休上班 | 所有调休补班日 | 节前/节后的周末上班日 |

## 🚀 快速开始

### 1. 生成日历文件

```bash
python3 generate_ical.py
```

### 2. 导入 macOS 日历

```
日历 app → 文件 → 导入 → 选择"中国传统节日-法定假期.ics"
```

或直接双击 `.ics` 文件，在弹出的对话框中选择「新建日历」，命名为「中国传统节日·法定假期」。

### 3. 收工

左侧边栏勾选这个日历，你的 macOS 日历里就能看到全套中国节假日了。

## 📖 命令选项

```bash
# 指定年份范围
python3 generate_ical.py 2025 2036

# 指定输出路径
python3 generate_ical.py -o ~/Downloads/my-calendar.ics

# 自定义日历名称
python3 generate_ical.py --name "我的中国节日日历"
```

## 🧠 数据来源

| 优先级 | 来源 | 说明 |
|--------|------|------|
| 1 | [lanceliao/china-holiday-calender](https://github.com/lanceliao/china-holiday-calender) | 每年国务院公告发布后及时更新 |
| 2 | 算法推算 | 未公布年份根据国务院现行规则（2024+）自动推算 |

传统节日（春节、端午、中秋等）始终通过 `lunardate` 库本地计算，不依赖网络。

## 📋 覆盖内容

### 14 个传统节日
春节、元宵节、龙抬头、端午节、七夕节、中元节、中秋节、重阳节、寒衣节、下元节、腊八节、小年（北方）、小年（南方）、除夕

### 7 个法定假日（含连休）
元旦、春节、清明节、劳动节、端午节、中秋节、国庆节

### 调休补班
根据每年国务院发布的放假通知自动安排，算法推算年份也会自动生成合理的补班方案，并消解冲突（如中秋补班与国庆放假重叠时自动位移）。

## ⚠️ 注意事项

- 未来年份的放假安排为**算法推算**，国务院通常在每年 11~12 月公布次年放假方案
- 建议每年年底重新运行一次脚本，获取最新官方数据
- 旧年份的假日数据来源为第三方维护，不保证与历史实际安排 100% 一致

## 🔧 依赖

- Python 3.6+
- `lunardate`（首次运行自动安装）

## 🤖 在 AI 编程助手中使用

本项目同时是一个 AI 技能（skill），可以嵌入主流 AI 编程助手，让它自动帮你生成和导入日历。

### Claude Code

```bash
# 克隆到 Claude Code 技能目录
git clone https://github.com/oyyye666-dev/chinese-holidays.git ~/.claude/skills/chinese-holidays
```

之后在 Claude Code 中说「帮我在日历里导入中国节假日」即可。

### 牛马AI (Newmax)

```bash
# 方式一：技能市场安装
# 侧栏 → 雇佣牛马 → 搜索 chinese-holidays → 安装

# 方式二：手动安装
git clone https://github.com/oyyye666-dev/chinese-holidays.git ~/.newmax/skills/chinese-holidays
```

安装后在牛马AI 中说「帮我在日历里显示中国节日」即可自动触发。

### 其他 AI 助手 (Cursor / Windsurf / Copilot 等)

直接使用脚本即可，不依赖特定 AI 平台：

```bash
git clone https://github.com/oyyye666-dev/chinese-holidays.git
cd chinese-holidays
python3 scripts/generate_ical.py
open 中国传统节日-法定假期.ics
```

任何 AI 助手都可以通过执行脚本或直接导入 `.ics` 文件来完成操作。

## 📄 许可

MIT License
