#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Script para testar a configuração antes de iniciar a automação
"""

import os
import sys
import smtplib
import requests
from dotenv import load_dotenv

# Carregar variáveis
load_dotenv()

def test_email_config():
    """Testa configuração de email"""
    print("\n📧 Testando configuração de email...")

    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = int(os.getenv("SMTP_PORT", 587))
    sender_email = os.getenv("SENDER_EMAIL")
    sender_password = os.getenv("SENDER_PASSWORD")

    if not all([smtp_server, sender_email, sender_password]):
        print("❌ Configuração de email incompleta")
        return False

    try:
        with smtplib.SMTP(smtp_server, smtp_port, timeout=5) as server:
            server.starttls()
            server.login(sender_email, sender_password)
        print("✅ Email configurado corretamente!")
        return True
    except Exception as e:
        print(f"❌ Erro na configuração de email: {e}")
        return False

def test_apis():
    """Testa APIs configuradas"""
    print("\n🔌 Testando APIs...")

    # NewsAPI
    news_key = os.getenv("NEWS_API_KEY")
    if news_key:
        try:
            response = requests.get(
                f"https://newsapi.org/v2/top-headlines?country=br&pageSize=1&apiKey={news_key}",
                timeout=5
            )
            if response.status_code == 200:
                print("✅ NewsAPI funcionando")
            else:
                print(f"⚠️  NewsAPI retornou status {response.status_code}")
        except Exception as e:
            print(f"❌ Erro ao testar NewsAPI: {e}")
    else:
        print("⚠️  NEWS_API_KEY não configurada")

    # Open-Meteo (sempre teste, é gratuito)
    try:
        response = requests.get(
            "https://api.open-meteo.com/v1/forecast?latitude=-15.8267&longitude=-47.8822&daily=temperature_2m_max&timezone=auto",
            timeout=5
        )
        if response.status_code == 200:
            print("✅ Open-Meteo funcionando")
        else:
            print(f"⚠️  Open-Meteo retornou status {response.status_code}")
    except Exception as e:
        print(f"❌ Erro ao testar Open-Meteo: {e}")

    # Dólar
    try:
        response = requests.get(
            "https://economia.awesomeapi.com.br/last/USD-BRL",
            timeout=5
        )
        if response.status_code == 200:
            data = response.json()
            usd = data.get("USDBRL", {}).get("bid")
            print(f"✅ API de Dólar funcionando (USD/BRL: R$ {usd})")
        else:
            print(f"⚠️  API de Dólar retornou status {response.status_code}")
    except Exception as e:
        print(f"❌ Erro ao testar API de Dólar: {e}")

def test_environment():
    """Testa variáveis de ambiente"""
    print("\n🔧 Testando variáveis de ambiente...")

    required = ["SENDER_EMAIL", "SENDER_PASSWORD", "RECEIVER_EMAIL"]
    optional = ["NEWS_API_KEY", "OPENWEATHER_API_KEY", "LATITUDE", "LONGITUDE", "CITY_NAME"]

    missing = []
    for var in required:
        if os.getenv(var):
            print(f"✅ {var}")
        else:
            print(f"❌ {var} - OBRIGATÓRIO")
            missing.append(var)

    print("\nOpcionais:")
    for var in optional:
        if os.getenv(var):
            print(f"✅ {var}: {os.getenv(var)[:20]}...")
        else:
            print(f"⚠️  {var} - não configurado")

    return len(missing) == 0

def main():
    print("=" * 60)
    print("🧪 Teste de Configuração - Automação de Mercado")
    print("=" * 60)

    env_ok = test_environment()
    email_ok = test_email_config()
    test_apis()

    print("\n" + "=" * 60)
    if env_ok and email_ok:
        print("✅ Tudo configurado! Pronto para iniciar.")
        print("\nExecute: docker-compose up -d")
        return 0
    else:
        print("❌ Erros encontrados. Verifique o arquivo .env")
        return 1

if __name__ == "__main__":
    sys.exit(main())
