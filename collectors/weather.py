import requests
import json
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class WeatherCollector:
    """Coleta previsão do tempo usando Open-Meteo (gratuito)"""

    def __init__(self, latitude, longitude, city_name):
        self.latitude = latitude
        self.longitude = longitude
        self.city_name = city_name
        self.base_url = "https://api.open-meteo.com/v1/forecast"

    def get_forecast(self):
        """Obtém previsão do tempo para os próximos 7 dias"""
        try:
            params = {
                "latitude": self.latitude,
                "longitude": self.longitude,
                "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max",
                "temperature_unit": "celsius",
                "wind_speed_unit": "kmh",
                "precipitation_unit": "mm",
                "timezone": "America/Sao_Paulo",
                "language": "pt"
            }

            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            forecast_data = {
                "city": self.city_name,
                "updated_at": datetime.now().isoformat(),
                "forecast": []
            }

            daily = data.get("daily", {})
            dates = daily.get("time", [])
            temps_max = daily.get("temperature_2m_max", [])
            temps_min = daily.get("temperature_2m_min", [])
            precip = daily.get("precipitation_sum", [])
            wind = daily.get("wind_speed_10m_max", [])
            weather_codes = daily.get("weather_code", [])

            # Apenas os próximos 7 dias
            for i in range(min(7, len(dates))):
                forecast_data["forecast"].append({
                    "date": dates[i],
                    "day_of_week": self._get_day_name(dates[i]),
                    "temp_max": temps_max[i],
                    "temp_min": temps_min[i],
                    "precipitation": precip[i],
                    "wind_speed": wind[i],
                    "description": self._interpret_weather_code(weather_codes[i])
                })

            logger.info(f"Previsão do tempo coletada com sucesso para {self.city_name}")
            return forecast_data

        except Exception as e:
            logger.error(f"Erro ao coletar previsão do tempo: {e}")
            return None

    def _get_day_name(self, date_string):
        """Converte data para nome do dia da semana"""
        date_obj = datetime.strptime(date_string, "%Y-%m-%d")
        days = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
        return days[date_obj.weekday()]

    def _interpret_weather_code(self, code):
        """Interpreta código WMO para descrição do tempo"""
        weather_descriptions = {
            0: "Céu limpo",
            1: "Céu limpo",
            2: "Parcialmente nublado",
            3: "Nublado",
            45: "Névoa",
            48: "Névoa",
            51: "Chuva leve",
            53: "Chuva moderada",
            55: "Chuva forte",
            61: "Chuva leve",
            63: "Chuva moderada",
            65: "Chuva forte",
            71: "Neve leve",
            73: "Neve moderada",
            75: "Neve forte",
            80: "Chuva com solavancos",
            81: "Chuva forte com solavancos",
            82: "Chuva muito forte",
            85: "Neve com solavancos",
            86: "Neve muito forte",
            95: "Tempestade",
            96: "Tempestade com granizo",
            99: "Tempestade com granizo forte"
        }
        return weather_descriptions.get(code, "Condição desconhecida")
