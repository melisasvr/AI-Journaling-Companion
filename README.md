# AI Journaling Companion
- An AI-powered journaling application that provides dynamic prompts, sentiment and theme analysis, trend visualizations, and personalized insights all processed on-device for privacy.

## Presentation Video
- Check out the 5-7 minute demo of the AI Journaling Companion: [YouTube Link](https://www.youtube.com/watch?v=q_dk_sqXBW0)  


## Overview
- This project addresses the challenge of traditional journaling apps by offering an intelligent, empathetic companion. It analyzes entries to detect emotions, identify themes, track trends, and generate insights, helping users gain self-awareness and personal growth.

## Features
- **Dynamic Prompts**: Context-aware questions (e.g., "What’s a small victory you had today?") based on recent entries.
- **Sentiment Analysis**: Detects emotions (e.g., happiness, stress) using TextBlob.
- **Theme Extraction**: Identifies topics (e.g., work, family, personal growth) using NLTK keyword matching.
- **Trend Analysis**: Visualizes mood and sentiment trends over time with Plotly charts.
- **Insights Generation**: Provides personalized recommendations (e.g., "You’ve celebrated small victories") based on patterns.
- **Privacy**: Stores all data locally using SQLite, ensuring absolute privacy.

## Tech Stack
- **Language**: Python
- **UI**: Streamlit
- **Database**: SQLite
- **NLP**: TextBlob (sentiment), NLTK (themes)
- **Data Visualization**: Plotly, Pandas
- **Development**: Pre-trained models (no custom training), as permitted by the FAQ.

## Installation and Running the Prototype
1. **Clone the Repository**:
   ```bash
   git clone https://github.com/[your-username]/ai-journaling-companion.git
   cd ai-journaling-companion

2. Install Dependencies:
- `pip install -r requirements.txt`
- Run `python -m textblob.download_corpora` to install NLTK data.

3. Run the Application:
- `streamlit run app.py`
- Open the link (e.g., `http://localhost:8501`) in your browser.

## Design Choices and Thought Process
- Tool Selection: Used TextBlob and NLTK for quick, on-device analysis, balancing simplicity with insightfulness over training custom models.
- Trade-Offs: Keyword-based theme detection and basic trend regression (via trend_analyzer.py) offer efficiency but less nuance; SQLite ensures privacy but lacks cloud sync.
- Challenge: Normalizing unstructured journal data taught the value of robust data handling.

## Future Enhancements
- Integrate advanced NLP models for deeper emotion analysis.
- You can add a mobile or web interface for easier entry.
- Include calendar integration to correlate moods with events.

## Submission Notes
- Video recorded using Zoom, uploaded to YouTube per FAQ guidelines.
- All work finalized by 5:00 PM PDT, September 04, 2025.
