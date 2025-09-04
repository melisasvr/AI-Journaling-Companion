from typing import Dict, List
import json
from datetime import datetime, timedelta
from collections import Counter
import statistics

class InsightGenerator:
    """
    Generates personalized insights and summaries from journal entries.
    """
    
    def __init__(self):
        self.wellness_phrases = {
            'positive_coping': [
                'exercised', 'meditated', 'walked', 'talked to', 'breathed deeply',
                'took a break', 'rested', 'slept well', 'ate healthy'
            ],
            'stress_indicators': [
                'overwhelmed', 'stressed', 'anxious', 'worried', 'pressure',
                'deadline', 'rushed', 'panic', 'tense'
            ],
            'growth_language': [
                'learned', 'grew', 'improved', 'progress', 'achieved',
                'accomplished', 'succeeded', 'developed'
            ],
            'social_connection': [
                'friends', 'family', 'talked', 'connected', 'shared',
                'together', 'support', 'helped'
            ]
        }
    
    def generate_summary(self, entries: List[Dict], period: str = 'weekly') -> str:
        """
        Generate an insightful summary of journal entries.
        
        Args:
            entries: List of journal entries with content and metadata
            period: 'weekly', 'monthly', or 'custom'
        """
        if not entries:
            return "Start writing more entries to see personalized insights!"
        
        # Extract relevant data
        sentiment_scores = []
        themes = []
        emotions = []
        mood_ratings = []
        contents = []
        
        for entry in entries:
            if isinstance(entry, dict):
                # Sentiment data
                if entry.get('sentiment_score') is not None:
                    sentiment_scores.append(entry['sentiment_score'])
                
                # Themes
                if entry.get('themes'):
                    entry_themes = entry['themes']
                    if isinstance(entry_themes, str):
                        try:
                            entry_themes = json.loads(entry_themes)
                        except json.JSONDecodeError:
                            entry_themes = [entry_themes] if entry_themes else []
                    
                    if isinstance(entry_themes, list):
                        themes.extend(entry_themes)
                
                # Mood ratings
                if entry.get('mood_rating') and entry['mood_rating'] > 0:
                    mood_ratings.append(entry['mood_rating'])
                
                # Content for pattern analysis
                if entry.get('content'):
                    contents.append(entry['content'])
                
                # Dominant emotions
                if entry.get('dominant_emotion'):
                    emotions.append(entry['dominant_emotion'])
        
        # Generate insights
        insights = []
        
        # Sentiment trend insight
        if sentiment_scores:
            avg_sentiment = statistics.mean(sentiment_scores)
            if avg_sentiment > 0.2:
                insights.append("Your recent entries show a generally positive outlook")
            elif avg_sentiment < -0.2:
                insights.append("You've been processing some challenging emotions")
            else:
                insights.append("Your emotional state has been quite balanced")
        
        # Theme insights
        if themes:
            theme_counts = Counter(themes)
            top_theme = theme_counts.most_common(1)[0][0] if theme_counts else None
            if top_theme:
                theme_name = top_theme.replace('_', ' ').title()
                insights.append(f"You've been thinking a lot about {theme_name.lower()}")
        
        # Mood pattern insights
        if mood_ratings:
            avg_mood = statistics.mean(mood_ratings)
            if avg_mood >= 7:
                insights.append("Your self-reported mood has been quite good")
            elif avg_mood <= 4:
                insights.append("You've been rating your mood on the lower side")
            
            # Look for mood variability
            if len(mood_ratings) > 3:
                mood_std = statistics.stdev(mood_ratings)
                if mood_std > 2.5:
                    insights.append("Your mood has been quite variable")
        
        # Wellness pattern insights
        wellness_insights = self._analyze_wellness_patterns(contents)
        insights.extend(wellness_insights)
        
        # Emotional pattern insights
        if emotions:
            emotion_counts = Counter(emotions)
            top_emotion = emotion_counts.most_common(1)[0][0] if emotion_counts else None
            if top_emotion:
                insights.append(f"The emotion that came up most was {top_emotion}")
        
        # Combine insights into a narrative
        if not insights:
            return "Keep writing to discover patterns in your thoughts and feelings."
        
        # Create a flowing narrative
        summary = self._create_narrative_summary(insights, period, len(entries))
        return summary
    
    def _analyze_wellness_patterns(self, contents: List[str]) -> List[str]:
        """Analyze wellness-related patterns in journal content."""
        insights = []
        
        if not contents:
            return insights
        
        # Combine all content
        all_text = ' '.join(contents).lower()
        
        # Check for positive coping strategies
        coping_count = sum(1 for phrase in self.wellness_phrases['positive_coping'] 
                          if phrase in all_text)
        
        if coping_count >= 3:
            insights.append("you've been using healthy coping strategies")
        
        # Check for stress indicators
        stress_count = sum(1 for phrase in self.wellness_phrases['stress_indicators'] 
                          if phrase in all_text)
        
        if stress_count >= 3:
            insights.append("there are signs you've been managing stress")
        
        # Check for growth language
        growth_count = sum(1 for phrase in self.wellness_phrases['growth_language'] 
                          if phrase in all_text)
        
        if growth_count >= 2:
            insights.append("you've been focused on personal growth")
        
        # Check for social connection
        social_count = sum(1 for phrase in self.wellness_phrases['social_connection'] 
                          if phrase in all_text)
        
        if social_count >= 2:
            insights.append("social connections have been important to you")
        
        return insights
    
    def _create_narrative_summary(self, insights: List[str], period: str, entry_count: int) -> str:
        """Create a flowing narrative from individual insights."""
        if not insights:
            return f"You've written {entry_count} entries this {period}. Keep exploring your thoughts and feelings!"
        
        # Start with a warm opening
        openings = [
            f"Looking at your {period} entries, here's what stands out:",
            f"Your {period} writing reveals some interesting patterns:",
            f"This {period}, your journal shows that:"
        ]
        
        import random
        summary = random.choice(openings) + " "
        
        # Combine insights naturally
        if len(insights) == 1:
            summary += insights[0].capitalize() + "."
        elif len(insights) == 2:
            summary += insights[0].capitalize() + ", and " + insights[1] + "."
        else:
            # For multiple insights, create a flowing narrative
            summary += insights[0].capitalize() + ". Additionally, " + insights[1]
            
            if len(insights) > 2:
                summary += ", and " + insights[2]
            
            summary += "."
        
        # Add an encouraging closing
        closings = [
            " Keep exploring these patterns as they can offer valuable self-insights.",
            " These observations might help you understand yourself better.",
            " Consider how these patterns align with your personal goals.",
            " Your awareness of these patterns is a sign of growing self-understanding."
        ]
        
        summary += random.choice(closings)
        
        return summary
    
    def generate_weekly_insight(self, entries: List[Dict]) -> str:
        """Generate a specific weekly insight."""
        return self.generate_summary(entries, 'weekly')
    
    def generate_monthly_insight(self, entries: List[Dict]) -> str:
        """Generate a specific monthly insight."""
        return self.generate_summary(entries, 'monthly')
    
    def get_pattern_insights(self, entries: List[Dict]) -> Dict:
        """Get structured pattern insights."""
        if not entries:
            return {'patterns': [], 'recommendations': []}
        
        contents = [entry.get('content', '') for entry in entries if entry.get('content')]
        
        patterns = []
        recommendations = []
        
        # Analyze patterns
        wellness_patterns = self._analyze_wellness_patterns(contents)
        patterns.extend(wellness_patterns)
        
        # Generate recommendations based on patterns
        if 'stress' in ' '.join(patterns):
            recommendations.append("Consider incorporating more stress-reduction techniques")
        
        if 'growth' in ' '.join(patterns):
            recommendations.append("Keep nurturing your growth mindset")
        
        if 'social' in ' '.join(patterns):
            recommendations.append("Your social connections seem valuable - continue nurturing them")
        
        return {
            'patterns': patterns,
            'recommendations': recommendations,
            'pattern_count': len(patterns)
        }