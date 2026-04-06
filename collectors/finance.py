import requests
import logging
from datetime import datetime
from xml.etree import ElementTree as ET

logger = logging.getLogger(__name__)

class FinanceCollector:
    """Coleta informações sobre juros, taxas e financiamentos"""

    def __init__(self):
        pass

    def get_finance_info(self):
        """Coleta informações financeiras"""
        finance_data = {
            "updated_at": datetime.now().isoformat(),
            "info": {}
        }

        finance_data["info"]["interest_rates"] = self._get_interest_rates()
        finance_data["info"]["financing_news"] = self._get_financing_news()

        return finance_data

    def _get_interest_rates(self):
        """Coleta informações sobre taxas de juros (Selic, Prime, etc)"""
        try:
            # Usar API do Banco Central do Brasil
            response = requests.get(
                "https://www.bcb.gov.br/api/bcdata/v1/series/432/latest",
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                content = data.get("content", [])

                if content:
                    latest = content[0]
                    return {
                        "selic": {
                            "current": float(latest.get("valor", "N/A")),
                            "date": latest.get("data"),
                            "source": "Banco Central do Brasil",
                            "description": "Taxa Selic (ao ano)"
                        }
                    }
        except Exception as e:
            logger.warning(f"Erro ao coletar taxa Selic: {e}")

        return {
            "selic": {
                "current": "Indisponível",
                "note": "Consulte https://www.bcb.gov.br para dados atualizados"
            }
        }

    def _get_financing_news(self):
        """Informações sobre programas de financiamento para empresas"""
        financing_info = [
            {
                "program": "BNDES",
                "description": "Banco Nacional de Desenvolvimento Econômico e Social",
                "url": "https://www.bndes.gov.br",
                "note": "Diversos programas de financiamento para empresas"
            },
            {
                "program": "Caixa Econômica Federal",
                "description": "Programa de Crédito para Empresas",
                "url": "https://www.caixa.gov.br",
                "note": "Linhas de crédito para PMEs"
            },
            {
                "program": "Banco do Brasil",
                "description": "Programa de Financiamento Empresarial",
                "url": "https://www.bb.com.br",
                "note": "Crédito para capital de giro e investimentos"
            },
            {
                "program": "Sebrae",
                "description": "Serviço Brasileiro de Apoio às Micro e Pequenas Empresas",
                "url": "https://www.sebrae.com.br",
                "note": "Consultoria e linhas de crédito para pequenos negócios"
            }
        ]

        return financing_info
