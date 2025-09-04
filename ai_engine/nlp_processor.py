import re
from typing import Dict, List, Optional
from textblob import TextBlob
import nltk
from collections import Counter

from .sentiment_analyzer import SentimentAnalyzer
from .theme_extractor import ThemeExtractor


class NLPProcessor:
    """
    Main NLP processing class that coordinates sentiment analysis, theme extraction,
    and other text processing tasks for journal entries.
    """
    def __init__(self):
        self.sentiment_analyzer = SentimentAnalyzer()
        self.theme_extractor = ThemeExtractor()
    
    def analyze_entry(self, text: str) -> Dict:
        """
        Comprehensive analysis of a journal entry.
        
        Args:
            text (str): The journal entry text
            
        Returns:
            Dict: Analysis results including sentiment, themes, entities, and metadata
        """
        if not text or not isinstance(text, str):
            return self._empty_analysis()
        
        try:
            # Basic text statistics
            word_count = len(text.split())
            char_count = len(text)
            sentence_count = len(nltk.sent_tokenize(text))
            
            # Sentiment analysis
            sentiment_result = self.sentiment_analyzer.analyze_sentiment(text)
            
            # Theme extraction
            themes = self.theme_extractor.extract_themes([text])
            
            # Entity extraction (simple approach)
            entities = self._extract_entities(text)
            
            # Reading time estimation (average 200 words per minute)
            reading_time = max(1, word_count // 200)
            
            return {
                # Sentiment data
                'sentiment_score': sentiment_result['sentiment_score'],
                'sentiment_label': sentiment_result['sentiment_label'],
                'confidence': sentiment_result['confidence'],
                'emotions_detected': sentiment_result['emotions_detected'],
                'dominant_emotion': sentiment_result['dominant_emotion'],
                
                # Theme and content analysis
                'themes': themes,
                'entities': entities,
                
                # Text statistics
                'word_count': word_count,
                'char_count': char_count,
                'sentence_count': sentence_count,
                'reading_time_minutes': reading_time,
                
                # Additional insights
                'subjectivity': sentiment_result['subjectivity'],
                'emotional_complexity': sentiment_result.get('emotional_complexity', 0),
                'processing_status': 'success'
            }
            
        except Exception as e:
            print(f"Error in analyze_entry: {e}")
            return self._empty_analysis(error=str(e))
    
    def _empty_analysis(self, error: str = None) -> Dict:
        """Return empty analysis structure"""
        return {
            'sentiment_score': 0.0,
            'sentiment_label': 'Neutral',
            'confidence': 0.5,
            'emotions_detected': {},
            'dominant_emotion': None,
            'themes': [],
            'entities': [],
            'word_count': 0,
            'char_count': 0,
            'sentence_count': 0,
            'reading_time_minutes': 0,
            'subjectivity': 0.0,
            'emotional_complexity': 0,
            'processing_status': 'error' if error else 'empty',
            'error': error
        }
    
    def _extract_entities(self, text: str) -> List[str]:
        """
        Extract named entities and important terms from text.
        Simple implementation - could be enhanced with spaCy or similar.
        """
        if not text:
            return []
        
        # Simple entity extraction patterns
        entities = []
        
        # Find capitalized words (potential names, places)
        capitalized_words = re.findall(r'\b[A-Z][a-z]+\b', text)
        
        # Filter out common words that aren't entities
        common_words = {
            'Today', 'Tomorrow', 'Yesterday', 'Monday', 'Tuesday', 'Wednesday', 
            'Thursday', 'Friday', 'Saturday', 'Sunday', 'January', 'February',
            'March', 'April', 'May', 'June', 'July', 'August', 'September',
            'October', 'November', 'December', 'I', 'The', 'This', 'That',
            'But', 'And', 'Or', 'So', 'When', 'Where', 'What', 'How', 'Why'
        }
        
        potential_entities = [word for word in capitalized_words 
                            if word not in common_words and len(word) > 2]
        
        # Count occurrences and keep most frequent
        entity_counts = Counter(potential_entities)
        entities = [entity for entity, count in entity_counts.most_common(10)]
        
        return entities
    
    def get_wellness_insights(self, text: str) -> Dict:
        """
        Get wellness-focused insights from a journal entry.
        """
        return self.sentiment_analyzer.get_wellness_insights(text)
    
    def analyze_batch(self, texts: List[str]) -> List[Dict]:
        """
        Analyze multiple journal entries in batch.
        """
        results = []
        for text in texts:
            if isinstance(text, str):
                results.append(self.analyze_entry(text))
            elif isinstance(text, dict) and 'content' in text:
                results.append(self.analyze_entry(text['content']))
            else:
                results.append(self._empty_analysis())
        
        return results
    
    def get_text_summary(self, text: str, max_sentences: int = 2) -> str:
        """
        Generate a brief summary of the journal entry.
        """
        if not text or len(text) < 100:
            return text
        
        sentences = nltk.sent_tokenize(text)
        if len(sentences) <= max_sentences:
            return text
        
        # Simple extractive summary - take first and most sentiment-heavy sentence
        sentiment_scores = []
        for sentence in sentences:
            blob = TextBlob(sentence)
            sentiment_scores.append((sentence, abs(blob.sentiment.polarity)))
        
        # Sort by sentiment intensity and take top sentence plus first sentence
        sorted_sentences = sorted(sentiment_scores, key=lambda x: x[1], reverse=True)
        
        summary_sentences = [sentences[0]]  # Always include first sentence
        if len(sentences) > 1 and sorted_sentences[0][0] != sentences[0]:
            summary_sentences.append(sorted_sentences[0][0])
        
        return ' '.join(summary_sentences)


class PromptGenerator:
    """
    Generates dynamic and empathetic prompts based on a user's journaling history.
    """
    def __init__(self):
        self.nlp_processor = NLPProcessor()
        
        # Empathetic prompt templates based on emotional state
        self.emotional_prompts = {
            'joy': [
                "What was the highlight of your day today?",
                "What's one thing that made you smile, and why?",
                "How can you carry this feeling of joy into tomorrow?",
                "Who or what are you most grateful for today?"
            ],
            'stress': [
                "What's one small step you can take to alleviate some stress?",
                "How did you find moments of calm today?",
                "What's on your mind that you need to express?",
                "What are you feeling most grateful for despite the challenges?"
            ],
            'sadness': [
                "What's one small act of kindness you could show yourself today?",
                "What's one thing you can look forward to?",
                "It's okay to feel sad. What do you need right now?",
                "What are you feeling most grateful for right now?"
            ],
            'anger': [
                "What triggered your feelings today, and how did you respond?",
                "How can you channel this energy in a constructive way?",
                "What would help you feel more at peace right now?",
                "What's one positive thing that happened today?"
            ],
            'anxiety': [
                "What's one thing you can control in this moment?",
                "How are you taking care of yourself today?",
                "What helps you feel more grounded?",
                "What's one small victory you had recently?"
            ],
            'neutral': [
                "What's one interesting thing you noticed today?",
                "What's a small victory you had today?",
                "What is something you're looking forward to?",
                "How did you grow or learn something new today?"
            ]
        }
        
        # Default prompts for new users
        self.default_prompts = [
            "Welcome to your journal! What's on your mind today?",
            "How are you feeling right now, and what's behind that feeling?",
            "What's one thing you're grateful for today?",
            "Describe your day in three words, then expand on one of them.",
            "What's something you learned about yourself recently?"
        ]
    
    def generate_prompt(self, recent_entries: List[Dict]) -> str:
        """
        Generates a dynamic prompt based on recent entries.
        """
        import random
        
        if not recent_entries:
            return random.choice(self.default_prompts)
        
        # Extract text content from recent entries
        entry_texts = []
        for entry in recent_entries:
            if isinstance(entry, dict):
                if 'content' in entry and isinstance(entry['content'], str):
                    entry_texts.append(entry['content'])
            elif isinstance(entry, str):
                entry_texts.append(entry)
        
        if not entry_texts:
            return random.choice(self.default_prompts)
        
        # Analyze the most recent entry
        last_entry = entry_texts[-1] if entry_texts else ""
        if last_entry:
            analysis = self.nlp_processor.analyze_entry(last_entry)
            dominant_emotion = analysis.get('dominant_emotion')
            
            # Choose prompt based on dominant emotion
            if dominant_emotion and dominant_emotion in self.emotional_prompts:
                return random.choice(self.emotional_prompts[dominant_emotion])
        
        # Fallback to neutral prompts
        return random.choice(self.emotional_prompts['neutral'])


# For backwards compatibility, you can also import individual components
__all__ = ['NLPProcessor', 'PromptGenerator', 'SentimentAnalyzer', 'ThemeExtractor']