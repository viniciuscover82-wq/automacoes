# 📊 Automação de Relatório Diário - Mercado, Clima e Notícias

Sistema automatizado que coleta e envia diariamente informações sobre:
- 🌤️ Previsão do tempo
- 💰 Preços de commodities (soja, milho, trigo, dólar, gado, frango, porco)
- 📰 Notícias relevantes
- 💳 Taxas de juros e programas de financiamento

## 🚀 Como usar

### Pré-requisitos

- Docker e Docker Compose instalados
- Uma conta Gmail ou outro email SMTP
- (Opcional) Chaves de API para melhor funcionalidade

### 1. Configuração Inicial

Clone o repositório e copie o arquivo de configuração:

```bash
cp .env.example .env
```

Edite o arquivo `.env` com suas informações:

```bash
nano .env
```

### 2. Configurar Email (Gmail exemplo)

Se usar Gmail:

1. Acesse [https://myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
2. Gere uma "Senha de Aplicativo" (não use a senha da conta)
3. Copie a senha gerada e coloque em `SENDER_PASSWORD`

```
SENDER_EMAIL=seu.email@gmail.com
SENDER_PASSWORD=xxxx xxxx xxxx xxxx  (senha de aplicativo)
RECEIVER_EMAIL=seu.email@gmail.com
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
```

### 3. (Opcional) Configurar APIs adicionais

Para melhor qualidade de dados, configure:

- **NewsAPI** (gratuito): https://newsapi.org
  - Configure `NEWS_API_KEY`

- **OpenWeather** (gratuito): https://openweathermap.org
  - Configure `OPENWEATHER_API_KEY`

- **Finnhub** (gratuito): https://finnhub.io
  - Configure `FINNHUB_API_KEY`

### 4. Executar com Docker

```bash
# Build da imagem
docker-compose build

# Executar
docker-compose up -d

# Ver logs
docker-compose logs -f

# Parar
docker-compose down
```

### 5. Executar localmente (sem Docker)

```bash
# Instalar dependências
pip install -r requirements.txt

# Criar diretório de logs
mkdir logs

# Executar
python main.py
```

## 📧 Conteúdo do Relatório

O email diário inclui:

### 🌤️ Previsão do Tempo (7 dias)
- Temperatura máxima e mínima
- Possibilidade de chuva
- Velocidade do vento
- Descrição das condições

### 💰 Preços de Commodities
- Dólar (USD/BRL)
- Soja (USD/bu)
- Milho (USD/bu)
- Trigo (USD/bu)
- Gado (R$/kg)
- Frango (R$/kg)
- Porco (R$/kg)

### 📰 Notícias
- Até 10 notícias mais recentes
- Categorias: agronegócio, economia, commodities, juros, financiamento
- Links diretos para artigos completos

### 💳 Informações Financeiras
- Taxa Selic atual
- Programas de financiamento para empresas:
  - BNDES
  - Caixa Econômica Federal
  - Banco do Brasil
  - Sebrae

## ⚙️ Variáveis de Ambiente

| Variável | Descrição | Obrigatório |
|----------|-----------|-------------|
| SENDER_EMAIL | Email que envia os relatórios | ✅ |
| SENDER_PASSWORD | Senha ou token de app do email | ✅ |
| RECEIVER_EMAIL | Email que recebe os relatórios | ✅ |
| SMTP_SERVER | Servidor SMTP (padrão: smtp.gmail.com) | ❌ |
| SMTP_PORT | Porta SMTP (padrão: 587) | ❌ |
| NEWS_API_KEY | Chave da NewsAPI.org | ❌ |
| OPENWEATHER_API_KEY | Chave da OpenWeather | ❌ |
| FINNHUB_API_KEY | Chave da Finnhub | ❌ |
| LATITUDE | Latitude da localização (padrão: -15.8267) | ❌ |
| LONGITUDE | Longitude da localização (padrão: -47.8822) | ❌ |
| CITY_NAME | Nome da cidade (padrão: Brasília) | ❌ |
| SEND_TIME | Horário de envio HH:MM (padrão: 06:00) | ❌ |
| SCHEDULE_TIMEZONE | Timezone (padrão: America/Sao_Paulo) | ❌ |

## 📝 Estrutura de Pastas

```
automacoes/
├── main.py                 # Script principal
├── mailer.py              # Módulo de envio de email
├── requirements.txt       # Dependências Python
├── Dockerfile             # Configuração Docker
├── docker-compose.yml     # Orquestração Docker
├── .env.example           # Exemplo de variáveis
├── .env                   # Configurações (não commitar!)
├── logs/                  # Pasta de logs
├── collectors/
│   ├── __init__.py
│   ├── weather.py         # Coleta previsão do tempo
│   ├── commodities.py     # Coleta preços
│   ├── news.py            # Coleta notícias
│   └── finance.py         # Coleta dados financeiros
└── README.md
```

## 🐛 Troubleshooting

### "Erro de autenticação no email"
- Verifique se a senha está correta
- Se usar Gmail, gere uma "Senha de Aplicativo" em apppasswords
- Verifique se SMTP_SERVER e SMTP_PORT estão corretos

### "Dados de commodities indisponíveis"
- APIs gratuitas têm limitações de requisições
- Aguarde alguns minutos e tente novamente
- Configure chaves pagas das APIs para dados mais confiáveis

### "Notícias não aparecem"
- Configure NEWS_API_KEY em https://newsapi.org
- Verifique se a chave está válida

### Docker não inicia
```bash
# Verificar logs
docker-compose logs

# Reconstruir
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

## 📱 Próximos passos

- [ ] Integrar com WhatsApp/Telegram
- [ ] Adicionar gráficos com histórico de preços
- [ ] Alertas personalizados para variações significativas
- [ ] Dashboard web para visualização
- [ ] Análise de sentimento das notícias

## 📄 Licença

MIT

## 👨‍💻 Contribuições

Pull requests são bem-vindas!
