---
name: weather-report
description: "Generate structured daily weather reports for specific locations in Chinese. Use when: user asks for weather播报, weather report, daily weather summary, or formatted weather output with time-of-day breakdowns. Supports Beijing Changping and other locations via wttr.in. NOT for: historical weather data, severe weather alerts, or multi-city comparison."
---

# Weather Report Skill

Generate formatted daily weather reports in Chinese with consistent structure.

## Output Format

Always use this exact format:

```
{城市} · {M月D日}（{星期}）天气

🌤 当前：{天气状况}，{温度}°C，{风向} {风速}，湿度{湿度}%

今日时段预报：

• 上午：{天气}，{温度}°C，{风力描述}
• 中午：{天气}，{温度}°C，{风力描述}
• 傍晚：{天气}，{温度}°C，{风力描述}
• 夜间：{天气}，{温度}°C，{风力描述}

{降水描述}，全天{降水概率}%降雨概率。

───

未来两天：

• {星期N}：{天气}，{最低}–{最高}°C，{补充说明}
• {星期N+1}：{天气}，{最低}–{最高}°C，{补充说明}

{今日总结}
```

## Field Rules

### Weather Condition Mapping
- wttr.in "Sunny" / "Clear" → 晴天/晴朗
- wttr.in "Partly cloudy" → 多云
- wttr.in "Cloudy" → 阴
- wttr.in "Rain" / "Light rain" → 小雨
- wttr.in "Overcast" → 阴天
- wttr.in "Mist" / "Fog" → 雾

### Wind Description
- < 10 km/h → 微风
- 10-20 km/h → 轻风
- 20-30 km/h → 风力较大
- > 30 km/h → 风大，注意防风

### Precipitation
- 0mm → "无降水，全天0%降雨概率"
- > 0mm → "有降水，全天{X}%降雨概率"

## Data Source

Use wttr.in with JSON format:
```bash
curl -s "https://wttr.in/{location}?format=j1&lang=zh"
```

Extract fields:
- `current_condition[0]` for current weather
- `weather[0].hourly` for time-of-day forecasts (09:00, 12:00, 18:00, 21:00)
- `weather[1]` and `weather[2]` for next two days

## Example Output

北京昌平 · 4月26日（周日）天气

🌤 当前：多云，17°C，南风 4mph，湿度83%

今日时段预报：

• 上午：多云，21°C，微风
• 中午：多云，24°C，微风
• 傍晚：晴，22°C，微风
• 夜间：晴，17°C，微风

无降水，全天0%降雨概率。

───

未来两天：

• 周一：晴，16–20°C，午后风力较大（24–28mph），注意防风
• 周二：晴，15–19°C，风力减弱，天气舒适

今天云较多但无雨，傍晚转晴。周一风大，出门注意。

## Scripts

- `scripts/generate_report.py` — Generate formatted weather report from wttr.in data
