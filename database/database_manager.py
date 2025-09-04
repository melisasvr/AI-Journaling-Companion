import sqlite3
import json
import os
from datetime import datetime
from typing import List, Dict, Optional
import logging

# Configure logging for better error handling
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    """
    Manages SQLite database operations for the journaling app with on-device storage.
    Ensures privacy by keeping all data local and provides robust error handling.
    """
    def __init__(self, db_path: str = "journaling_app.db"):
        self.db_path = db_path
        self._initialize_database()
        # Note: To enhance privacy, ensure db_path is in a secure directory with restricted permissions
        # Example: os.chmod(self.db_path, 0o600) on Unix-like systems (not implemented here for portability)

    def _initialize_database(self) -> None:
        """Initialize the database schema if it doesn't exist."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                # Create entries table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS entries (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        content TEXT NOT NULL,
                        word_count INTEGER,
                        mood_rating REAL,
                        prompt_used TEXT,
                        sentiment_score REAL,
                        sentiment_label TEXT,
                        themes TEXT,
                        entities TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                # Create insights table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS insights (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        insight_type TEXT NOT NULL,
                        content TEXT NOT NULL,
                        data_range TEXT,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                conn.commit()
                logger.info("Database schema initialized successfully")
        except sqlite3.Error as e:
            logger.error(f"Failed to initialize database: {e}")
            raise RuntimeError(f"Database initialization failed: {e}")

    def create_entry(self, content: str, mood_rating: Optional[int] = None, prompt_used: Optional[str] = None) -> int:
        """Create a new journal entry and return its ID."""
        try:
            # Ensure mood_rating is float or None
            mood_rating = float(mood_rating) if mood_rating is not None else None
            word_count = len(content.split()) if content else 0

            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO entries (content, word_count, mood_rating, prompt_used)
                    VALUES (?, ?, ?, ?)
                ''', (content, word_count, mood_rating, prompt_used))
                conn.commit()
                return cursor.lastrowid
        except sqlite3.Error as e:
            logger.error(f"Error creating entry: {e}")
            raise RuntimeError(f"Failed to save entry: {e}")

    def read_entries(self, limit: Optional[int] = None, days_back: Optional[int] = None) -> List[Dict]:
        """Read journal entries with optional filtering."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                query = "SELECT * FROM entries"
                params = []
                
                if days_back:
                    query += " WHERE timestamp > datetime('now', ?)"
                    params.append(f'-{days_back} days')
                
                query += " ORDER BY timestamp DESC"
                
                if limit:
                    query += " LIMIT ?"
                    params.append(limit)
                
                cursor.execute(query, params)
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Error reading entries: {e}")
            return []

    def update_entry(self, entry_id: int, sentiment_score: float, sentiment_label: str, 
                    themes: List[str], entities: List[str], content: Optional[str] = None) -> bool:
        """Update an entry with AI analysis results and optionally update content."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                # Prepare update query
                query = '''
                    UPDATE entries 
                    SET sentiment_score = ?, sentiment_label = ?, themes = ?, entities = ?
                '''
                params = [sentiment_score, sentiment_label, json.dumps(themes), json.dumps(entities)]
                
                # If content is provided, update it and recalculate word_count
                if content is not None:
                    query += ", content = ?, word_count = ?"
                    params.extend([content, len(content.split())])
                
                query += " WHERE id = ?"
                params.append(entry_id)
                
                cursor.execute(query, params)
                conn.commit()
                return cursor.rowcount > 0
        except sqlite3.Error as e:
            logger.error(f"Error updating entry {entry_id}: {e}")
            return False

    def delete_entry(self, entry_id: int) -> bool:
        """Delete a specific journal entry."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM entries WHERE id = ?', (entry_id,))
                conn.commit()
                return cursor.rowcount > 0
        except sqlite3.Error as e:
            logger.error(f"Error deleting entry {entry_id}: {e}")
            return False

    def read_sentiment_trends(self, days_back: int = 30) -> List[Dict]:
        """Read sentiment data for trend analysis."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT 
                        DATE(timestamp) as date,
                        AVG(sentiment_score) as avg_sentiment
                    FROM entries 
                    WHERE timestamp >= datetime('now', ?)
                      AND sentiment_score IS NOT NULL
                    GROUP BY date
                    ORDER BY date
                ''', (f'-{days_back} days',))
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Error reading sentiment trends: {e}")
            return []

    def read_theme_frequency(self, days_back: int = 30) -> Dict[str, int]:
        """Read frequency of themes mentioned."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT themes FROM entries 
                    WHERE timestamp >= datetime('now', ?)
                      AND themes IS NOT NULL
                      AND themes != 'null'
                      AND themes != ''
                ''', (f'-{days_back} days',))
                
                theme_counts = {}
                for row in cursor.fetchall():
                    if row[0]:
                        try:
                            # Ensure themes are always treated as JSON lists
                            themes = json.loads(row[0]) if isinstance(row[0], str) else row[0]
                            if isinstance(themes, list):
                                for theme in themes:
                                    if theme and isinstance(theme, str) and theme.strip():
                                        theme_counts[theme.strip()] = theme_counts.get(theme.strip(), 0) + 1
                            elif isinstance(themes, str) and themes.strip():
                                # Handle edge case where themes is a single string
                                theme_counts[themes.strip()] = theme_counts.get(themes.strip(), 0) + 1
                        except (json.JSONDecodeError, TypeError) as e:
                            logger.warning(f"Invalid theme format in entry: {row[0]}, error: {e}")
                            continue
                return theme_counts
        except sqlite3.Error as e:
            logger.error(f"Error reading theme frequency: {e}")
            return {}

    def create_insight(self, insight_type: str, content: str, data_range: str) -> None:
        """Create a new insight record."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO insights (insight_type, content, data_range)
                    VALUES (?, ?, ?)
                ''', (insight_type, content, data_range))
                conn.commit()
        except sqlite3.Error as e:
            logger.error(f"Error creating insight: {e}")
            raise RuntimeError(f"Failed to save insight: {e}")

    def read_recent_insights(self, limit: int = 5) -> List[Dict]:
        """Read recent generated insights."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT * FROM insights 
                    ORDER BY created_at DESC 
                    LIMIT ?
                ''', (limit,))
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Error reading insights: {e}")
            return []

    def delete_insight(self, insight_id: int) -> bool:
        """Delete a specific insight."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM insights WHERE id = ?', (insight_id,))
                conn.commit()
                return cursor.rowcount > 0
        except sqlite3.Error as e:
            logger.error(f"Error deleting insight {insight_id}: {e}")
            return False

    def debug_entries(self) -> List[Dict]:
        """Debug: Get all entries."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM entries ORDER BY timestamp DESC')
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Error debugging entries: {e}")
            return []

    def debug_sentiment_data(self, days_back: int = 30) -> List[Dict]:
        """Debug: Get sentiment and mood data."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT 
                        id,
                        timestamp,
                        mood_rating,
                        sentiment_score,
                        sentiment_label,
                        themes
                    FROM entries 
                    WHERE timestamp >= datetime('now', ?)
                    ORDER BY timestamp DESC
                ''', (f'-{days_back} days',))
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Error debugging sentiment data: {e}")
            return []