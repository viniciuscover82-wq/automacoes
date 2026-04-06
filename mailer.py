import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class EmailSender:
    """Envia resumos diários por email"""

    def __init__(self, smtp_server, smtp_port, sender_email, sender_password):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email
        self.sender_password = sender_password

    def send_daily_report(self, receiver_email, weather, commodities, news, finance):
        """Envia relatório completo por email"""
        try:
            # Criar mensagem
            msg = MIMEMultipart("alternative")
            msg["Subject"] = f"📊 Relatório Diário - {datetime.now().strftime('%d/%m/%Y')}"
            msg["From"] = self.sender_email
            msg["To"] = receiver_email

            # Gerar HTML do email
            html_content = self._generate_html_report(weather, commodities, news, finance)

            # Anexar conteúdo
            msg.attach(MIMEText(html_content, "html"))

            # Conectar ao servidor SMTP e enviar
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)

            logger.info(f"Email enviado com sucesso para {receiver_email}")
            return True

        except Exception as e:
            logger.error(f"Erro ao enviar email: {e}")
            return False

    def _generate_html_report(self, weather, commodities, news, finance):
        """Gera conteúdo HTML do relatório"""
        html = f"""
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 900px; margin: 0 auto; padding: 20px; background-color: #f9f9f9; }}
                .header {{ background-color: #2c3e50; color: white; padding: 20px; border-radius: 5px; margin-bottom: 20px; }}
                .section {{ background-color: white; padding: 15px; margin-bottom: 20px; border-left: 4px solid #3498db; border-radius: 5px; }}
                .section-title {{ font-size: 18px; font-weight: bold; color: #2c3e50; margin-bottom: 15px; }}
                .subsection {{ margin-bottom: 15px; padding: 10px; background-color: #f5f5f5; border-radius: 3px; }}
                .commodity-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 15px; }}
                .commodity-item {{ background-color: #ecf0f1; padding: 12px; border-radius: 3px; }}
                .commodity-name {{ font-weight: bold; color: #2c3e50; }}
                .commodity-value {{ font-size: 16px; color: #27ae60; font-weight: bold; }}
                .weather-item {{ padding: 10px; background-color: #ecf0f1; margin-bottom: 10px; border-radius: 3px; }}
                .news-item {{ padding: 12px; margin-bottom: 12px; background-color: #ecf0f1; border-radius: 3px; }}
                .news-title {{ font-weight: bold; color: #2c3e50; margin-bottom: 5px; }}
                .news-source {{ font-size: 12px; color: #7f8c8d; }}
                .footer {{ text-align: center; color: #7f8c8d; font-size: 12px; margin-top: 20px; padding-top: 20px; border-top: 1px solid #bdc3c7; }}
                .error-message {{ color: #e74c3c; font-style: italic; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📊 Relatório de Mercado e Previsão</h1>
                    <p>{datetime.now().strftime('%d de %B de %Y')}</p>
                </div>

                {self._format_weather_section(weather)}
                {self._format_commodities_section(commodities)}
                {self._format_news_section(news)}
                {self._format_finance_section(finance)}

                <div class="footer">
                    <p>Este relatório foi gerado automaticamente.</p>
                    <p>Última atualização: {datetime.now().strftime('%H:%M:%S')}</p>
                </div>
            </div>
        </body>
        </html>
        """
        return html

    def _format_weather_section(self, weather):
        """Formata seção de clima"""
        if not weather:
            return '<div class="section"><div class="section-title">🌤️ Previsão do Tempo</div><p class="error-message">Dados indisponíveis</p></div>'

        html = '<div class="section"><div class="section-title">🌤️ Previsão do Tempo</div>'

        for day in weather.get("forecast", [])[:7]:
            html += f"""
            <div class="weather-item">
                <strong>{day.get('day_of_week')} ({day.get('date')})</strong><br>
                Máx: {day.get('temp_max')}°C | Mín: {day.get('temp_min')}°C<br>
                Chuva: {day.get('precipitation')}mm | Vento: {day.get('wind_speed')}km/h<br>
                Condição: {day.get('description')}
            </div>
            """

        html += '</div>'
        return html

    def _format_commodities_section(self, commodities):
        """Formata seção de commodities"""
        if not commodities:
            return '<div class="section"><div class="section-title">💰 Preços de Commodities</div><p class="error-message">Dados indisponíveis</p></div>'

        html = '<div class="section"><div class="section-title">💰 Preços de Commodities</div><div class="commodity-grid">'

        for key, commodity in commodities.get("commodities", {}).items():
            price = commodity.get("price", "N/A")
            price_display = f"R$ {price:.2f}" if isinstance(price, float) else str(price)

            html += f"""
            <div class="commodity-item">
                <div class="commodity-name">{commodity.get('name')}</div>
                <div class="commodity-value">{price_display}</div>
            </div>
            """

        html += '</div></div>'
        return html

    def _format_news_section(self, news):
        """Formata seção de notícias"""
        if not news or not news.get("news"):
            return '<div class="section"><div class="section-title">📰 Notícias</div><p class="error-message">Dados indisponíveis</p></div>'

        html = '<div class="section"><div class="section-title">📰 Notícias Importantes</div>'

        for article in news.get("news", [])[:10]:
            title = article.get("title", "Sem título")
            description = article.get("description", "")[:150] + "..."
            source = article.get("source", "Fonte desconhecida")
            url = article.get("url", "#")

            html += f"""
            <div class="news-item">
                <div class="news-title">{title}</div>
                <p>{description}</p>
                <div class="news-source">Fonte: {source}</div>
                <a href="{url}" style="color: #3498db; text-decoration: none;">Leia mais →</a>
            </div>
            """

        html += '</div>'
        return html

    def _format_finance_section(self, finance):
        """Formata seção de finanças"""
        if not finance:
            return '<div class="section"><div class="section-title">💳 Informações Financeiras</div><p class="error-message">Dados indisponíveis</p></div>'

        html = '<div class="section"><div class="section-title">💳 Informações Financeiras</div>'

        # Taxas de juros
        interest_rates = finance.get("info", {}).get("interest_rates", {})
        selic = interest_rates.get("selic", {})

        html += f"""
        <div class="subsection">
            <strong>Taxa Selic</strong><br>
            Atual: {selic.get('current')}% a.a.<br>
            Fonte: {selic.get('source', 'Banco Central do Brasil')}<br>
            Data: {selic.get('date', 'N/A')}
        </div>
        """

        # Programas de financiamento
        html += '<div class="subsection"><strong>Programas de Financiamento para Empresas:</strong><br>'

        for program in finance.get("info", {}).get("financing_news", [])[:4]:
            html += f"""
            <p>
                <strong>{program.get('program')}</strong> - {program.get('description')}<br>
                <a href="{program.get('url')}" style="color: #3498db; text-decoration: none;">Saiba mais →</a>
            </p>
            """

        html += '</div></div>'
        return html
