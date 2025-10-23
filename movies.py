import streamlit as st
import pickle
import requests
from datetime import datetime
import random
import pandas as pd
from collections import Counter

# Page configuration
st.set_page_config(
    page_title="CineMatch Pro - AI Movie Recommender",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for stunning UI
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');
    
    * {
        font-family: 'Poppins', sans-serif;
    }
    
    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
        background-attachment: fixed;
    }
    
    h1 {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        font-size: 4rem;
        font-weight: 800;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        margin-bottom: 0;
        animation: glow 2s ease-in-out infinite alternate;
    }
    
    @keyframes glow {
        from { filter: drop-shadow(0 0 5px #667eea); }
        to { filter: drop-shadow(0 0 20px #764ba2); }
    }
    
    .subtitle {
        text-align: center;
        color: #b8b8d1;
        font-size: 1.3rem;
        margin-bottom: 2rem;
        font-weight: 300;
    }
    
    .movie-card {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
        border-radius: 20px;
        padding: 0;
        margin: 10px 0;
        backdrop-filter: blur(10px);
        border: 2px solid rgba(102, 126, 234, 0.3);
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        overflow: hidden;
        position: relative;
    }
    
    .movie-card:hover {
        transform: translateY(-10px) scale(1.02);
        box-shadow: 0 20px 40px rgba(102, 126, 234, 0.4);
        border-color: rgba(102, 126, 234, 0.8);
    }
    
    .movie-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
        transition: 0.5s;
    }
    
    .movie-card:hover::before {
        left: 100%;
    }
    
    .stat-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 25px;
        border-radius: 15px;
        text-align: center;
        color: white;
        margin: 10px 0;
        box-shadow: 0 8px 32px rgba(102, 126, 234, 0.3);
        transition: transform 0.3s ease;
    }
    
    .stat-card:hover {
        transform: translateY(-5px);
    }
    
    .stat-number {
        font-size: 2.5rem;
        font-weight: 700;
        margin: 10px 0;
    }
    
    .stat-label {
        font-size: 1rem;
        opacity: 0.9;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 15px 40px;
        font-size: 1.2rem;
        font-weight: 600;
        border-radius: 50px;
        width: 100%;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .stButton > button:hover {
        transform: scale(1.05);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.6);
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    }
    
    .movie-title {
        color: #ffffff;
        font-weight: 600;
        font-size: 1.1rem;
        margin: 15px 10px 5px 10px;
        text-align: center;
        min-height: 50px;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    
    .rating {
        color: #ffd700;
        font-size: 1.2rem;
        text-align: center;
        margin: 8px 0;
        font-weight: 600;
    }
    
    .genre-tag {
        display: inline-block;
        background: rgba(102, 126, 234, 0.3);
        color: #b8b8d1;
        padding: 5px 12px;
        border-radius: 20px;
        margin: 3px;
        font-size: 0.8rem;
        border: 1px solid rgba(102, 126, 234, 0.5);
    }
    
    .trending-badge {
        position: absolute;
        top: 10px;
        right: 10px;
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%);
        color: white;
        padding: 5px 15px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        box-shadow: 0 4px 10px rgba(255, 107, 107, 0.4);
    }
    
    .similarity-bar {
        background: rgba(102, 126, 234, 0.2);
        border-radius: 10px;
        height: 8px;
        margin: 10px 0;
        overflow: hidden;
    }
    
    .similarity-fill {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        height: 100%;
        border-radius: 10px;
        transition: width 1s ease;
    }
    
    .section-header {
        color: #667eea;
        font-size: 2rem;
        font-weight: 700;
        margin: 30px 0 20px 0;
        text-align: center;
        text-transform: uppercase;
        letter-spacing: 2px;
    }
    
    .filter-container {
        background: rgba(102, 126, 234, 0.1);
        padding: 25px;
        border-radius: 20px;
        border: 2px solid rgba(102, 126, 234, 0.3);
        margin: 20px 0;
        backdrop-filter: blur(10px);
    }
    
    .info-box {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.2) 0%, rgba(118, 75, 162, 0.2) 100%);
        border-left: 4px solid #667eea;
        padding: 15px 20px;
        border-radius: 10px;
        margin: 15px 0;
        color: #b8b8d1;
    }
    
    .poster-container {
        position: relative;
        overflow: hidden;
        border-radius: 15px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.5);
        transition: transform 0.3s ease;
    }
    
    .poster-container:hover {
        transform: scale(1.05);
    }
    
    .poster-overlay {
        position: absolute;
        bottom: 0;
        left: 0;
        right: 0;
        background: linear-gradient(to top, rgba(0,0,0,0.9) 0%, transparent 100%);
        padding: 20px 10px 10px 10px;
        opacity: 0;
        transition: opacity 0.3s ease;
    }
    
    .poster-container:hover .poster-overlay {
        opacity: 1;
    }
    
    .chart-container {
        background: rgba(102, 126, 234, 0.1);
        padding: 20px;
        border-radius: 15px;
        margin: 20px 0;
        border: 1px solid rgba(102, 126, 234, 0.3);
    }
    
    div[data-testid="stMetricValue"] {
        font-size: 2rem;
        color: #667eea;
    }
    
    .stSelectbox > div > div {
        background-color: rgba(102, 126, 234, 0.2);
        border-radius: 15px;
        border: 2px solid rgba(102, 126, 234, 0.4);
        color: white;
    }
    
    .stTextInput > div > div {
        background-color: rgba(102, 126, 234, 0.2);
        border-radius: 15px;
        border: 2px solid rgba(102, 126, 234, 0.4);
        color: white;
    }
    
    .stSlider > div > div {
        background-color: rgba(102, 126, 234, 0.3);
    }
    
    .success-message {
        background: linear-gradient(135deg, #00b894 0%, #00cec9 100%);
        padding: 15px;
        border-radius: 10px;
        color: white;
        text-align: center;
        font-weight: 600;
        margin: 20px 0;
        box-shadow: 0 4px 15px rgba(0, 184, 148, 0.3);
    }
    
    .watchlist-badge {
        background: linear-gradient(135deg, #6c5ce7 0%, #a29bfe 100%);
        color: white;
        padding: 8px 16px;
        border-radius: 25px;
        font-size: 0.9rem;
        font-weight: 600;
        display: inline-block;
        margin: 5px;
        box-shadow: 0 4px 10px rgba(108, 92, 231, 0.3);
    }
</style>
""", unsafe_allow_html=True)

# API Key
API_KEY = "c7ec19ffdd3279641fb606d19ceb9bb1"

# Initialize session state
if 'watchlist' not in st.session_state:
    st.session_state.watchlist = []
if 'view_history' not in st.session_state:
    st.session_state.view_history = []
if 'favorite_genres' not in st.session_state:
    st.session_state.favorite_genres = Counter()

# Fetch movie details with enhanced data
@st.cache_data
def fetch_movie_details(movie_id):
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}&language=en-US&append_to_response=credits,videos"
        data = requests.get(url, timeout=5).json()
        
        poster_path = data.get('poster_path')
        poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}" if poster_path else None
        backdrop_path = data.get('backdrop_path')
        backdrop_url = f"https://image.tmdb.org/t/p/original{backdrop_path}" if backdrop_path else None
        
        # Get director
        director = "Unknown"
        if 'credits' in data and 'crew' in data['credits']:
            directors = [crew['name'] for crew in data['credits']['crew'] if crew['job'] == 'Director']
            director = directors[0] if directors else "Unknown"
        
        # Get cast
        cast = []
        if 'credits' in data and 'cast' in data['credits']:
            cast = [actor['name'] for actor in data['credits']['cast'][:5]]
        
        return {
            'poster': poster_url,
            'backdrop': backdrop_url,
            'rating': data.get('vote_average', 0),
            'vote_count': data.get('vote_count', 0),
            'release_date': data.get('release_date', 'N/A'),
            'overview': data.get('overview', 'No overview available'),
            'genres': [g['name'] for g in data.get('genres', [])],
            'runtime': data.get('runtime', 0),
            'director': director,
            'cast': cast,
            'popularity': data.get('popularity', 0),
            'budget': data.get('budget', 0),
            'revenue': data.get('revenue', 0)
        }
    except:
        return None

# Load data
@st.cache_data
def load_data():
    movies = pickle.load(open("movies_list.pkl", 'rb'))
    similarity = pickle.load(open("similarity.pkl", 'rb'))
    return movies, similarity

movies, similarity = load_data()
movies_list = movies['title'].values

# Sidebar with enhanced features
with st.sidebar:
    st.markdown("<div style='text-align: center;'>", unsafe_allow_html=True)
    st.image("https://img.icons8.com/fluency/96/000000/movie-projector.png", width=100)
    st.markdown("# 🎬 CineMatch Pro")
    st.markdown("*Your AI Movie Companion*")
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("---")
    
    # Advanced Search - at top
    st.subheader("🔍 Advanced Search")
    search_term_top = st.text_input("Search movies", "", placeholder="Type movie name...", key="search_top")
    
    if search_term_top:
        filtered_movies = [m for m in movies_list if search_term_top.lower() in m.lower()]
        if filtered_movies:
            st.success(f"✓ Found {len(filtered_movies)} movies")
            for movie in filtered_movies[:8]:
                if st.button(f"🎬 {movie}", key=f"search_top_{movie}", use_container_width=True):
                    st.session_state.selected_movie = movie
                    st.rerun()
        else:
            st.warning("No movies found")
    
    st.markdown("---")
    
    # View Mode Selection
    st.subheader("📺 View Mode")
    view_mode = st.radio("", ["🎯 Recommendations", "📋 My Watchlist", "📊 Analytics"], label_visibility="collapsed")
    
    st.markdown("---")
    
    # Filter options
    st.subheader("⚙️ Filters & Settings")
    num_recommendations = st.slider("Number of recommendations", 3, 15, 6)
    
    min_rating = st.slider("Minimum Rating", 0.0, 10.0, 5.0, 0.5)
    
    sort_by = st.selectbox("Sort by", ["Similarity", "Rating", "Popularity", "Release Date"])
    
    st.markdown("---")
    
    # Statistics
    st.subheader("📊 Your Stats")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
        <div class='stat-card'>
            <div class='stat-number'>{len(st.session_state.watchlist)}</div>
            <div class='stat-label'>Watchlist</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class='stat-card'>
            <div class='stat-number'>{len(st.session_state.view_history)}</div>
            <div class='stat-label'>Viewed</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.metric("Total Movies", f"{len(movies_list):,}")
    
    if st.session_state.favorite_genres:
        top_genre = st.session_state.favorite_genres.most_common(1)[0][0]
        st.metric("Favorite Genre", top_genre)
    
    st.markdown("---")
    
    # Tips
    st.markdown("""
    <div class='info-box'>
    <strong>💡 Pro Tips:</strong><br>
    • Add movies to watchlist<br>
    • Track your viewing history<br>
    • Explore genre analytics<br>
    • Sort by your preference
    </div>
    """, unsafe_allow_html=True)

# Main content
st.markdown("<h1>🎬 CineMatch Pro</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>Advanced AI-Powered Movie Recommendation System</p>", unsafe_allow_html=True)

# Tab selection based on sidebar
if view_mode == "🎯 Recommendations":
    
    # Trending movies carousel
    st.markdown("<div class='section-header'>🌟 Trending Now</div>", unsafe_allow_html=True)
    carousel_cols = st.columns(6)
    featured_ids = [1632, 299536, 17455, 2830, 429422, 9722]
    
    for idx, col in enumerate(carousel_cols):
        if idx < len(featured_ids):
            details = fetch_movie_details(featured_ids[idx])
            if details:
                with col:
                    st.markdown("<div class='poster-container'>", unsafe_allow_html=True)
                    if details['poster']:
                        st.image(details['poster'], use_container_width=True)
                    else:
                        st.image("https://via.placeholder.com/500x750/667eea/ffffff?text=No+Poster", use_container_width=True)
                    st.markdown(f"""
                    <div class='poster-overlay'>
                        <div style='color: white; font-weight: 600; font-size: 0.9rem;'>⭐ {details['rating']:.1f}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Movie selection with enhanced UI
    st.markdown("<div class='section-header'>🎯 Find Your Next Movie</div>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([3, 1, 1])
    
    with col1:
        if 'selected_movie' in st.session_state:
            default_index = list(movies_list).index(st.session_state.selected_movie)
        else:
            default_index = 0
        selectvalue = st.selectbox(
            "Choose a movie you like",
            movies_list,
            index=default_index,
            label_visibility="collapsed"
        )
    
    with col2:
        show_button = st.button("🔮 Recommend", use_container_width=True)
    
    with col3:
        random_button = st.button("🎲 Surprise Me", use_container_width=True)
    
    # Random movie feature
    if random_button:
        selectvalue = random.choice(movies_list)
        st.session_state.selected_movie = selectvalue
        st.rerun()
    
    # Enhanced recommendation function
    def recommend(movie, n=5, min_rating=0, sort_by="Similarity"):
        try:
            index = movies[movies['title'] == movie].index[0]
            distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
            
            recommendations = []
            for i in distances[1:n*3]:  # Get more than needed to filter
                movie_id = movies.iloc[i[0]].id
                movie_title = movies.iloc[i[0]].title
                similarity_score = i[1]
                
                details = fetch_movie_details(movie_id)
                if details and details['rating'] >= min_rating:
                    recommendations.append({
                        'id': movie_id,
                        'title': movie_title,
                        'poster': details['poster'],
                        'backdrop': details['backdrop'],
                        'rating': details['rating'],
                        'vote_count': details['vote_count'],
                        'release_date': details['release_date'],
                        'overview': details['overview'],
                        'genres': details['genres'],
                        'similarity': similarity_score,
                        'runtime': details['runtime'],
                        'director': details['director'],
                        'cast': details['cast'],
                        'popularity': details['popularity']
                    })
                    
                    if len(recommendations) >= n:
                        break
            
            # Sort recommendations
            if sort_by == "Rating":
                recommendations.sort(key=lambda x: x['rating'], reverse=True)
            elif sort_by == "Popularity":
                recommendations.sort(key=lambda x: x['popularity'], reverse=True)
            elif sort_by == "Release Date":
                recommendations.sort(key=lambda x: x['release_date'], reverse=True)
            
            return recommendations
        except Exception as e:
            st.error(f"Error getting recommendations: {str(e)}")
            return []
    
    # Show recommendations
    if show_button:
        # Add to view history
        if selectvalue not in st.session_state.view_history:
            st.session_state.view_history.append(selectvalue)
        
        with st.spinner("🎬 AI is analyzing millions of movies for you..."):
            recommendations = recommend(selectvalue, num_recommendations, min_rating, sort_by)
            
            if recommendations:
                # Update favorite genres
                for rec in recommendations:
                    for genre in rec['genres']:
                        st.session_state.favorite_genres[genre] += 1
                
                st.markdown("---")
                st.markdown(f"<div class='section-header'>🎯 Perfect Matches for '{selectvalue}'</div>", unsafe_allow_html=True)
                st.markdown(f"<p style='color: #b8b8d1; text-align: center; font-size: 1.1rem;'>We found {len(recommendations)} amazing movies tailored just for you!</p>", unsafe_allow_html=True)
                
                # Display recommendations in grid
                for i in range(0, len(recommendations), 3):
                    cols = st.columns(3)
                    for idx, col in enumerate(cols):
                        if i + idx < len(recommendations):
                            rec = recommendations[i + idx]
                            with col:
                                st.markdown("<div class='movie-card'>", unsafe_allow_html=True)
                                
                                # Poster
                                if rec['poster']:
                                    st.image(rec['poster'], use_container_width=True)
                                else:
                                    st.image("https://via.placeholder.com/500x750?text=No+Poster", use_container_width=True)
                                
                                # Title
                                st.markdown(f"<div class='movie-title'>{rec['title']}</div>", unsafe_allow_html=True)
                                
                                # Rating and similarity
                                col_a, col_b = st.columns(2)
                                with col_a:
                                    st.markdown(f"<p class='rating'>⭐ {rec['rating']:.1f}</p>", unsafe_allow_html=True)
                                with col_b:
                                    st.markdown(f"<p class='rating'>💯 {rec['similarity']*100:.0f}%</p>", unsafe_allow_html=True)
                                
                                # Similarity bar
                                st.markdown(f"""
                                <div class='similarity-bar'>
                                    <div class='similarity-fill' style='width: {rec['similarity']*100}%'></div>
                                </div>
                                """, unsafe_allow_html=True)
                                
                                # Genres
                                genres_html = " ".join([f"<span class='genre-tag'>{g}</span>" for g in rec['genres'][:3]])
                                st.markdown(f"<div style='text-align: center; margin: 10px 0;'>{genres_html}</div>", unsafe_allow_html=True)
                                
                                # Details expander
                                with st.expander("📋 Full Details"):
                                    st.markdown(f"**🎬 Director:** {rec['director']}")
                                    st.markdown(f"**⏱️ Runtime:** {rec['runtime']} min")
                                    st.markdown(f"**📅 Release:** {rec['release_date'][:4] if rec['release_date'] != 'N/A' else 'N/A'}")
                                    st.markdown(f"**👥 Cast:** {', '.join(rec['cast'][:3])}")
                                    st.markdown(f"**📊 Votes:** {rec['vote_count']:,}")
                                    st.markdown(f"**🎯 Match Score:** {rec['similarity']*100:.1f}%")
                                    st.markdown(f"**📝 Overview:** {rec['overview']}")
                                
                                # Action buttons
                                btn_col1, btn_col2 = st.columns(2)
                                with btn_col1:
                                    if st.button("➕ Watchlist", key=f"add_{rec['id']}", use_container_width=True):
                                        if rec['title'] not in st.session_state.watchlist:
                                            st.session_state.watchlist.append(rec['title'])
                                            st.success("Added!")
                                with btn_col2:
                                    if st.button("🔍 Similar", key=f"similar_{rec['id']}", use_container_width=True):
                                        st.session_state.selected_movie = rec['title']
                                        st.rerun()
                                
                                st.markdown("</div>", unsafe_allow_html=True)
                
                # Genre distribution
                st.markdown("---")
                st.markdown("<div class='section-header'>🎭 Genre Distribution</div>", unsafe_allow_html=True)
                genre_counter = Counter()
                for rec in recommendations:
                    for genre in rec['genres']:
                        genre_counter[genre] += 1
                
                if genre_counter:
                    genre_cols = st.columns(len(genre_counter))
                    for idx, (genre, count) in enumerate(genre_counter.most_common()):
                        with genre_cols[idx]:
                            st.markdown(f"""
                            <div class='stat-card'>
                                <div class='stat-label'>{genre}</div>
                                <div class='stat-number'>{count}</div>
                            </div>
                            """, unsafe_allow_html=True)
            else:
                st.error("❌ Sorry, couldn't find recommendations. Please try another movie or adjust filters.")

elif view_mode == "📋 My Watchlist":
    st.markdown("<div class='section-header'>📋 My Watchlist</div>", unsafe_allow_html=True)
    
    if st.session_state.watchlist:
        st.markdown(f"<p style='color: #b8b8d1; text-align: center;'>You have {len(st.session_state.watchlist)} movies in your watchlist</p>", unsafe_allow_html=True)
        
        for movie_title in st.session_state.watchlist:
            col1, col2 = st.columns([4, 1])
            with col1:
                st.markdown(f"<div class='watchlist-badge'>🎬 {movie_title}</div>", unsafe_allow_html=True)
            with col2:
                if st.button("❌", key=f"remove_{movie_title}"):
                    st.session_state.watchlist.remove(movie_title)
                    st.rerun()
        
        if st.button("🗑️ Clear Watchlist", use_container_width=True):
            st.session_state.watchlist = []
            st.rerun()
    else:
        st.info("Your watchlist is empty. Start adding movies from recommendations!")

elif view_mode == "📊 Analytics":
    st.markdown("<div class='section-header'>📊 Your Movie Analytics</div>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class='stat-card'>
            <div class='stat-label'>Movies Viewed</div>
            <div class='stat-number'>{len(st.session_state.view_history)}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class='stat-card'>
            <div class='stat-label'>Watchlist Size</div>
            <div class='stat-number'>{len(st.session_state.watchlist)}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class='stat-card'>
            <div class='stat-label'>Genres Explored</div>
            <div class='stat-number'>{len(st.session_state.favorite_genres)}</div>
        </div>
        """, unsafe_allow_html=True)
    
    if st.session_state.view_history:
        st.markdown("### 📜 Recently Viewed")
        for movie in st.session_state.view_history[-10:][::-1]:
            st.markdown(f"<div class='watchlist-badge'>🎬 {movie}</div>", unsafe_allow_html=True)
    
    if st.session_state.favorite_genres:
        st.markdown("### 🎭 Top Genres")
        for genre, count in st.session_state.favorite_genres.most_common(10):
            st.markdown(f"""
            <div style='margin: 10px 0;'>
                <div style='color: #b8b8d1; margin-bottom: 5px;'>{genre}</div>
                <div class='similarity-bar'>
                    <div class='similarity-fill' style='width: {min(count*10, 100)}%'></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #b8b8d1; padding: 30px;'>
    <div style='font-size: 2rem; margin-bottom: 20px;'>🎬</div>
    <p style='font-size: 1.2rem; font-weight: 600; margin-bottom: 10px;'>CineMatch Pro - Powered by Advanced AI</p>
    <p style='font-size: 0.9rem; opacity: 0.8;'>Discover • Explore • Watch • Enjoy</p>
    <p style='font-size: 0.8rem; margin-top: 20px;'>Data provided by TMDB API | Built with ❤️ using Streamlit</p>
    <div style='margin-top: 20px;'>
        <span style='margin: 0 10px; opacity: 0.6;'>🎯 Smart Recommendations</span>
        <span style='margin: 0 10px; opacity: 0.6;'>📊 Analytics Dashboard</span>
        <span style='margin: 0 10px; opacity: 0.6;'>📋 Personal Watchlist</span>
    </div>
</div>
""", unsafe_allow_html=True)