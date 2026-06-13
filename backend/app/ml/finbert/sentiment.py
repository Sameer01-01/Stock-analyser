import os

_sentiment_pipeline = None

def get_sentiment_pipeline():
    global _sentiment_pipeline
    if _sentiment_pipeline is None:
        try:
            from transformers import pipeline
            # Load the FinBERT pipeline lazily
            _sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model="ProsusAI/finbert",
                tokenizer="ProsusAI/finbert"
            )
        except Exception as e:
            print(f"Could not load FinBERT pipeline: {e}. Falling back to rule-based sentiment.")
            _sentiment_pipeline = "fallback"
            
    return _sentiment_pipeline

def analyze_sentiment(text: str) -> dict:
    if not text:
        return {"sentiment": "neutral", "score": 0.5}
        
    pipeline = get_sentiment_pipeline()
    
    if pipeline == "fallback" or pipeline is None:
        # Rule-based fallback sentiment analyzer
        text_lower = text.lower()
        positive_words = ["bullish", "buy", "growth", "profit", "gain", "increase", "up", "beat", "higher", "positive", "strong", "outperform"]
        negative_words = ["bearish", "sell", "loss", "decline", "down", "lower", "negative", "weak", "underperform", "fall", "drop", "slump"]
        
        pos_count = sum(1 for w in positive_words if w in text_lower)
        neg_count = sum(1 for w in negative_words if w in text_lower)
        
        if pos_count > neg_count:
            return {"sentiment": "positive", "score": round(0.5 + 0.1 * min(pos_count - neg_count, 4), 4)}
        elif neg_count > pos_count:
            return {"sentiment": "negative", "score": round(0.5 + 0.1 * min(neg_count - pos_count, 4), 4)}
        else:
            return {"sentiment": "neutral", "score": 0.5}
            
    try:
        # FinBERT expects maximum 512 tokens
        result = pipeline(text[:512])[0]
        return {
            "sentiment": result["label"].lower(), # positive/negative/neutral
            "score": round(float(result["score"]), 4)
        }
    except Exception as e:
        print(f"Error during FinBERT inference: {e}")
        return {"sentiment": "neutral", "score": 0.5}
