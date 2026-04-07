"""
Relatório de Fluxo de Caixa - SB Gestor
Conecta ao banco Firebird do SB Gestor, extrai dados financeiros
e envia um relatório diário por email.
"""

import os
import logging
import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from dotenv import load_dotenv
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

from collectors.sbgestor import SBGestorCollector

load_dotenv()

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)


def _fmt(valor):
    """Formata valor monetário em reais"""
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _sinal(valor):
    """Retorna cor e sinal para o valor"""
    if valor >= 0:
        return '#27ae60', '▲'
    return '#e74c3c', '▼'


def gerar_html(dados):
    """Gera o HTML do relatório de fluxo de caixa"""
    agora = datetime.now()
    vendas = dados.get('vendas', {})
    compras = dados.get('compras', {})
    cr = dados.get('contas_receber', {})
    cp = dados.get('contas_pagar', {})
    resumo = dados.get('resumo', {})

    saldo_hoje = resumo.get('saldo_hoje', 0)
    saldo_mes = resumo.get('saldo_mes', 0)
    saldo_liquido = resumo.get('saldo_liquido_total', 0)

    cor_hoje, sinal_hoje = _sinal(saldo_hoje)
    cor_mes, sinal_mes = _sinal(saldo_mes)
    cor_liquido, sinal_liquido = _sinal(saldo_liquido)

    def bloco_indisponivel(titulo, erro):
        return f"""
        <div class="section">
            <div class="section-title">{titulo}</div>
            <p class="indisponivel">Dados indisponíveis: {erro or 'erro desconhecido'}</p>
        </div>"""

    # Seção Vendas
    if vendas.get('disponivel'):
        sec_vendas = f"""
        <div class="section green-border">
            <div class="section-title">Vendas</div>
            <div class="grid-2">
                <div class="card">
                    <div class="label">Vendas hoje</div>
                    <div class="value green">{_fmt(vendas['vendas_hoje'])}</div>
                    <div class="sub">{vendas['qtd_vendas_hoje']} pedido(s)</div>
                </div>
                <div class="card">
                    <div class="label">Vendas no mês</div>
                    <div class="value green">{_fmt(vendas['vendas_mes'])}</div>
                </div>
            </div>
        </div>"""
    else:
        sec_vendas = bloco_indisponivel("Vendas", vendas.get('erro'))

    # Seção Compras
    if compras.get('disponivel'):
        sec_compras = f"""
        <div class="section red-border">
            <div class="section-title">Compras</div>
            <div class="grid-2">
                <div class="card">
                    <div class="label">Compras hoje</div>
                    <div class="value red">{_fmt(compras['compras_hoje'])}</div>
                    <div class="sub">{compras['qtd_compras_hoje']} nota(s)</div>
                </div>
                <div class="card">
                    <div class="label">Compras no mês</div>
                    <div class="value red">{_fmt(compras['compras_mes'])}</div>
                </div>
            </div>
        </div>"""
    else:
        sec_compras = bloco_indisponivel("Compras", compras.get('erro'))

    # Seção Contas a Receber
    if cr.get('disponivel'):
        alerta_vencido_cr = f'<div class="alerta-vencido">⚠️ Vencido: {_fmt(cr["total_vencido"])}</div>' if cr['total_vencido'] > 0 else ''
        sec_cr = f"""
        <div class="section green-border">
            <div class="section-title">Contas a Receber</div>
            <div class="grid-3">
                <div class="card">
                    <div class="label">Total em aberto</div>
                    <div class="value green">{_fmt(cr['total_aberto'])}</div>
                    <div class="sub">{cr['qtd_titulos']} título(s)</div>
                </div>
                <div class="card">
                    <div class="label">A vencer</div>
                    <div class="value green">{_fmt(cr['total_a_vencer'])}</div>
                </div>
                <div class="card">
                    <div class="label">Vencido</div>
                    <div class="value red">{_fmt(cr['total_vencido'])}</div>
                </div>
            </div>
            {alerta_vencido_cr}
        </div>"""
    else:
        sec_cr = bloco_indisponivel("Contas a Receber", cr.get('erro'))

    # Seção Contas a Pagar
    if cp.get('disponivel'):
        alerta_vencido_cp = f'<div class="alerta-vencido">⚠️ Vencido: {_fmt(cp["total_vencido"])}</div>' if cp['total_vencido'] > 0 else ''
        sec_cp = f"""
        <div class="section red-border">
            <div class="section-title">Contas a Pagar</div>
            <div class="grid-3">
                <div class="card">
                    <div class="label">Total em aberto</div>
                    <div class="value red">{_fmt(cp['total_aberto'])}</div>
                    <div class="sub">{cp['qtd_titulos']} título(s)</div>
                </div>
                <div class="card">
                    <div class="label">A vencer</div>
                    <div class="value red">{_fmt(cp['total_a_vencer'])}</div>
                </div>
                <div class="card">
                    <div class="label">Vencido</div>
                    <div class="value red">{_fmt(cp['total_vencido'])}</div>
                </div>
            </div>
            {alerta_vencido_cp}
        </div>"""
    else:
        sec_cp = bloco_indisponivel("Contas a Pagar", cp.get('erro'))

    html = f"""
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{ font-family: Arial, sans-serif; background: #f4f6f8; color: #333; margin: 0; padding: 20px; }}
            .container {{ max-width: 860px; margin: 0 auto; }}
            .header {{ background: #1a252f; color: white; padding: 24px; border-radius: 8px; margin-bottom: 20px; }}
            .header h1 {{ margin: 0 0 6px 0; font-size: 22px; }}
            .header p {{ margin: 0; opacity: 0.7; font-size: 14px; }}
            .resumo {{ background: white; border-radius: 8px; padding: 20px; margin-bottom: 20px;
                       box-shadow: 0 1px 4px rgba(0,0,0,0.08); }}
            .resumo-title {{ font-size: 16px; font-weight: bold; color: #1a252f; margin-bottom: 14px; }}
            .resumo-grid {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 14px; }}
            .resumo-item {{ text-align: center; padding: 14px; background: #f8f9fa; border-radius: 6px; }}
            .resumo-label {{ font-size: 12px; color: #666; margin-bottom: 6px; }}
            .resumo-valor {{ font-size: 20px; font-weight: bold; }}
            .section {{ background: white; border-radius: 8px; padding: 18px; margin-bottom: 16px;
                        box-shadow: 0 1px 4px rgba(0,0,0,0.08); border-left: 4px solid #bbb; }}
            .green-border {{ border-left-color: #27ae60; }}
            .red-border {{ border-left-color: #e74c3c; }}
            .section-title {{ font-size: 15px; font-weight: bold; color: #1a252f; margin-bottom: 14px; }}
            .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }}
            .grid-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 12px; }}
            .card {{ background: #f8f9fa; padding: 12px; border-radius: 6px; }}
            .label {{ font-size: 11px; color: #888; margin-bottom: 4px; text-transform: uppercase; }}
            .value {{ font-size: 18px; font-weight: bold; }}
            .sub {{ font-size: 11px; color: #aaa; margin-top: 4px; }}
            .green {{ color: #27ae60; }}
            .red {{ color: #e74c3c; }}
            .alerta-vencido {{ background: #fdf2f2; border: 1px solid #e74c3c; color: #c0392b;
                               padding: 8px 12px; border-radius: 4px; font-size: 13px; margin-top: 10px; }}
            .indisponivel {{ color: #999; font-style: italic; font-size: 13px; }}
            .footer {{ text-align: center; color: #aaa; font-size: 12px; margin-top: 20px; padding-top: 16px;
                       border-top: 1px solid #ddd; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Relatório de Fluxo de Caixa — SB Gestor</h1>
                <p>{agora.strftime('%d de %B de %Y')} | Gerado às {agora.strftime('%H:%M')}</p>
            </div>

            <div class="resumo">
                <div class="resumo-title">Resumo do Dia</div>
                <div class="resumo-grid">
                    <div class="resumo-item">
                        <div class="resumo-label">Saldo de hoje</div>
                        <div class="resumo-valor" style="color:{cor_hoje}">{sinal_hoje} {_fmt(abs(saldo_hoje))}</div>
                    </div>
                    <div class="resumo-item">
                        <div class="resumo-label">Saldo do mês</div>
                        <div class="resumo-valor" style="color:{cor_mes}">{sinal_mes} {_fmt(abs(saldo_mes))}</div>
                    </div>
                    <div class="resumo-item">
                        <div class="resumo-label">Saldo líquido (CR - CP)</div>
                        <div class="resumo-valor" style="color:{cor_liquido}">{sinal_liquido} {_fmt(abs(saldo_liquido))}</div>
                    </div>
                </div>
            </div>

            {sec_vendas}
            {sec_compras}
            {sec_cr}
            {sec_cp}

            <div class="footer">
                Relatório gerado automaticamente a partir do banco de dados SB Gestor.<br>
                Atualizado em: {dados.get('updated_at', agora.strftime('%d/%m/%Y %H:%M'))}
            </div>
        </div>
    </body>
    </html>
    """
    return html


