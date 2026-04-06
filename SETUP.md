# 🔧 Guia de Instalação Detalhado

## Passo 1: Preparar Email (Gmail)

### Se usar Gmail:

1. Acesse sua conta Google: https://myaccount.google.com
2. Vá em **Segurança** (no menu lateral)
3. Ative **Verificação em duas etapas** (se não estiver ativa)
4. Acesse **Senhas de apps**: https://myaccount.google.com/apppasswords
5. Selecione:
   - App: **Email**
   - Dispositivo: **Windows/Mac/Linux**
6. Clique em **Gerar**
7. Copie a senha gerada (16 caracteres com espaços)

### Se usar outro email:

- Outlook/Hotmail: SMTP = smtp.outlook.com, Porta = 587
- Yahoo: SMTP = smtp.mail.yahoo.com, Porta = 587
- Seu provedor: Consulte a documentação do seu provedor

## Passo 2: Clonar e Configurar Repositório

```bash
# Entrar no diretório do projeto
cd automacoes

# Copiar arquivo de exemplo
cp .env.example .env

# Editar arquivo de configuração
# Linux/Mac:
nano .env

# Windows (PowerShell):
notepad .env
```

## Passo 3: Preencher Arquivo .env

```
# ========== EMAIL ==========
SENDER_EMAIL=seu.email@gmail.com
SENDER_PASSWORD=xxxx xxxx xxxx xxxx
RECEIVER_EMAIL=seu.email@gmail.com
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587

# ========== LOCALIZAÇÃO ==========
CITY_NAME=São Paulo
LATITUDE=-23.5505
LONGITUDE=-46.6333

# ========== HORÁRIO ==========
SEND_TIME=06:00
SCHEDULE_TIMEZONE=America/Sao_Paulo

# ========== APIs (OPCIONAL) ==========
# Deixe em branco se não tiver, a automação ainda funciona com dados limitados
NEWS_API_KEY=sua_chave_newsapi
OPENWEATHER_API_KEY=sua_chave_openweather
FINNHUB_API_KEY=sua_chave_finnhub
```

## Passo 4: Opção A - Executar com Docker (Recomendado)

### Pré-requisitos:
- Docker instalado: https://www.docker.com/products/docker-desktop
- Docker Compose (geralmente vem com Docker Desktop)

### Executar:

```bash
# Build da imagem (primeiro uso)
docker-compose build

# Iniciar em background
docker-compose up -d

# Ver status
docker-compose ps

# Ver logs em tempo real
docker-compose logs -f

# Parar
docker-compose down

# Reiniciar
docker-compose restart
```

## Passo 5: Opção B - Executar Localmente (sem Docker)

### Pré-requisitos:
- Python 3.8+
- pip

### Executar:

```bash
# Instalar dependências
pip install -r requirements.txt

# Criar pasta de logs
mkdir logs

# Executar
python main.py
```

## Passo 6: Testar Envio Manual

Para testar antes do primeiro agendamento automático:

```python
# Criar arquivo test_email.py
from main import DailyMarketAutomation
import os

automation = DailyMarketAutomation()
automation.send_report()
```

Depois executar:
```bash
python test_email.py
```

## 🌍 Cidades Exemplo (Latitude, Longitude)

```
São Paulo:      -23.5505, -46.6333
Rio de Janeiro: -22.9068, -43.1729
Brasília:       -15.8267, -47.8822
Belo Horizonte: -19.9167, -43.9345
Salvador:       -12.9714, -38.5014
```

## 🔗 Links Úteis

- **Gmail App Password**: https://myaccount.google.com/apppasswords
- **NewsAPI**: https://newsapi.org/register
- **OpenWeather**: https://openweathermap.org/api
- **Finnhub**: https://finnhub.io/
- **Timezone List**: https://en.wikipedia.org/wiki/List_of_tz_database_time_zones

## 📊 Verificar Funcionamento

### Docker
```bash
# Ver logs
docker-compose logs

# Se houver erros, reconstruir:
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Local
```bash
# O script deve exibir:
# ✅ Todas as configurações foram validadas com sucesso
# 🚀 Iniciando automação...
# ✅ Automação iniciada com sucesso!
# Pressione Ctrl+C para parar...
```

## 🚀 Deploy em VPS

### Usando VPS/Servidor:

1. SSH na sua VPS
2. Instalar Docker
3. Clonar o repositório
4. Seguir passos 1-4 (com Docker)
5. Usar `screen` ou `systemd` para manter rodando

### Exemplo com systemd:

```bash
# Criar arquivo /etc/systemd/system/market-automation.service
sudo nano /etc/systemd/system/market-automation.service
```

Conteúdo:
```ini
[Unit]
Description=Daily Market Weather Automation
After=docker.service
Requires=docker.service

[Service]
Type=simple
WorkingDirectory=/home/user/automacoes
ExecStart=/usr/bin/docker-compose up
ExecStop=/usr/bin/docker-compose down
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Depois:
```bash
sudo systemctl daemon-reload
sudo systemctl enable market-automation
sudo systemctl start market-automation
sudo systemctl status market-automation
```

## ❓ FAQ

**P: O email não chega?**
R: Verifique:
- Pasta de Spam
- Senha de app está correta (não confunda com senha da conta)
- SMTP_SERVER e SMTP_PORT corretos
- Teste conectando ao servidor SMTP

**P: Docker não inicia?**
R: Execute:
```bash
docker-compose logs
```
e veja a mensagem de erro

**P: Quanto custa?**
R: Totalmente gratuito! As APIs usadas têm versão gratuita

**P: Posso alterar horário/frequência?**
R: Sim! Edite `SEND_TIME` em `.env` ou modifique o `CronTrigger` em `main.py`
