import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_root_endpoint():
    """Test endpoint root"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "running"
    assert "message" in data

def test_health_endpoint():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["model_loaded"] is True

def test_predict_endpoint_positive():
    """Test predizione con sentiment positivo"""
    response = client.post("/predict", json={"review": "Excellent product, love it!"})
    assert response.status_code == 200
    data = response.json()
    assert "sentiment" in data
    assert "confidence" in data
    assert data["sentiment"] in ["positive", "negative", "neutral"]
    assert isinstance(data["confidence"], float)
    assert 0.0 <= data["confidence"] <= 1.0

def test_predict_endpoint_negative():
    """Test predizione con sentiment negativo"""
    response = client.post("/predict", json={"review": "Terrible quality, very disappointed"})
    assert response.status_code == 200
    data = response.json()
    assert data["sentiment"] in ["positive", "negative", "neutral"]
    assert 0.0 <= data["confidence"] <= 1.0

def test_predict_endpoint_neutral():
    """Test predizione con sentiment neutro"""
    response = client.post("/predict", json={"review": "It's okay, nothing special"})
    assert response.status_code == 200
    data = response.json()
    assert data["sentiment"] in ["positive", "negative", "neutral"]

def test_predict_empty_review():
    """Test con recensione vuota"""
    response = client.post("/predict", json={"review": ""})
    assert response.status_code == 200
    data = response.json()
    assert "sentiment" in data

def test_predict_long_review():
    """Test con recensione molto lunga"""
    long_review = "Great product! " * 500
    response = client.post("/predict", json={"review": long_review})
    assert response.status_code == 200
    data = response.json()
    assert "sentiment" in data

def test_predict_special_characters():
    """Test con caratteri speciali"""
    response = client.post("/predict", json={"review": "Amazing!!! @@@### $$$"})
    assert response.status_code == 200
    data = response.json()
    assert "sentiment" in data

def test_predict_missing_field():
    """Test con campo mancante nella request"""
    response = client.post("/predict", json={})
    assert response.status_code == 422  # Validation error

def test_predict_invalid_type():
    """Test con tipo di dato invalido"""
    response = client.post("/predict", json={"review": 123})
    assert response.status_code == 422  # Validation error

def test_predict_null_review():
    """Test con review null"""
    response = client.post("/predict", json={"review": None})
    assert response.status_code == 422  # Validation error

def test_metrics_endpoint():
    """Test endpoint metriche Prometheus"""
    response = client.get("/metrics")
    assert response.status_code == 200
    content = response.content.decode()
    assert "sentiment_requests_total" in content
    assert "sentiment_request_duration_seconds" in content
    assert "sentiment_prediction_errors_total" in content

def test_metrics_format():
    """Verifica formato metriche Prometheus"""
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "text/plain" in response.headers["content-type"]

def test_invalid_endpoint():
    """Test endpoint non esistente"""
    response = client.get("/invalid")
    assert response.status_code == 404

def test_predict_method_not_allowed():
    """Test metodo HTTP non consentito"""
    response = client.get("/predict")
    assert response.status_code == 405  # Method not allowed

@pytest.mark.parametrize("review", [
    "This is excellent!",
    "Not good at all",
    "Could be better",
    "Absolutely perfect",
    "Worst purchase ever"
])
def test_predict_various_reviews(review):
    """Test predizioni su varie recensioni"""
    response = client.post("/predict", json={"review": review})
    assert response.status_code == 200
    data = response.json()
    assert data["sentiment"] in ["positive", "negative", "neutral"]
    assert 0.0 <= data["confidence"] <= 1.0

def test_multiple_consecutive_requests():
    """Test multiple richieste consecutive"""
    for i in range(5):
        response = client.post("/predict", json={"review": f"Test review {i}"})
        assert response.status_code == 200

def test_response_time():
    """Test che il tempo di risposta sia ragionevole"""
    import time
    start = time.time()
    response = client.post("/predict", json={"review": "Test review"})
    duration = time.time() - start
    assert response.status_code == 200
    assert duration < 1.0  # Risposta in meno di 1 secondo
