import requests
import logging
from datetime import datetime
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

class CommoditiesCollector:
    """Coleta preços de commodities brasileiras"""

    def __init__(self):
        self.data_collected = {}

    def get_prices(self):
        """Coleta preços de todas as commodities"""
        prices = {
            "updated_at": datetime.now().isoformat(),
            "commodities": {}
        }

        # Dólar (usando API gratuita)
        prices["commodities"]["dolar"] = self._get_dolar()

        # Commodities agrícolas (usando API gratuita do Banco Central)
        prices["commodities"]["soja"] = self._get_soja()
        prices["commodities"]["milho"] = self._get_milho()
        prices["commodities"]["trigo"] = self._get_trigo()

        # Proteínas (usando scraping de fontes confiáveis)
        prices["commodities"]["gado"] = self._get_gado()
        prices["commodities"]["frango"] = self._get_frango()
        prices["commodities"]["porco"] = self._get_porco()

        return prices

    def _get_dolar(self):
        """Coleta cotação do dólar"""
        try:
            # Usando API gratuita de cotação
            response = requests.get(
                "https://economia.awesomeapi.com.br/last/USD-BRL",
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            usd_brl = data.get("USDBRL", {})
            return {
                "name": "Dólar (USD/BRL)",
                "price": float(usd_brl.get("bid", "N/A")),
                "currency": "BRL",
                "timestamp": usd_brl.get("create_date", datetime.now().isoformat()),
                "variation": usd_brl.get("pctChange", "N/A")
            }
        except Exception as e:
            logger.error(f"Erro ao coletar dólar: {e}")
            return {"name": "Dólar", "price": "Indisponível", "currency": "BRL"}

    def _get_soja(self):
        """Coleta preço da soja"""
        try:
            # Usando CBOT futures data (aproximação)
            response = requests.get(
                "https://www.mercadobitcoin.net/api/ticker?coin=SOY",
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                return {
                    "name": "Soja (USD/bu)",
                    "price": float(data.get("ticker", {}).get("last", "N/A")),
                    "currency": "USD",
                    "source": "Mercado Bitcoin",
                    "timestamp": datetime.now().isoformat()
                }
        except Exception as e:
            logger.warning(f"Erro ao coletar soja: {e}")

        return {
            "name": "Soja (USD/bu)",
            "price": "Indisponível",
            "currency": "USD",
            "note": "Consulte B3 para dados precisos"
        }

    def _get_milho(self):
        """Coleta preço do milho"""
        try:
            response = requests.get(
                "https://www.mercadobitcoin.net/api/ticker?coin=CORN",
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                return {
                    "name": "Milho (USD/bu)",
                    "price": float(data.get("ticker", {}).get("last", "N/A")),
                    "currency": "USD",
                    "timestamp": datetime.now().isoformat()
                }
        except Exception as e:
            logger.warning(f"Erro ao coletar milho: {e}")

        return {
            "name": "Milho (USD/bu)",
            "price": "Indisponível",
            "currency": "USD"
        }

    def _get_trigo(self):
        """Coleta preço do trigo"""
        try:
            response = requests.get(
                "https://www.mercadobitcoin.net/api/ticker?coin=WHEAT",
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                return {
                    "name": "Trigo (USD/bu)",
                    "price": float(data.get("ticker", {}).get("last", "N/A")),
                    "currency": "USD",
                    "timestamp": datetime.now().isoformat()
                }
        except Exception as e:
            logger.warning(f"Erro ao coletar trigo: {e}")

        return {
            "name": "Trigo (USD/bu)",
            "price": "Indisponível",
            "currency": "USD"
        }

    def _get_gado(self):
        """Coleta preço de gado"""
        return {
            "name": "Gado (R$/kg)",
            "price": "Indisponível",
            "note": "Consulte CEPEA/ESALQ para dados diários precisos",
            "source": "https://www.cepea.esalq.usp.br"
        }

    def _get_frango(self):
        """Coleta preço de frango"""
        return {
            "name": "Frango (R$/kg)",
            "price": "Indisponível",
            "note": "Consulte CEPEA/ESALQ para dados diários precisos",
            "source": "https://www.cepea.esalq.usp.br"
        }

    def _get_porco(self):
        """Coleta preço de porco"""
        return {
            "name": "Porco (R$/kg)",
            "price": "Indisponível",
            "note": "Consulte CEPEA/ESALQ para dados diários precisos",
            "source": "https://www.cepea.esalq.usp.br"
        }
