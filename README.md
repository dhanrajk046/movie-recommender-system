# Movie Recommender System

A content-based movie recommender web application built with **Python**, **Streamlit**, and the **TMDB API**, deployed on **Render**. Select any movie from the catalogue to get the top 5 most similar films along with live posters fetched via TMDB.

**Live Demo:** https://movie-recommender-system-2op9.onrender.com/

---

## Features

- **Content-Based Recommendations:** Recommends the top 5 similar movies using precomputed similarity scores across 4,806 titles.
- **Live Movie Posters:** Fetches high-resolution posters dynamically using the TMDB v3 API (`TMDB_READ_TOKEN`).
- **Low-Memory Cloud Deployment:** Replaces the full 176 MB dense similarity matrix (`similarity.pkl`) with a compact top-K neighbors map (`similarity_top.pkl`, ~1 MB) to stay comfortably within Render's 512 MB free-tier RAM limit.
- **Resource Caching:** Uses `@st.cache_resource` in Streamlit to load artifacts once per instance and keep subsequent recommendations fast.
- **Clean Responsive UI:** Uniform 2:3 poster cards with single-line truncated titles to handle long movie names neatly.

---

## Tech Stack

- **Frontend / Web App:** Streamlit
- **Data Processing & ML:** Python, NumPy, Pandas, Scikit-Learn, Jupyter Notebook
- **API Integration:** TMDB API (Bearer Token authentication)
- **Artifact Hosting:** GitHub Releases (`v1.0`)
- **Deployment:** Render (Python Web Service)
- **License:** Apache License 2.0

---

## Architecture & Optimization

1. **Preprocessing (`movie-recommender-system.ipynb`):** Cleans movie metadata, extracts genres/keywords/cast/crew tags, vectorizes text features, and computes cosine similarity.
2. **Artifact Compression:** Instead of shipping or loading the full `176 MB` similarity matrix at runtime, only the top-K nearest neighbors per movie are serialized into `similarity_top.pkl` (`~1010 KB`).
3. **Build-Time Artifact Fetching:** Large `.pkl` files are excluded from Git via `.gitignore` and hosted under **GitHub Releases (`v1.0`)**. Render downloads and validates them during the build step.

---

## Project Structure

```text
movie-recommender-system/
├── app.py                        # Streamlit web application
├── main.py                       # Entry/utility script
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variable template
├── .gitignore                    # Excludes .env, .venv/, and *.pkl artifacts
├── LICENSE                       # Apache-2.0 License
└── movie-recommender-system/     # Preprocessing notebook and ML assets
