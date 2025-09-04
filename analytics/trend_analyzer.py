from typing import List, Dict, Optional
import json
import logging
from datetime import datetime, timedelta
from collections import Counter
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TrendAnalyzer:
    """Analyze trends and patterns in journaling data with chart generation."""
    
    def __init__(self):
        self.time_windows = {
            'weekly': 7,
            'monthly': 30,
            'quarterly': 90
        }
    
    def calculate_trend(self, entries: List[Dict]) -> Dict:
        """Calculate sentiment trend from journal entries."""
        if not entries:
            return self._empty_trend_result("No entries available")
        
        try:
            # Extract sentiment data with proper error handling
            sentiment_data = []
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                
                sentiment_score = entry.get('sentiment_score')
                timestamp = entry.get('timestamp')
                
                if sentiment_score is not None and timestamp:
                    try:
                        # Parse timestamp safely
                        if isinstance(timestamp, str):
                            # Handle different timestamp formats
                            clean_timestamp = timestamp.replace('Z', '+00:00')
                            if '.' in clean_timestamp:
                                # Handle microseconds
                                clean_timestamp = clean_timestamp.split('.')[0] + '+00:00'
                            dt = datetime.fromisoformat(clean_timestamp.replace('+00:00', ''))
                        else:
                            dt = timestamp
                        
                        sentiment_data.append({
                            'date': dt,
                            'sentiment': float(sentiment_score)
                        })
                    except (ValueError, TypeError) as e:
                        logger.warning(f"Failed to parse timestamp {timestamp}: {e}")
                        continue
            
            if len(sentiment_data) < 2:
                return self._empty_trend_result("Insufficient data for trend analysis")
            
            # Sort by date
            sentiment_data.sort(key=lambda x: x['date'])
            
            # Calculate trend
            dates = [item['date'] for item in sentiment_data]
            scores = [item['sentiment'] for item in sentiment_data]
            
            # Simple trend calculation using first and last values
            time_span = (dates[-1] - dates[0]).days
            if time_span == 0:
                trend_direction = 'Stable'
                slope = 0.0
            else:
                slope = (scores[-1] - scores[0]) / time_span
                if slope > 0.01:
                    trend_direction = 'Improving'
                elif slope < -0.01:
                    trend_direction = 'Declining'
                else:
                    trend_direction = 'Stable'
            
            # Calculate volatility (standard deviation)
            avg_sentiment = sum(scores) / len(scores)
            volatility = (sum((score - avg_sentiment) ** 2 for score in scores) / len(scores)) ** 0.5
            
            return {
                'trend': trend_direction,
                'slope': round(slope, 4),
                'volatility': round(volatility, 3),
                'average_sentiment': round(avg_sentiment, 3),
                'entry_count': len(sentiment_data),
                'time_span_days': time_span,
                'data_points': len(sentiment_data)
            }
            
        except Exception as e:
            logger.error(f"Error calculating trend: {e}")
            return self._empty_trend_result(f"Analysis error: {str(e)}")
    
    def detect_patterns(self, entries: List[Dict], time_range: str = 'weekly') -> List[str]:
        """Detect patterns in recent journal entries."""
        if not entries:
            return ["No entries to analyze patterns from."]
        
        days_back = self.time_windows.get(time_range, 7)
        patterns = []
        
        try:
            # Filter recent entries safely
            recent_entries = []
            cutoff_date = datetime.now() - timedelta(days=days_back)
            
            for entry in entries:
                if not isinstance(entry, dict) or not entry.get('timestamp'):
                    continue
                
                try:
                    timestamp = entry['timestamp']
                    if isinstance(timestamp, str):
                        clean_timestamp = timestamp.replace('Z', '+00:00').split('.')[0]
                        entry_date = datetime.fromisoformat(clean_timestamp)
                    else:
                        entry_date = timestamp
                    
                    if entry_date >= cutoff_date:
                        recent_entries.append(entry)
                except (ValueError, TypeError):
                    continue
            
            if not recent_entries:
                return [f"No entries found in the last {days_back} days."]
            
            # Analyze consistency
            if len(recent_entries) >= days_back * 0.5:  # At least half the days
                patterns.append(f"Great consistency! You wrote {len(recent_entries)} entries in {days_back} days.")
            
            # Analyze sentiment patterns
            sentiment_scores = []
            for entry in recent_entries:
                score = entry.get('sentiment_score')
                if score is not None:
                    try:
                        sentiment_scores.append(float(score))
                    except (ValueError, TypeError):
                        continue
            
            if sentiment_scores:
                avg_sentiment = sum(sentiment_scores) / len(sentiment_scores)
                if avg_sentiment > 0.2:
                    patterns.append("Your recent entries show predominantly positive emotions.")
                elif avg_sentiment < -0.2:
                    patterns.append("You've been processing some challenging emotions recently.")
                else:
                    patterns.append("Your emotional tone has been fairly balanced.")
            
            # Analyze theme patterns
            all_themes = []
            for entry in recent_entries:
                themes = entry.get('themes')
                if themes:
                    try:
                        # Handle different theme formats
                        if isinstance(themes, str):
                            parsed_themes = json.loads(themes)
                        else:
                            parsed_themes = themes
                        
                        if isinstance(parsed_themes, list):
                            all_themes.extend(parsed_themes)
                        elif isinstance(parsed_themes, str):
                            all_themes.append(parsed_themes)
                    except (json.JSONDecodeError, TypeError):
                        continue
            
            if all_themes:
                theme_counts = Counter(all_themes)
                top_themes = theme_counts.most_common(2)
                if top_themes and top_themes[0][1] >= 3:
                    theme_name = top_themes[0][0].replace('_', ' ').title()
                    patterns.append(f"You've been thinking a lot about {theme_name.lower()}.")
            
            # Analyze mood patterns
            mood_ratings = []
            for entry in recent_entries:
                mood = entry.get('mood_rating')
                if mood is not None:
                    try:
                        mood_val = float(mood)
                        if 1 <= mood_val <= 10:
                            mood_ratings.append(mood_val)
                    except (ValueError, TypeError):
                        continue
            
            if len(mood_ratings) > 1:
                avg_mood = sum(mood_ratings) / len(mood_ratings)
                mood_range = max(mood_ratings) - min(mood_ratings)
                
                if avg_mood >= 7:
                    patterns.append("Your self-rated mood has been quite positive.")
                elif avg_mood <= 4:
                    patterns.append("Your mood ratings suggest you've been having a tough time.")
                
                if mood_range <= 2:
                    patterns.append("Your mood has been remarkably stable.")
                elif mood_range >= 6:
                    patterns.append("Your mood has shown significant variation.")
            
            return patterns if patterns else ["Keep writing to discover meaningful patterns!"]
            
        except Exception as e:
            logger.error(f"Error detecting patterns: {e}")
            return ["Unable to analyze patterns due to data processing error."]
    
    def get_time_series(self, entries: List[Dict]) -> Dict:
        """Get time series data for charting."""
        if not entries:
            return {'dates': [], 'scores': [], 'moods': []}
        
        try:
            time_series_data = []
            
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                
                timestamp = entry.get('timestamp')
                sentiment_score = entry.get('sentiment_score')
                mood_rating = entry.get('mood_rating')
                
                if timestamp:
                    try:
                        # Parse timestamp
                        if isinstance(timestamp, str):
                            clean_timestamp = timestamp.replace('Z', '+00:00').split('.')[0]
                            date_obj = datetime.fromisoformat(clean_timestamp)
                        else:
                            date_obj = timestamp
                        
                        time_series_data.append({
                            'date': date_obj.strftime('%Y-%m-%d'),
                            'sentiment': float(sentiment_score) if sentiment_score is not None else None,
                            'mood': float(mood_rating) if mood_rating is not None else None
                        })
                    except (ValueError, TypeError):
                        continue
            
            # Sort by date
            time_series_data.sort(key=lambda x: x['date'])
            
            return {
                'dates': [item['date'] for item in time_series_data],
                'scores': [item['sentiment'] for item in time_series_data],
                'moods': [item['mood'] for item in time_series_data]
            }
            
        except Exception as e:
            logger.error(f"Error getting time series: {e}")
            return {'dates': [], 'scores': [], 'moods': []}
    
    def create_sentiment_trend_chart(self, entries: List[Dict], title: str = "Sentiment Trend") -> go.Figure:
        """Create a Plotly sentiment trend chart."""
        time_series = self.get_time_series(entries)
        
        if not time_series['dates']:
            # Return empty chart
            fig = go.Figure()
            fig.add_annotation(
                text="No data available for chart",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False
            )
            fig.update_layout(title=title)
            return fig
        
        # Create DataFrame for easier plotting
        df = pd.DataFrame({
            'Date': pd.to_datetime(time_series['dates']),
            'Sentiment': time_series['scores']
        })
        
        # Remove rows with None sentiment
        df = df.dropna(subset=['Sentiment'])
        
        if df.empty:
            fig = go.Figure()
            fig.add_annotation(
                text="No sentiment data available",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False
            )
            fig.update_layout(title=title)
            return fig
        
        # Create line chart
        fig = px.line(df, x='Date', y='Sentiment', title=title)
        
        # Add zero line
        fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
        
        # Customize layout
        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Sentiment Score",
            yaxis=dict(range=[-1, 1]),
            showlegend=False
        )
        
        return fig
    
    def create_mood_distribution_chart(self, entries: List[Dict]) -> go.Figure:
        """Create a mood distribution histogram."""
        mood_ratings = []
        
        for entry in entries:
            if isinstance(entry, dict):
                mood = entry.get('mood_rating')
                if mood is not None:
                    try:
                        mood_val = float(mood)
                        if 1 <= mood_val <= 10:
                            mood_ratings.append(mood_val)
                    except (ValueError, TypeError):
                        continue
        
        if not mood_ratings:
            fig = go.Figure()
            fig.add_annotation(
                text="No mood data available",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False
            )
            fig.update_layout(title="Mood Distribution")
            return fig
        
        # Create histogram
        fig = px.histogram(
            x=mood_ratings,
            nbins=10,
            title="Mood Rating Distribution",
            labels={'x': 'Mood Rating', 'y': 'Frequency'}
        )
        
        fig.update_layout(
            xaxis=dict(range=[0.5, 10.5]),
            showlegend=False
        )
        
        return fig
    
    def _empty_trend_result(self, reason: str) -> Dict:
        """Return empty trend result with reason."""
        return {
            'trend': 'No data',
            'slope': 0.0,
            'volatility': 0.0,
            'average_sentiment': 0.0,
            'entry_count': 0,
            'time_span_days': 0,
            'data_points': 0,
            'reason': reason
        }