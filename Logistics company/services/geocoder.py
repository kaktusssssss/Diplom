# services/geocoder.py
import requests
from math import radians, sin, cos, sqrt, atan2


class YandexGeocoder:
    def __init__(self, api_key):
        self.api_key = api_key
        self.cache = {}

    def get_coordinates(self, address):
        """Получить координаты по адресу"""
        if address in self.cache:
            return self.cache[address]

        # ПРАВИЛЬНЫЙ URL
        url = "https://geocode-maps.yandex.ru/1.x/"
        params = {
            'apikey': self.api_key,
            'geocode': address,
            'format': 'json',
            'results': 1
        }

        try:
            print(f"🔍 Запрос: {url}?geocode={address}")
            response = requests.get(url, params=params, timeout=5)

            if response.status_code != 200:
                print(f"Ошибка HTTP: {response.status_code}")
                return None

            data = response.json()

            # Путь к координатам
            try:
                pos = data['response']['GeoObjectCollection']['featureMember'][0]['GeoObject']['Point']['pos']
                lon, lat = map(float, pos.split())
                result = (lat, lon)
                self.cache[address] = result
                print(f"✅ {address}: {lat}, {lon}")
                return result
            except (KeyError, IndexError) as e:
                print(f"❌ Адрес не найден: {address}")
                return None

        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return None

    def calculate_distance(self, from_address, to_address):
        """Рассчитать расстояние"""
        from_coords = self.get_coordinates(from_address)
        to_coords = self.get_coordinates(to_address)

        if not from_coords or not to_coords:
            return None

        lat1, lon1 = from_coords
        lat2, lon2 = to_coords
        R = 6371

        dlat = radians(lat2 - lat1)
        dlon = radians(lon2 - lon1)
        a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
        c = 2 * atan2(sqrt(a), sqrt(1 - a))

        distance = R * c
        print(f"📏 Расстояние: {int(distance)} км")
        return int(distance)