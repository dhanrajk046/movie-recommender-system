import html
import os
import pickle
import urllib.request
import pandas as pd
import requests
import streamlit as st

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

RELEASE_BASE_URL = (
    "https://github.com/dhanrajk046/movie-recommender-system/releases/download/v1.0"
)
PLACEHOLDER_POSTER = "https://via.placeholder.com/500x750?text=No+Poster"


def get_tmdb_token() -> str | None:
    token = os.getenv("TMDB_READ_TOKEN")
    if token:
        return token
    try:
        return st.secrets.get("TMDB_READ_TOKEN")
    except Exception:
        return None


TMDB_READ_TOKEN = get_tmdb_token()


def _download_artifact(filename: str) -> str:
    if os.path.exists(filename):
        return filename

    url = f"{RELEASE_BASE_URL}/{filename}"
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(request, timeout=60) as response, open(
        filename, "wb"
    ) as out_file:
        out_file.write(response.read())
    return filename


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


@st.cache_resource(show_spinner="Loading movie artifacts...")
def load_artifacts():
    movies_path = _download_artifact("movies_dict.pkl")
    with open(movies_path, "rb") as f:
        movies_df = pd.DataFrame(pickle.load(f))

    if os.path.exists("similarity.pkl") and not os.path.exists("similarity_top.pkl"):
        with open("similarity.pkl", "rb") as f:
            similarity_matrix = pickle.load(f)
        return movies_df, similarity_matrix, "matrix"

    sim_path = _download_artifact("similarity_top.pkl")
    with open(sim_path, "rb") as f:
        similarity_data = pickle.load(f)
    return movies_df, similarity_data, "top_k"


movies, similarity_data, similarity_mode = load_artifacts()


def recommend(movie: str):
    matched = movies[movies["title"] == movie]
    if matched.empty:
        return [], []

    movie_pos = int(matched.index[0])

    if similarity_mode == "top_k":
        neighbors = similarity_data.get(movie_pos, [])[:5]
        recommended_movies = []
        recommended_movies_posters = []
        for idx, _score in neighbors:
            row = movies.iloc[int(idx)]
            recommended_movies.append(row.title)
            recommended_movies_posters.append(fetch_poster(row.movie_id))
        return recommended_movies, recommended_movies_posters

    distances = similarity_data[movie_pos]
    movies_list = sorted(
        list(enumerate(distances)), reverse=True, key=lambda x: x[1]
    )[1:6]

    recommended_movies = []
    recommended_movies_posters = []
    for idx, _score in movies_list:
        row = movies.iloc[idx]
        recommended_movies.append(row.title)
        recommended_movies_posters.append(fetch_poster(row.movie_id))

    return recommended_movies, recommended_movies_posters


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
            st.image(poster, width="stretch")