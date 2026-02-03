# Sentiment Analysis API - DevOps Project

Sistema automatizzato per il deploy e monitoraggio di un modello di Machine Learning per l'analisi del sentiment di recensioni prodotti.

## Caratteristiche

- **API REST** con FastAPI per predizioni real-time
- **Pipeline CI/CD** automatizzata con Jenkins
- **Monitoraggio** con Prometheus e Grafana
- **Containerizzazione** completa con Docker
- **Testing** automatizzato con >85% coverage

## Tecnologie

- **Backend**: FastAPI, Uvicorn, Python 3.10
- **ML**: Scikit-learn, modello pre-addestrato
- **DevOps**: Docker, Docker Compose, Jenkins
- **Monitoring**: Prometheus, Grafana
- **Testing**: Pytest, HTTPX

## Prerequisiti

- Docker >= 20.10
- Docker Compose >= 2.0
- Git
- Jenkins (opzionale, per CI/CD)

## Quick Start

### 1. Clone e Avvio

```bash
# Clone repository
git clone https://github.com/BaltieriAle/Sentiment-devops.git
cd Sentiment-devops

# Avvio stack completo
docker-compose up -d

# Verifica status
docker-compose ps
```

### 2. Accesso Servizi

- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (admin/admin)

### 3. Test API

```bash
# Health check
curl http://localhost:8000/health

# Predizione
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"review": "Great product, highly recommend!"}'

# Risposta
{
  "sentiment": "positive",
  "confidence": 0.92
}
```

## API Endpoints

| Endpoint | Metodo | Descrizione |
|----------|--------|-------------|
| `/` | GET | Info API |
| `/predict` | POST | Analisi sentiment |
| `/health` | GET | Health check |
| `/metrics` | GET | Metriche Prometheus |

### Esempio Request `/predict`

```json
{
  "review": "This product exceeded my expectations!"
}
```

### Esempio Response

```json
{
  "sentiment": "positive",
  "confidence": 0.95
}
```

## Testing

### Esecuzione Test

```bash
# Tutti i test
pytest tests/ -v

# Con coverage
pytest tests/ --cov=app --cov-report=html

# Test specifici
pytest tests/test_unit.py -v
pytest tests/test_integration.py -v
```

### Coverage

Il progetto include:
- **11 test unitari**: Modello ML, edge cases, parametrizzati
- **21 test integrazione**: Endpoint API, validazione, error handling

## Configurazione Jenkins

### 1. Setup Pipeline

1. Jenkins → Nuovo lavoro → Pipeline
2. Configurazione:
   - **SCM**: Git
   - **Repository**: `<url-repository>`
   - **Script Path**: `jenkins/Jenkinsfile`
   - **Build Trigger**: Poll SCM `H/5 * * * *`

### 2. Permessi Docker

```bash
# Aggiungi jenkins al gruppo docker
sudo usermod -aG docker jenkins
sudo systemctl restart jenkins
```

### 3. Pipeline Stages

La pipeline automatizza:
1. **Build**: Costruzione immagine Docker
2. **Test**: Esecuzione test automatizzati
3. **Deploy**: Deploy con docker-compose
4. **Post-actions**: Notifiche e cleanup

## Monitoraggio

### Dashboard Grafana

La dashboard pre-configurata include:

- **Request Rate**: Richieste al secondo
- **Response Time**: P50, P95, P99 latency
- **Error Rate**: Errori di predizione
- **Success Rate**: Percentuale successo
- **Total Requests/Errors**: Contatori cumulativi

### Metriche Prometheus

```promql
# Request rate
rate(sentiment_requests_total[5m])

# P95 latency
histogram_quantile(0.95, rate(sentiment_request_duration_seconds_bucket[5m]))

# Error rate
rate(sentiment_prediction_errors_total[5m]) / rate(sentiment_requests_total[5m])
```

## Struttura Progetto

```
Sentiment-devops/
├── app/
│   ├── main.py                    # API FastAPI
│   ├── requirements.txt           # Dipendenze Python
│   └── sentiment_analysis_model.pkl
├── docker/
│   └── Dockerfile                 # Immagine container
├── jenkins/
│   └── Jenkinsfile               # Pipeline CI/CD
├── prometheus/
│   └── prometheus.yml            # Config monitoring
├── grafana/
│   ├── dashboards/               # Dashboard pre-configurate
│   └── provisioning/             # Auto-provisioning
├── tests/
│   ├── test_unit.py              # Test ML model
│   └── test_integration.py       # Test API
└── docker-compose.yml            # Orchestrazione
```

## 🔍 Comandi Utili

```bash
# Logs
docker-compose logs -f sentiment-api
docker-compose logs -f prometheus
docker-compose logs -f grafana

# Restart servizio specifico
docker-compose restart sentiment-api

# Stop tutto
docker-compose down

# Rebuild e restart
docker-compose up -d --build

# Cleanup completo
docker-compose down -v
```

## Monitoraggio Salute

### Health Check Automatico

L'API espone `/health` per verificare:
- Status applicazione
- Caricamento modello
- Readiness per traffico

## Note Sviluppo

### Sviluppo Locale (senza Docker)

```bash
# Virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate    # Windows

# Installa dipendenze
cd app
pip install -r requirements.txt

# Avvia API
uvicorn main:app --reload
```
