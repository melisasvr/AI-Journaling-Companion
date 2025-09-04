from typing import List
import re
import logging
from collections import Counter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ThemeExtractor:
    """Simple theme extraction using keyword matching and frequency analysis."""
    
    def __init__(self):
        # Common themes in journaling with their keywords
        self.theme_keywords = {
            'work': ['work', 'job', 'office', 'meeting', 'project', 'boss', 'colleague', 'deadline', 'career'],
            'family': ['family', 'mom', 'dad', 'sister', 'brother', 'parent', 'child', 'kids', 'mother', 'father'],
            'relationships': ['friend', 'boyfriend', 'girlfriend', 'relationship', 'love', 'dating', 'partner'],
            'health': ['health', 'doctor', 'medicine', 'exercise', 'gym', 'sick', 'tired', 'energy', 'workout'],
            'personal_growth': ['learn', 'grow', 'improve', 'goal', 'progress', 'achieve', 'develop', 'change'],
            'hobbies': ['book', 'movie', 'music', 'art', 'cooking', 'travel', 'hobby', 'fun', 'creative'],
            'self_care': ['rest', 'sleep', 'relax', 'meditation', 'therapy', 'self-care', 'peaceful', 'calm'],
            'school': ['school', 'class', 'teacher', 'student', 'homework', 'exam', 'study', 'university'],
            'money': ['money', 'budget', 'finance', 'expensive', 'cheap', 'cost', 'pay', 'salary', 'shopping'],
            'emotions': ['feel', 'feeling', 'emotion', 'mood', 'happy', 'sad', 'angry', 'worried', 'excited']
        }
        
        # Words to ignore when analyzing themes
        self.stop_words = {
            'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', 'your', 'yours',
            'yourself', 'he', 'him', 'his', 'himself', 'she', 'her', 'hers', 'herself', 'it',
            'its', 'itself', 'they', 'them', 'their', 'theirs', 'themselves', 'what', 'which',
            'who', 'whom', 'this', 'that', 'these', 'those', 'am', 'is', 'are', 'was', 'were',
            'be', 'been', 'being', 'have', 'has', 'had', 'having', 'do', 'does', 'did', 'doing',
            'a', 'an', 'the', 'and', 'but', 'if', 'or', 'because', 'as', 'until', 'while', 'of',
            'at', 'by', 'for', 'with', 'through', 'during', 'before', 'after', 'above', 'below',
            'up', 'down', 'in', 'out', 'on', 'off', 'over', 'under', 'again', 'further', 'then',
            'once', 'here', 'there', 'when', 'where', 'why', 'how', 'all', 'any', 'both', 'each',
            'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not', 'only', 'own',
            'same', 'so', 'than', 'too', 'very', 'can', 'will', 'just', 'should', 'now', 'today',
            'yesterday', 'tomorrow', 'get', 'got', 'go', 'went', 'come', 'came', 'like', 'really',
            'time', 'way', 'day', 'good', 'bad', 'make', 'made', 'think', 'thought', 'know', 'knew'
        }
    
    def extract_themes(self, texts: List[str]) -> List[str]:
        """Extract themes from a list of journal entries."""
        if not texts or not any(texts):
            return []
        
        try:
            # Combine all texts and clean them
            combined_text = ' '.join(str(text) for text in texts if text).lower()
            combined_text = self._clean_text(combined_text)
            
            # Score themes based on keyword matches
            theme_scores = {}
            for theme, keywords in self.theme_keywords.items():
                score = self._calculate_theme_score(combined_text, keywords)
                if score > 0:
                    theme_scores[theme] = score
            
            # Sort themes by score and return top ones
            sorted_themes = sorted(theme_scores.items(), key=lambda x: x[1], reverse=True)
            
            # Return top 5 themes, or fewer if not enough found
            return [theme for theme, score in sorted_themes[:5]]
            
        except Exception as e:
            logger.error(f"Theme extraction error: {e}")
            return []
    
    def _clean_text(self, text: str) -> str:
        """Clean and preprocess text for theme analysis."""
        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Remove punctuation but keep word boundaries
        text = re.sub(r'[^\w\s]', ' ', text)
        
        return text
    
    def _calculate_theme_score(self, text: str, keywords: List[str]) -> int:
        """Calculate how strongly a theme appears in the text."""
        score = 0
        
        for keyword in keywords:
            # Use word boundaries to match whole words only
            pattern = r'\b' + re.escape(keyword) + r'\b'
            matches = len(re.findall(pattern, text))
            score += matches
        
        return score
    
    def get_theme_details(self, texts: List[str]) -> dict:
        """Get detailed theme analysis with scores and keywords found."""
        if not texts or not any(texts):
            return {}
        
        try:
            combined_text = ' '.join(str(text) for text in texts if text).lower()
            combined_text = self._clean_text(combined_text)
            
            theme_details = {}
            for theme, keywords in self.theme_keywords.items():
                score = 0
                found_keywords = []
                
                for keyword in keywords:
                    pattern = r'\b' + re.escape(keyword) + r'\b'
                    matches = re.findall(pattern, combined_text)
                    if matches:
                        score += len(matches)
                        found_keywords.extend(matches)
                
                if score > 0:
                    theme_details[theme] = {
                        'score': score,
                        'keywords_found': list(set(found_keywords)),
                        'frequency': score / len(keywords) if keywords else 0
                    }
            
            return theme_details
            
        except Exception as e:
            logger.error(f"Theme details error: {e}")
            return {}
    
    def extract_custom_themes(self, texts: List[str], min_frequency: int = 2) -> List[str]:
        """Extract themes by finding frequently mentioned words (beyond predefined themes)."""
        if not texts or not any(texts):
            return []
        
        try:
            combined_text = ' '.join(str(text) for text in texts if text).lower()
            combined_text = self._clean_text(combined_text)
            
            # Split into words and filter
            words = combined_text.split()
            filtered_words = [
                word for word in words 
                if len(word) > 3 and word not in self.stop_words
            ]
            
            # Count word frequency
            from collections import Counter
            word_counts = Counter(filtered_words)
            
            # Return words that appear frequently enough
            frequent_words = [
                word for word, count in word_counts.items() 
                if count >= min_frequency
            ]
            
            return frequent_words[:10]  # Limit to top 10
            
        except Exception as e:
            logger.error(f"Custom theme extraction error: {e}")
            return []