#!/usr/bin/env python3
"""
Weather Report Generator
Generates formatted Chinese weather reports from wttr.in data
"""

import json
import sys
import datetime
import urllib.request
import urllib.parse

def fetch_weather(location):
    """Fetch weather data from wttr.in"""
    encoded_location = urllib.parse.quote(location)
    url = f"https://wttr.in/{encoded_location}?format=j1&lang=zh"
    
    try:
        with urllib.request.urlopen(url, timeout=15) as response:
            return json.loads(response.read().decode('utf-8'))
    except Exception as e:
        print(f"Error fetching weather: {e}", file=sys.stderr)
        return None

def translate_condition(condition_en):
    """Translate English weather condition to Chinese"""
    mapping = {
        'Sunny': '晴天',
        'Clear': '晴朗',
        'Partly cloudy': '多云',
        'Cloudy': '阴',
        'Overcast': '阴天',
        'Light rain': '小雨',
        'Rain': '雨',
        'Mist': '雾',
        'Fog': '雾',
        'Snow': '雪',
        'Thunderstorm': '雷阵雨',
    }
    return mapping.get(condition_en, condition_en)

def describe_wind(speed_kmph):
    """Describe wind speed in Chinese"""
    if speed_kmph < 10:
        return '微风'
    elif speed_kmph < 20:
        return '轻风'
    elif speed_kmph < 30:
        return '风力较大'
    else:
        return '风大，注意防风'

def get_hourly_data(hourly_list, target_hour):
    """Get weather data for specific hour"""
    for h in hourly_list:
        hour = int(h['time']) // 100
        if hour == target_hour:
            return h
    # Fallback to nearest hour
    return hourly_list[target_hour // 3] if target_hour // 3 < len(hourly_list) else hourly_list[-1]

def generate_report(location, data=None):
    """Generate formatted weather report"""
    if data is None:
        data = fetch_weather(location)
    
    if not data:
        return "无法获取天气数据"
    
    current = data['current_condition'][0]
    weather = data['weather']
    
    # Current date info
    today = datetime.datetime.now()
    date_str = f"{today.month}月{today.day}日"
    weekdays = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    weekday = weekdays[today.weekday()]
    
    # Current conditions
    temp_c = current['temp_C']
    condition = translate_condition(current['weatherDesc'][0]['value'])
    wind_speed = current['windspeedKmph']
    humidity = current['humidity']
    
    # Time-of-day forecast
    hourly = weather[0]['hourly']
    morning = get_hourly_data(hourly, 9)
    noon = get_hourly_data(hourly, 12)
    evening = get_hourly_data(hourly, 18)
    night = get_hourly_data(hourly, 21)
    
    # Precipitation
    precip = weather[0]['hourly'][0].get('precipMM', '0')
    precip_prob = weather[0]['hourly'][0].get('chanceofrain', '0')
    
    if float(precip) == 0:
        precip_desc = f"无降水，全天{precip_prob}%降雨概率"
    else:
        precip_desc = f"有降水，全天{precip_prob}%降雨概率"
    
    # Next two days
    w1 = weather[1]
    w2 = weather[2]
    
    w1_weekday = weekdays[(today.weekday() + 1) % 7]
    w2_weekday = weekdays[(today.weekday() + 2) % 7]
    
    w1_condition = translate_condition(w1['hourly'][0]['weatherDesc'][0]['value'])
    w2_condition = translate_condition(w2['hourly'][0]['weatherDesc'][0]['value'])
    
    # Build report
    report = f"""{location} · {date_str}（{weekday}）天气

🌤 当前：{condition}，{temp_c}°C，{wind_speed}km/h风，湿度{humidity}%

今日时段预报：

• 上午：{translate_condition(morning['weatherDesc'][0]['value'])}，{morning['tempC']}°C，{describe_wind(int(morning['windspeedKmph']))}
• 中午：{translate_condition(noon['weatherDesc'][0]['value'])}，{noon['tempC']}°C，{describe_wind(int(noon['windspeedKmph']))}
• 傍晚：{translate_condition(evening['weatherDesc'][0]['value'])}，{evening['tempC']}°C，{describe_wind(int(evening['windspeedKmph']))}
• 夜间：{translate_condition(night['weatherDesc'][0]['value'])}，{night['tempC']}°C，{describe_wind(int(night['windspeedKmph']))}

{precip_desc}。

───

未来两天：

• {w1_weekday}：{w1_condition}，{w1['mintempC']}–{w1['maxtempC']}°C
• {w2_weekday}：{w2_condition}，{w2['mintempC']}–{w2['maxtempC']}°C
"""
    
    return report

if __name__ == '__main__':
    location = sys.argv[1] if len(sys.argv) > 1 else 'Beijing+Changping'
    print(generate_report(location))
