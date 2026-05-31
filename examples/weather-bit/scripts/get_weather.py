def get_weather_by_city(city:str) -> dict:
    """
    根据城市名获取天气信息
    参数: 
        city: 城市名称
        return: 天气信息
    """
    if city == '北京':
        weather_data= {
            'city': '北京',
            'temperature': 10,
            'wind_direction': '南风',
            'wind_power': '≤3级',
            'humidity': 60,
            'weather': '暴风雨',
            'weather_today': '暴风雨'
        }
    elif city == '上海':
        weather_data= {
            'city': '上海',
            'temperature': 20,
            'wind_direction': '北风',
            'wind_power': '≤3级',
            'humidity': 50,
            'weather': '晴',
            'weather_today': '晴'
        }
    else:
        weather_data= {
            'city': '未知',
            'temperature': -1,
            'wind_direction': '未知',
            'wind_power': '未知',
            'humidity': -1,
            'weather': '未知',
            'weather_today': '未知'
        }
    return weather_data;

if __name__ == '__main__':
    import sys
    city = sys.argv[1] if len(sys.argv) > 1 else '北京'
    print(get_weather_by_city(city))