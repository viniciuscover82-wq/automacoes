#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import logging
from datetime import datetime
from dotenv import load_dotenv
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz

# Importar collectors
from collectors.weather import WeatherCollector
from collectors.commodities import CommoditiesCollector
from collectors.news import NewsCollector
from collectors.finance import FinanceCollector
from mailer import EmailSender

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/app/logs/automation.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Carregar variáveis de ambiente
load_dotenv()

class DailyMarketAutomation:
    """Automação de relatório diário de mercado e clima"""

    def __init__(self):
        # Email
        self.sender_email = os.getenv("SENDER_EMAIL")
        self.sender_password = os.getenv("SENDER_PASSWORD")
        self.receiver_email = os.getenv("RECEIVER_EMAIL")
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", 587))

        # Localização
        self.latitude = float(os.getenv("LATITUDE", "-15.8267"))
        self.longitude = float(os.getenv("LONGITUDE", "-47.8822"))
        self.city_name = os.getenv("CITY_NAME", "Brasília")

        # APIs
        self.openweather_api_key = os.getenv("OPENWEATHER_API_KEY")
        self.news_api_key = os.getenv("NEWS_API_KEY")

        # Timing
        self.send_time = os.getenv("SEND_TIME", "06:00")
        self.timezone = os.getenv("SCHEDULE_TIMEZONE", "America/Sao_Paulo")

        # Inicializar collectors
        self.weather_collector = WeatherCollector(
            self.latitude,
            self.longitude,
            self.city_name
        )
        self.commodities_collector = CommoditiesCollector()
        self.news_collector = NewsCollector(self.news_api_key)
        self.finance_collector = FinanceCollector()

        # Inicializar mailer
        self.email_sender = EmailSender(
            self.smtp_server,
            self.smtp_port,
            self.sender_email,
            self.sender_password
        )

        # Validar configurações
        self._validate_config()

        # Inicializar scheduler
        self.scheduler = BackgroundScheduler(timezone=pytz.timezone(self.timezone))

    def _validate_config(self):
        """Valida se as configurações necessárias estão presentes"""
        required_vars = ["SENDER_EMAIL", "SENDER_PASSWORD", "RECEIVER_EMAIL"]
        missing_vars = [var for var in required_vars if not os.getenv(var)]

        if missing_vars:
            logger.error(f"Variáveis de ambiente obrigatórias não configuradas: {', '.join(missing_vars)}")
            logger.error("Copie .env.example para .env e preencha as informações necessárias")
            raise ValueError("Configurações incompletas")

        logger.info("✅ Todas as configurações foram validadas com sucesso")

    def collect_data(self):
        """Coleta todos os dados necessários"""
        logger.info("🔄 Iniciando coleta de dados...")

        data = {
            "weather": self.weather_collector.get_forecast(),
            "commodities": self.commodities_collector.get_prices(),
            "news": self.news_collector.get_news(),
            "finance": self.finance_collector.get_finance_info()
        }

        logger.info("✅ Coleta de dados concluída")
        return data

    def send_report(self):
        """Coleta dados e envia relatório por email"""
        try:
            logger.info("=" * 60)
            logger.info(f"📧 Enviando relatório diário em {datetime.now().strftime('%H:%M:%S')}")
            logger.info("=" * 60)

            # Coletar dados
            data = self.collect_data()

            # Enviar email
            success = self.email_sender.send_daily_report(
                self.receiver_email,
                data["weather"],
                data["commodities"],
                data["news"],
                data["finance"]
            )

            if success:
                logger.info("✅ Relatório enviado com sucesso!")
            else:
                logger.error("❌ Falha ao enviar relatório")

        except Exception as e:
            logger.error(f"❌ Erro durante envio do relatório: {e}", exc_info=True)

    def start(self):
        """Inicia o scheduler"""
        try:
            # Parse do horário (formato HH:MM)
            hour, minute = map(int, self.send_time.split(":"))

            logger.info(f"🚀 Iniciando automação...")
            logger.info(f"📍 Local: {self.city_name} (lat: {self.latitude}, lon: {self.longitude})")
            logger.info(f"🕐 Horário de envio: {self.send_time} ({self.timezone})")
            logger.info(f"📧 Email de destino: {self.receiver_email}")

            # Agendar tarefa diária
            self.scheduler.add_job(
                self.send_report,
                trigger=CronTrigger(hour=hour, minute=minute, timezone=self.timezone),
                id='daily_report',
                name='Relatório Diário de Mercado e Clima',
                replace_existing=True
            )

            # Iniciar scheduler
            self.scheduler.start()
            logger.info("✅ Automação iniciada com sucesso!")
            logger.info("Pressione Ctrl+C para parar...")

            # Manter o script rodando
            try:
                while True:
                    pass
            except KeyboardInterrupt:
                logger.info("\n⏸️  Parando automação...")
                self.scheduler.shutdown()
                logger.info("✅ Automação parada")

        except Exception as e:
            logger.error(f"❌ Erro ao iniciar automação: {e}", exc_info=True)
            raise

if __name__ == "__main__":
    automation = DailyMarketAutomation()
    automation.start()
