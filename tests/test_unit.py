import pytest
import pickle
import numpy as np

# Carica il modello corretto
with open("app/sentiment_analysis_model.pkl", "rb") as f:
    model = pickle.load(f)

def test_model_loaded():
    """Verifica che il modello sia stato caricato correttamente"""
    assert model is not None, "Il modello non è stato caricato"

def test_model_predict():
    """Test predizione base con testo positivo"""
    sample_text = "Mi piace molto questo prodotto"
    prediction = model.predict([sample_text])[0]
    assert prediction in ["positive", "negative", "neutral"]

def test_model_predict_proba():
    """Verifica che le probabilità siano normalizzate"""
    sample_text = "Non mi è piaciuto"
    probs = model.predict_proba([sample_text])[0]
    assert max(probs) <= 1.0
    assert min(probs) >= 0.0
    assert abs(sum(probs) - 1.0) < 0.01  # Somma probabilità = 1

@pytest.mark.parametrize("text,expected_sentiments", [
    ("Excellent product, highly recommend!", ["positive"]),
    ("Terrible experience, waste of money", ["negative"]),
    ("It's okay, nothing special", ["neutral", "positive", "negative"]),
])
def test_various_sentiments(text, expected_sentiments):
    """Test predizioni su diversi tipi di sentiment"""
    prediction = model.predict([text])[0]
    assert prediction in expected_sentiments

def test_empty_string():
    """Test comportamento con stringa vuota"""
    prediction = model.predict([""])[0]
    assert prediction in ["positive", "negative", "neutral"]

def test_special_characters():
    """Test con caratteri speciali"""
    special_text = "Amazing!!! $$$ @@@"
    prediction = model.predict([special_text])[0]
    assert prediction in ["positive", "negative", "neutral"]

def test_long_text():
    """Test con testo molto lungo"""
    long_text = "Great " * 1000
    prediction = model.predict([long_text])[0]
    assert prediction in ["positive", "negative", "neutral"]

def test_multiple_predictions():
    """Test predizioni batch"""
    texts = [
        "Great product",
        "Bad quality",
        "Average experience"
    ]
    predictions = model.predict(texts)
    assert len(predictions) == 3
    assert all(p in ["positive", "negative", "neutral"] for p in predictions)

def test_confidence_range():
    """Verifica che la confidence sia sempre nel range corretto"""
    texts = ["Excellent", "Terrible", "Okay"]
    for text in texts:
        probs = model.predict_proba([text])[0]
        confidence = max(probs)
        assert 0.0 <= confidence <= 1.0

def test_consistent_predictions():
    """Verifica consistenza delle predizioni"""
    text = "This is a fantastic product"
    pred1 = model.predict([text])[0]
    pred2 = model.predict([text])[0]
    assert pred1 == pred2  # Stesso input = stesso output
