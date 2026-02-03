from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response
import pickle
import time
import logging

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Metriche Prometheus
REQUEST_COUNT = Counter('sentiment_requests_total', 'Total sentiment analysis requests')
REQUEST_LATENCY = Histogram('sentiment_request_duration_seconds', 'Sentiment analysis request latency')
PREDICTION_ERRORS = Counter('sentiment_prediction_errors_total', 'Total prediction errors')

app = FastAPI(title="Sentiment Analysis API")

# Carica il modello all'avvio
with open("sentiment_analysis_model.pkl", "rb") as f:
    model = pickle.load(f)

class ReviewRequest(BaseModel):
    review: str

class PredictionResponse(BaseModel):
    sentiment: str
    confidence: float

@app.get("/")
async def root():
    return {"message": "Sentiment Analysis API", "status": "running"}

@app.post("/predict", response_model=PredictionResponse)
async def predict_sentiment(request: ReviewRequest):
    REQUEST_COUNT.inc()
    start_time = time.time()

    try:
        prediction = model.predict([request.review])[0]
        
        probabilities = model.predict_proba([request.review])[0]
        confidence = float(max(probabilities))

        duration = time.time() - start_time
        REQUEST_LATENCY.observe(duration)

        logger.info(f"Prediction: {prediction}, Confidence: {confidence:.2f}, Duration: {duration:.3f}s")

        return PredictionResponse(
            sentiment=prediction,
            confidence=round(confidence, 2)
        )

    except Exception as e:
        PREDICTION_ERRORS.inc()
        logger.error(f"Error during prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/metrics")
async def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "model_loaded": model is not None}