def enviar_email(html, destinatario):
    """Envia o relatório HTML por email via Gmail SMTP"""
    smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    smtp_port = int(os.getenv('SMTP_PORT', 587))
    remetente = os.getenv('SENDER_EMAIL')
    senha = os.getenv('SENDER_PASSWORD')

    if not remetente or not senha:
        logger.error("SENDER_EMAIL ou SENDER_PASSWORD não configurados no .env")
        return False

    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"Fluxo de Caixa SB Gestor — {datetime.now().strftime('%d/%m/%Y')}"
        msg['From'] = remetente
        msg['To'] = destinatario
        msg.attach(MIMEText(html, 'html'))

        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(remetente, senha)
            server.send_message(msg)

        logger.info(f"Email enviado com sucesso para {destinatario}")
        return True
    except Exception as e:
        logger.error(f"Erro ao enviar email: {e}")
        return False


def executar_relatorio():
    """Coleta dados do SB Gestor e envia o relatório por email"""
    logger.info("Iniciando coleta de dados do SB Gestor...")

    host = os.getenv('FB_HOST', 'localhost')
    database = os.getenv('FB_DATABASE')
    user = os.getenv('FB_USER', 'SYSDBA')
    password = os.getenv('FB_PASSWORD', 'masterkey')
    port = int(os.getenv('FB_PORT', 3050))
    charset = os.getenv('FB_CHARSET', 'WIN1252')
    destinatario = os.getenv('SB_RECEIVER_EMAIL', 'viniciuscover82@gmail.com')

    if not database:
        logger.error("FB_DATABASE não configurado no .env")
        return

    collector = SBGestorCollector(
        host=host,
        database=database,
        user=user,
        password=password,
        port=port,
        charset=charset,
    )

    dados = collector.coletar_dados()

    if not dados:
        logger.error("Não foi possível coletar dados do SB Gestor")
        return

    html = gerar_html(dados)
    enviar_email(html, destinatario)


def main():
    """Ponto de entrada — executa uma vez e agenda envio diário"""
    send_time = os.getenv('SB_SEND_TIME', '07:00')
    timezone = os.getenv('SCHEDULE_TIMEZONE', 'America/Sao_Paulo')

    try:
        hora, minuto = send_time.split(':')
    except ValueError:
        logger.error(f"Formato inválido para SB_SEND_TIME: '{send_time}'. Use HH:MM")
        return

    logger.info(f"Relatório SB Gestor iniciado. Envio agendado para {send_time} ({timezone})")

    # Executa imediatamente na primeira vez
    logger.info("Executando relatório inicial...")
    executar_relatorio()

    # Agenda execução diária
    scheduler = BlockingScheduler(timezone=timezone)
    scheduler.add_job(
        executar_relatorio,
        trigger=CronTrigger(hour=int(hora), minute=int(minuto), timezone=timezone),
        id='relatorio_sbgestor',
        name='Relatório Fluxo de Caixa SB Gestor',
    )

    logger.info(f"Próximo envio agendado: todo dia às {send_time}")

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Serviço encerrado.")


if __name__ == '__main__':
    main()
