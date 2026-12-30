# Movie Recommender System

A content-based movie recommender web application built with **Python**, **Streamlit**, and the **TMDB API**, deployed on **Streamlit Community Cloud**. Select any movie from the catalogue to get the top 5 most similar films along with live posters fetched via TMDB.

**Live Demo:** https://movie-recommender-system-hw22t.streamlit.app/

---

## Features

- **Content-Based Recommendations:** Recommends the top 5 similar movies using precomputed similarity scores across 4,806 titles.
- **Live Movie Posters:** Fetches high-resolution posters dynamically using the TMDB v3 API (`TMDB_READ_TOKEN`).
- **Low-Memory Cloud Deployment:** Replaces the full 176 MB dense similarity matrix (`similarity.pkl`) with a compact top-K neighbors map (`similarity_top.pkl`, ~1010 KB) to avoid memory spikes on free cloud hosting.
- **Caching & Secrets Fallback:** Uses `@st.cache_resource` for artifact loading, `@st.cache_data` for poster lookups, and reads `TMDB_READ_TOKEN` from environment variables with an `st.secrets` fallback.
- **Clean Responsive UI:** Uniform 2:3 poster cards with single-line truncated titles to handle long movie names neatly.

---

## Tech Stack

- **Frontend / Web App:** Streamlit
- **Data Processing & ML:** Python, NumPy, Pandas, Scikit-Learn, Jupyter Notebook
- **API Integration:** TMDB API (Bearer Token authentication)
- **Artifact Hosting:** GitHub Releases (`v1.0`)
- **Deployment:** Streamlit Community Cloud
- **License:** Apache License 2.0

---

## Architecture & Optimization

1. **Preprocessing (`movie-recommender-system.ipynb`):** Cleans movie metadata, extracts genres/keywords/cast/crew tags, vectorizes text features, and computes cosine similarity.
2. **Artifact Compression:** Instead of shipping or loading the full `176 MB` similarity matrix at runtime, only the top-K nearest neighbors per movie are serialized into `similarity_top.pkl` (`~1010 KB`).
3. **Runtime Artifact Fetching:** Large `.pkl` files are excluded from Git via `.gitignore` and hosted under **GitHub Releases (`v1.0`)**. On startup, `app.py` downloads `movies_dict.pkl` (`2.11 MB`) and `similarity_top.pkl` (`~1010 KB`) if they are not already present locally.

---

## Configuration (Streamlit Community Cloud)

1. Attach `movies_dict.pkl` and `similarity_top.pkl` to the `v1.0` GitHub Release.
2. In **Manage app -> Settings -> Secrets**, add:
   ```toml
   TMDB_READ_TOKEN = "your_tmdb_read_access_token"
