import os
import requests
import argparse
from dotenv import load_dotenv
from typing import Tuple, Optional, Dict


load_dotenv()

class WeatherService:
    def __init__(self) -> None:
        self.dadata_api_key = os.getenv('API_KEY_DADATA')
        self.dadata_secret_key = os.getenv('SECRET_KEY_DADATA')
        self.yandex_weather_api_key = os.getenv('API_KEY_YANDEX_WEATHER')
        self.weather_dict: Dict[str, str] = {
            "CLEAR": "Ясно",
            "PARTLY_CLOUDY": "Переменная облачность",
            "CLOUDY": "Облачно",
            "OVERCAST": "Пасмурно",
            "LIGHT_RAIN": "Небольшой дождь",
            "RAIN": "Дождь",
            "HEAVY_RAIN": "Сильный дождь",
            "SHOWERS": "Дождевые ливни",
            "SLEET": "Дождь со снегом",
            "LIGHT_SNOW": "Небольшой снег",
            "SNOW": "Снег",
            "SNOWFALL": "Снегопад",
            "HAIL": "Град",
            "THUNDERSTORM": "Гроза",
            "THUNDERSTORM_WITH_RAIN": "Гроза с дождем",
            "THUNDERSTORM_WITH_HAIL": "Гроза с градом"
        }

    def get_geo_city(self, city: str) -> Optional[Tuple[(float, float), str]]:
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'Authorization': f'Token {self.dadata_api_key}',
            'X-Secret': self.dadata_secret_key,
        }

        response = requests.post(
            'https://cleaner.dadata.ru/api/v1/clean/address',
            headers=headers,
            json=[city]
        )

        if response.status_code == 200:
            geo_data = response.json()
            if geo_data:
                return (geo_data[0]['geo_lat'], geo_data[0]['geo_lon']), geo_data[0]['result']
        return None

    def get_weather(self, lat: float, lon: float) -> Optional[Tuple[int, str]]:
        headers = {
            "X-Yandex-Weather-Key": self.yandex_weather_api_key
        }

        query = f"""{{
          weatherByPoint(request: {{ lat: {lat}, lon: {lon} }}) {{
            now {{
              temperature
              condition
            }}
          }}
        }}"""

        response = requests.post(
            'https://api.weather.yandex.ru/graphql/query',
            headers=headers,
            json={'query': query}
        )

        if response.status_code == 200:
            data = response.json().get('data', {}).get('weatherByPoint', {}).get('now', {})
            if data:
                return data.get('temperature'), self.weather_dict.get(data.get('condition'))
        return None


def main(city: str) -> None:
    weather_service = WeatherService()
    geo_data = weather_service.get_geo_city(city)

    if geo_data[0]:
        weather_info = weather_service.get_weather(*geo_data[0])
        if weather_info:
            temperature, condition = weather_info
            print(f'Погода по адресу: {geo_data[1]}')
            print(f"Температура: {temperature}°C, Погода: {condition}")
        else:
            print("Не удалось получить данные о погоде.")
    else:
        print("Некорректно введен город.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Получение погоды по городу.')
    parser.add_argument('city', type=str, help='Название города')
    args = parser.parse_args()

    main(args.city)
