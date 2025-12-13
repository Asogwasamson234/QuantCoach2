"""Trading Journal AI - NLP Analysis Module"""

import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


def analyze_sentiment(journal_text: str):
    """Analyze sentiment of journal entries."""
    pass


def analyze_sentiment_batch(texts: List[str], model_name: str = None) -> List[Dict]:
    """Analyze a batch of texts and return sentiment/emotion scores.

    This function will attempt to use `transformers` if installed; otherwise
    it falls back to a simple rule-based polarity using a small lexicon.
    """
    results = []
    try:
        from transformers import pipeline

        model = pipeline(
            "sentiment-analysis", model=model_name or "distilbert-base-uncased"
        )
        for t in texts:
            out = model(t[:512])  # limit length
            results.append(
                {"text": t, "label": out[0]["label"], "score": float(out[0]["score"])}
            )
        return results
    except Exception:
        # Fallback: naive keyword-based polarity
        positive = {"good", "profit", "win", "gain", "confident", "confidence"}
        negative = {"loss", "lost", "bad", "fear", "regret", "panic"}
        for t in texts:
            t_low = t.lower() if t else ""
            pos = sum(1 for w in positive if w in t_low)
            neg = sum(1 for w in negative if w in t_low)
            if pos > neg:
                label = "POSITIVE"
                score = pos / (pos + neg) if (pos + neg) else 0.9
            elif neg > pos:
                label = "NEGATIVE"
                score = neg / (pos + neg) if (pos + neg) else 0.9
            else:
                label = "NEUTRAL"
                score = 0.5
            results.append({"text": t, "label": label, "score": score})
        return results
