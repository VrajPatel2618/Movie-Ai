import os
import streamlit as st
from dotenv import load_dotenv
from tmdbv3api import TMDb, Movie, Genre, Discover

load_dotenv()

# ==========================================
# 1. SETUP
# ==========================================
tmdb = TMDb()
tmdb.api_key = os.getenv("TMDB_API_KEY")
tmdb.language = "en"

movie_tool = Movie()
genre_tool = Genre()
discover_tool = Discover()

# Image Base URL
IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"

# ==========================================
# 2. APP LAYOUT
# ==========================================
st.title("🎬 Movie Recommender")
st.write("Select a category to see the top 20 movies with posters!")

# Get Genres for the Dropdown
try:
    genres_list = genre_tool.movie_list()
    # Create a dictionary to map "Action" -> 28
    genre_map = {g['name']: g['id'] for g in genres_list}
    
    # Create the dropdown box
    selected_genre_name = st.selectbox("Choose a Genre:", list(genre_map.keys()))
    
    # Get the ID from the name
    selected_genre_id = genre_map[selected_genre_name]

except Exception as e:
    st.error(f"Error connecting to TMDB: {e}")
    st.stop()

# ==========================================
# 3. FETCH AND DISPLAY
# ==========================================
if st.button("Get Recommendations"):
    with st.spinner(f"Finding top {selected_genre_name} movies..."):
        
        # Fetch movies by genre
        movies = discover_tool.discover_movies({
            'with_genres': selected_genre_id,
            'sort_by': 'popularity.desc',
            'vote_count.gte': 100
        })

        # Create a grid layout for images
        # We will display movies in rows of 4
        cols = st.columns(4)
        
        for index, m in enumerate(movies):
            # Pick which column to place this movie in
            col = cols[index % 4]
            
            with col:
                # Get Image URL
                if hasattr(m, 'poster_path') and m.poster_path:
                    image_url = f"{IMAGE_BASE_URL}{m.poster_path}"
                else:
                    image_url = "https://via.placeholder.com/500x750?text=No+Image"
                
                # Display the Image and Title
                st.image(image_url, use_container_width=True)
                st.caption(m.title)

#code to run this code streamlit run system.py