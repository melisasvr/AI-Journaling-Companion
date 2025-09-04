import streamlit as st
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta
import json

# Import our custom modules
from database.database_manager import DatabaseManager
from ai_engine.nlp_processor import NLPProcessor, PromptGenerator
from analytics.trend_analyzer import TrendAnalyzer
from analytics.insight_generator import InsightGenerator

# Configure Streamlit page
st.set_page_config(
    page_title="AI Journaling Companion",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #4A90E2;
        text-align: center;
        margin-bottom: 2rem;
    }
    .insight-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #4A90E2;
        margin: 1rem 0;
        color: #1a1a1a;
    }
    .insight-card h3, .insight-card p {
        color: #1a1a1a !important;
    }
    .prompt-box {
        background-color: #e8f4f8;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
        font-style: italic;
        color: #1a1a1a;
    }
    textarea[placeholder] {
        color: #cccccc !important;
    }
    textarea {
        color: #1a1a1a !important;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'db_manager' not in st.session_state:
    st.session_state.db_manager = DatabaseManager()
    st.session_state.nlp_processor = NLPProcessor()
    st.session_state.prompt_generator = PromptGenerator()
    st.session_state.trend_analyzer = TrendAnalyzer()
    st.session_state.insight_generator = InsightGenerator()
    st.session_state.last_mood_rating = 5  # ← Remember last mood rating

# Sidebar navigation
with st.sidebar:
    st.title("🧠 AI Journal")
    page = st.selectbox(
        "Navigate",
        ["✍️ Write Entry", "📊 Dashboard", "💡 Insights", "⚙️ Settings"],
        index=0
    )
    
    st.markdown("---")
    
    # Quick stats in sidebar
    recent_entries = st.session_state.db_manager.read_entries(limit=10)
    st.metric("Total Entries", len(recent_entries))
    
    if recent_entries:
        sentiment_entries = [e for e in recent_entries if e.get('sentiment_score') is not None]
        if sentiment_entries:
            avg_sentiment = sum([e['sentiment_score'] for e in sentiment_entries]) / len(sentiment_entries)
            sentiment_emoji = "😊" if avg_sentiment > 0.1 else "😞" if avg_sentiment < -0.1 else "😐"
            st.metric("Recent Mood", f"{sentiment_emoji} {avg_sentiment:.2f}")
        else:
            st.metric("Recent Mood", "No data")

# Main content area
if page == "✍️ Write Entry":
    st.markdown('<h1 class="main-header">✏️ Your Journal Space</h1>', unsafe_allow_html=True)
    
    # Generate and display smart prompt
    recent_entries = st.session_state.db_manager.read_entries(limit=5)
    smart_prompt = st.session_state.prompt_generator.generate_prompt(recent_entries)
    
    st.markdown(f'<div class="prompt-box">💭 {smart_prompt}</div>', unsafe_allow_html=True)
    
    # Entry form
    with st.form("journal_entry_form", clear_on_submit=True):
        entry_text = st.text_area(
            "What's on your mind?", 
            height=200, 
            placeholder="Start writing... Let your thoughts flow freely."
        )
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            # Use last_mood_rating as default
            mood_rating = st.slider(
                "How are you feeling? (1-10)", 
                1, 10, 
                st.session_state.last_mood_rating,
                help="Rate your overall mood"
            )
        
        with col2:
            submitted = st.form_submit_button("Save Entry 💾", use_container_width=True)
    
    if submitted and entry_text.strip():
        # Process the entry with AI
        analysis = st.session_state.nlp_processor.analyze_entry(entry_text)
        
        # Save to database
        entry_id = st.session_state.db_manager.create_entry(
            content=entry_text,
            mood_rating=mood_rating,
            prompt_used=smart_prompt
        )
        
        # Update with analysis
        st.session_state.db_manager.update_entry(
            entry_id=entry_id,
            sentiment_score=analysis['sentiment_score'],
            sentiment_label=analysis['sentiment_label'],
            themes=analysis['themes'],
            entities=analysis['entities']
        )
        
        st.success("✅ Entry saved! Your thoughts have been recorded.")
        
        # Show immediate feedback
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Word Count", analysis['word_count'])
        with col2:
            st.metric("Sentiment", analysis['sentiment_label'])
        with col3:
            themes_str = ", ".join(analysis['themes'][:2]) if analysis['themes'] else "General"
            st.metric("Main Themes", themes_str)

        # 👉 Save this mood rating as default for next time
        st.session_state.last_mood_rating = mood_rating

elif page == "📊 Dashboard":
    st.markdown('<h1 class="main-header">📊 Your Journaling Journey</h1>', unsafe_allow_html=True)
    
    # Get data for visualizations
    entries = st.session_state.db_manager.read_entries(limit=50)
    
    if not entries:
        st.info("Start journaling to see your dashboard come to life! 📈")
    else:
        # Time range selector
        col1, col2 = st.columns([3, 1])
        with col2:
            days_back = st.selectbox("Time Range", [7, 14, 30, 90], index=2)
        
        # Filter entries by date
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        filtered_entries = [
            e for e in entries 
            if datetime.strptime(e['timestamp'][:10], '%Y-%m-%d') >= start_date
        ]

        # Sentiment Trend Chart
        if any(e.get('sentiment_score') is not None for e in filtered_entries):
            df_trend = pd.DataFrame({
                'Date': pd.to_datetime([e['timestamp'] for e in filtered_entries]),
                'Sentiment Score': [e['sentiment_score'] for e in filtered_entries]
            }).sort_values('Date')
            
            fig_trend = px.line(
                df_trend,
                x='Date',
                y='Sentiment Score',
                title='📈 Your Emotional Journey',
                labels={'Sentiment Score': 'Sentiment Score', 'Date': 'Date'}
            )
            fig_trend.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
            fig_trend.update_layout(
                xaxis_title="Date",
                yaxis_title="Sentiment Score",
                showlegend=False
            )
            st.plotly_chart(fig_trend, use_container_width=True)
        else:
            st.warning("No sentiment data to display.")

        # Theme & Mood side-by-side
        col1, col2 = st.columns(2)

        # Theme analysis
        with col1:
            theme_freq = st.session_state.db_manager.read_theme_frequency(days_back)
            if theme_freq:
                df_themes = pd.DataFrame(
                    sorted(theme_freq.items(), key=lambda x: x[1], reverse=True),
                    columns=['Theme', 'Frequency']
                )
                fig_themes = px.bar(
                    df_themes, 
                    x='Frequency', 
                    y='Theme',
                    orientation='h',
                    title='🏷️ What You Think About Most'
                )
                fig_themes.update_layout(
                    xaxis_title="Frequency",
                    yaxis_title="Theme",
                    showlegend=False,
                    height=400
                )
                st.plotly_chart(fig_themes, use_container_width=True)
            else:
                st.warning("No themes found in recent entries.")

        # Mood distribution
        with col2:
            moods = []
            for entry in entries:
                rating = entry.get('mood_rating')
                if rating is not None:
                    try:
                        num_rating = float(rating)
                        if 1 <= num_rating <= 10:
                            moods.append(num_rating)
                    except (ValueError, TypeError):
                        continue  # Skip invalid values

            if moods:
                fig_mood = px.histogram(
                    x=moods,
                    nbins=10,
                    title='😊 Mood Distribution',
                    labels={'x': 'Mood Rating', 'y': 'Count'}
                )
                fig_mood.update_traces(marker=dict(color='#4A90E2'))
                fig_mood.update_layout(
                    xaxis_title="Mood Rating (1-10)",
                    yaxis_title="Count",
                    showlegend=False,
                    bargap=0.1,
                    xaxis=dict(range=[0.5, 10.5])
                )
                st.plotly_chart(fig_mood, use_container_width=True)
            else:
                st.warning("No valid mood ratings found. Check that mood values are saved correctly.")

        # Recent entries preview
        st.subheader("📝 Recent Entries")
        for i, entry in enumerate(entries[:5]):
            with st.expander(f"Entry {i+1} from {entry['timestamp'][:10]} - {entry.get('sentiment_label', 'No sentiment')}"):
                col1, col2 = st.columns([3, 1])
                with col1:
                    content = entry['content']
                    preview = content[:200] + "..." if len(content) > 200 else content
                    st.write(preview)
                    if entry.get('themes'):
                        try:
                            themes = json.loads(entry['themes']) if isinstance(entry['themes'], str) else entry['themes']
                            if isinstance(themes, list) and themes:
                                st.write(f"**Themes:** {', '.join(themes)}")
                        except:
                            st.write(f"**Themes:** {entry['themes']}")
                with col2:
                    if entry.get('sentiment_score') is not None:
                        st.metric("Sentiment Score", f"{entry['sentiment_score']:.2f}")
                    if entry.get('sentiment_label'):
                        st.metric("Sentiment", entry['sentiment_label'])
                    if entry.get('mood_rating'):
                        st.metric("Mood", f"{entry['mood_rating']}/10")
                    if entry.get('word_count'):
                        st.metric("Words", entry['word_count'])

elif page == "💡 Insights":
    st.markdown('<h1 class="main-header">💡 AI Insights</h1>', unsafe_allow_html=True)
    
    entries = st.session_state.db_manager.read_entries(limit=30)
    
    if len(entries) < 3:
        st.info("Write a few more entries to unlock personalized insights! 🌱")
    else:
        weekly_insight = st.session_state.insight_generator.generate_summary(entries[-7:], period='weekly')
        st.markdown(f'<div class="insight-card"><h3>This Week\'s Reflection</h3><p>{weekly_insight}</p></div>', unsafe_allow_html=True)
        
        patterns = st.session_state.trend_analyzer.detect_patterns(entries, time_range='weekly')
        st.subheader("🔍 Discovered Patterns")
        for pattern in patterns:
            st.markdown(f"• {pattern}")
        
        if st.button("💾 Save This Week's Insights"):
            st.session_state.db_manager.create_insight(
                insight_type="weekly",
                content=weekly_insight,
                data_range=f"Last 7 days"
            )
            st.success("Insights saved!")

elif page == "⚙️ Settings":
    st.markdown('<h1 class="main-header">⚙️ Settings</h1>', unsafe_allow_html=True)
    
    st.subheader("🔒 Privacy & Security")
    st.info("🔐 All your data is stored locally on your device. Nothing is sent to external servers.")
    
    st.subheader("📊 Data Management")
    entries = st.session_state.db_manager.read_entries()
    st.metric("Total Entries", len(entries))
    
    if st.button("📤 Export All Entries"):
        if entries:
            df = pd.DataFrame(entries)
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"journal_entries_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
    
    # Debug section
    with st.expander("🛠️ Debug & Troubleshooting"):
        st.subheader("Database Debug")

        if st.button("Show Last 3 Entries"):
            debug_entries = st.session_state.db_manager.debug_entries()
            st.json(debug_entries[:3])

        if st.button("Check Mood & Sentiment Types"):
            st.write("### Data Type Check (Last 5 Entries)")
            for entry in entries[-5:]:
                st.write({
                    "ID": entry["id"],
                    "Timestamp": entry["timestamp"],
                    "Mood Rating": f"{entry.get('mood_rating')} (type: {type(entry.get('mood_rating'))})",
                    "Sentiment": entry.get("sentiment_score"),
                    "Themes": entry.get("themes")
                })

    st.subheader("🎯 Preferences")
    st.info("Customization options coming soon!")

# Footer
st.markdown("---")
st.markdown("*Built with ❤️ for mindful reflection and personal growth*")