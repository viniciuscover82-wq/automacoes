import requests
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class NewsCollector:
    """Coleta notícias sobre mercado, economia e negócios"""

    def __init__(self, api_key=None):
        self.api_key = api_key
        self.base_url = "https://newsapi.org/v2"

    def get_news(self):
        """Coleta notícias relevantes"""
        news_data = {
            "updated_at": datetime.now().isoformat(),
            "news": []
        }

        # Se tiver API key do NewsAPI, usar; senão, usar fontes alternativas
        if self.api_key:
            news_data["news"] = self._get_from_newsapi()
        else:
            news_data["news"] = self._get_from_alternative_sources()
            news_data["note"] = "Usando fontes alternativas. Configure NEWS_API_KEY para resultados melhores."

        return news_data

    def _get_from_newsapi(self):
        """Coleta de NewsAPI.org"""
        try:
            news_list = []

            # Buscar notícias sobre agronegócio, economia e mercado
            search_terms = [
                "agronegócio Brasil",
                "economia Brasil",
                "commodities",
                "taxa de juros",
                "financiamento empresarial"
            ]

            for term in search_terms:
                try:
                    response = requests.get(
                        f"{self.base_url}/everything",
                        params={
                            "q": term,
                            "country": "br",
                            "language": "pt",
                            "sortBy": "publishedAt",
                            "pageSize": 5,
                            "apiKey": self.api_key
                        },
                        timeout=10
                    )

                    if response.status_code == 200:
                        data = response.json()
                        articles = data.get("articles", [])

                        for article in articles[:3]:  # Limite a 3 por termo
                            news_list.append({
                                "title": article.get("title"),
                                "description": article.get("description"),
                                "source": article.get("source", {}).get("name"),
                                "url": article.get("url"),
                                "published_at": article.get("publishedAt"),
                                "category": term
                            })
                except Exception as e:
                    logger.warning(f"Erro ao buscar notícias de '{term}': {e}")

            # Remover duplicatas e limitar a 10 notícias mais recentes
            seen = set()
            unique_news = []
            for news in sorted(news_list, key=lambda x: x.get("published_at", ""), reverse=True):
                title = news.get("title")
                if title not in seen:
                    seen.add(title)
                    unique_news.append(news)
                    if len(unique_news) >= 10:
                        break

            return unique_news

        except Exception as e:
            logger.error(f"Erro ao coletar notícias do NewsAPI: {e}")
            return []

    def _get_from_alternative_sources(self):
        """Coleta de fontes alternativas quando sem API key"""
        news_list = [
            {
                "title": "Fonte de notícias não configurada",
                "description": "Configure a variável NEWS_API_KEY com sua chave da NewsAPI.org (gratuita em https://newsapi.org)",
                "source": "Sistema",
                "url": "https://newsapi.org",
                "category": "configuração"
            }
        ]
        return news_list
