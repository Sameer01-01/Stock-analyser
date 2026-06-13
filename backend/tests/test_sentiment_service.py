import pytest
from app.ml.finbert.sentiment import analyze_sentiment

def test_analyze_sentiment_fallback():
    # Test positive text
    pos_res = analyze_sentiment("Reliance posts massive profit increase and strong growth outlook")
    assert pos_res["sentiment"] == "positive"
    assert pos_res["score"] > 0.5

    # Test negative text
    neg_res = analyze_sentiment("IT index slumps as earnings decline and stock ratings get cut")
    assert neg_res["sentiment"] == "negative"
    assert neg_res["score"] > 0.5

    # Test neutral text
    neu_res = analyze_sentiment("Market index trades sideways on holiday shortened week")
    assert neu_res["sentiment"] == "neutral"
    assert neu_res["score"] == 0.5
