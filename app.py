import html
import os
import pickle
import pandas as pd
import requests
import streamlit as st

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

TMDB_READ_TOKEN = os.getenv("TMDB_READ_TOKEN")
PLACEHOLDER_POSTER = "https://via.placeholder.com/500x750?text=No+Poster"


@st.cache_data(show_spinner=False)
def fetch_poster(movie_id: int) -> str:
    if not TMDB_READ_TOKEN:
        return PLACEHOLDER_POSTER

    url = f"https://api.themoviedb.org/3/movie/{int(movie_id)}"
    headers = {
        "Authorization": f"Bearer {TMDB_READ_TOKEN}",
        "accept": "application/json",
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            params={"language": "en-US"},
            timeout=10,
        )
        response.raise_for_status()
        poster_path = response.json().get("poster_path")
        if poster_path:
            return f"https://image.tmdb.org/t/p/w500{poster_path}"
    except requests.RequestException:
        pass

    return PLACEHOLDER_POSTER


def recommend(movie: str):
    movie_index = movies[movies["title"] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = sorted(
        list(enumerate(distances)), reverse=True, key=lambda x: x[1]
    )[1:6]

    recommended_movies = []
    recommended_movies_posters = []
    for i in movies_list:
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movies.append(movies.iloc[i[0]].title)
        recommended_movies_posters.append(fetch_poster(movie_id))

    return recommended_movies, recommended_movies_posters


with open("movies_dict.pkl", "rb") as f:
    movies = pd.DataFrame(pickle.load(f))

with open("similarity.pkl", "rb") as f:
    similarity = pickle.load(f)

st.title("Movie Recommender System")

selected_movie_name = st.selectbox(
    "Select a movie",
    movies["title"].values,
)

if st.button("Recommend"):
    names, posters = recommend(selected_movie_name)

    st.markdown(
        """
        <style>
        .movie-title {
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            font-weight: 600;
            margin-bottom: 0.45rem;
        }
        div[data-testid="stImage"] img {
            width: 100%;
            aspect-ratio: 2 / 3;
            object-fit: cover;
            border-radius: 6px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    cols = st.columns(5)
    for col, name, poster in zip(cols, names, posters):
        safe_name = html.escape(str(name))
        with col:
            st.markdown(
                f'<div class="movie-title" title="{safe_name}">{safe_name}</div>',
                unsafe_allow_html=True,
            )
            st.image(poster, use_container_width=True)
