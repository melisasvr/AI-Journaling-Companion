from textblob import TextBlob
from typing import Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SentimentAnalyzer:
    """Simple, reliable sentiment analyzer using TextBlob with emotion detection."""
    
    def __init__(self):
        # Basic emotion keywords for classification
        self.emotion_keywords = {
            'happy': ['happy', 'joy', 'excited', 'thrilled', 'delighted', 'cheerful', 'glad', 'pleased'],
            'sad': ['sad', 'depressed', 'down', 'upset', 'disappointed', 'heartbroken', 'blue'],
            'angry': ['angry', 'mad', 'furious', 'irritated', 'annoyed', 'frustrated', 'rage'],
            'anxious': ['anxious', 'worried', 'nervous', 'scared', 'stressed', 'overwhelmed', 'panic'],
            'grateful': ['grateful', 'thankful', 'blessed', 'appreciate', 'fortunate'],
            'calm': ['calm', 'peaceful', 'relaxed', 'content', 'serene', 'tranquil']
        }
    
    def analyze_sentiment(self, text: str) -> Dict:
        """Analyze sentiment and detect emotions in text."""
        if not text or not isinstance(text, str):
            return self._empty_analysis()
        
        try:
            # Get TextBlob sentiment
            blob = TextBlob(text)
            sentiment_score = blob.sentiment.polarity
            subjectivity = blob.sentiment.subjectivity
            
            # Detect emotions
            emotions = self._detect_emotions(text.lower())
            dominant_emotion = max(emotions.keys(), key=emotions.get) if emotions else None
            
            # Convert to label
            if sentiment_score > 0.1:
                sentiment_label = 'positive'
            elif sentiment_score < -0.1:
                sentiment_label = 'negative'
            else:
                sentiment_label = 'neutral'
            
            return {
                'sentiment_score': round(sentiment_score, 3),
                'sentiment_label': sentiment_label,
                'confidence': min(1.0, abs(sentiment_score) + 0.5),
                'emotions_detected': emotions,
                'dominant_emotion': dominant_emotion,
                'subjectivity': round(subjectivity, 3)
            }
            
        except Exception as e:
            logger.error(f"Sentiment analysis error: {e}")
            return self._empty_analysis()
    
    def _detect_emotions(self, text: str) -> Dict[str, int]:
        """Simple emotion detection based on keywords."""
        emotions = {}
        
        for emotion, keywords in self.emotion_keywords.items():
            count = sum(1 for keyword in keywords if keyword in text)
            if count > 0:
                emotions[emotion] = count
        
        return emotions
    
    def _empty_analysis(self) -> Dict:
        """Return default empty analysis."""
        return {
            'sentiment_score': 0.0,
            'sentiment_label': 'neutral',
            'confidence': 0.5,
            'emotions_detected': {},
            'dominant_emotion': None,
            'subjectivity': 0.0
        }
    
    def get_wellness_insights(self, text: str) -> Dict:
        """Generate wellness-focused insights from the text."""
        analysis = self.analyze_sentiment(text)
        
        # Simple wellness indicators
        wellness_keywords = {
            'positive_coping': ['exercise', 'walk', 'rest', 'sleep', 'talk', 'breathe'],
            'stress_signals': ['overwhelmed', 'pressure', 'deadline', 'rushed', 'panic'],
            'growth_mindset': ['learn', 'grow', 'improve', 'progress', 'achieve']
        }
        
        text_lower = text.lower()
        indicators_found = {}
        
        for category, keywords in wellness_keywords.items():
            found = [word for word in keywords if word in text_lower]
            if found:
                indicators_found[category] = found
        
        return {
            'sentiment_analysis': analysis,
            'wellness_indicators': indicators_found,
            'suggestions': self._get_simple_suggestions(analysis)
        }
    
    def _get_simple_suggestions(self, analysis: Dict) -> list:
        """Generate simple, supportive suggestions."""
        suggestions = []
        
        if analysis['sentiment_score'] < -0.2:
            suggestions.append("Remember to be kind to yourself")
        elif analysis['sentiment_score'] > 0.2:
            suggestions.append("It's wonderful that you're feeling positive")
        else:
            suggestions.append("Take time to reflect on your feelings")
        
        return suggestions