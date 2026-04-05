# Movie Recommender System

## Overview
This project is a **Movie Recommender Web Application** built using [Streamlit](https://streamlit.io/) and the [TMDb API](https://www.themoviedb.org/documentation/api). It allows users to select a movie genre and view the top 20 most popular movies in that genre, complete with posters and titles.

---

## Features
- **Genre Selection:** Users can choose from a list of movie genres (e.g., Action, Comedy, Drama).
- **Top Movie Recommendations:** For the selected genre, the app fetches and displays the top 20 movies sorted by popularity.
- **Movie Posters:** Each recommended movie is shown with its poster image and title in a visually appealing grid layout.
- **Error Handling:** The app gracefully handles API connection issues and displays user-friendly error messages.

---

## How It Works

### 1. **Setup and Initialization**
- The app uses the `tmdbv3api` Python package to interact with the TMDb API.
- The API key is set at the start of the script, and the language is set to English.
- Three main TMDb API tools are initialized:
  - `Movie()` for movie data
  - `Genre()` for genre data
  - `Discover()` for advanced movie discovery

### 2. **User Interface (UI) with Streamlit**
- The app uses Streamlit to create a web-based UI.
- The title and description are displayed at the top.
- A dropdown (`st.selectbox`) is populated with available genres fetched from TMDb.
- A button (`st.button`) triggers the recommendation process.

### 3. **Fetching Data from TMDb**
- When the user clicks the button, the app:
  - Uses the selected genre's ID to query TMDb for movies in that genre.
  - Sorts results by popularity and filters for movies with at least 100 votes.
  - Retrieves up to 20 movies.

### 4. **Displaying Results**
- Results are displayed in a 4-column grid using `st.columns(4)`.
- For each movie:
  - The poster image is shown (or a placeholder if unavailable).
  - The movie title is displayed below the poster.

### 5. **Error Handling**
- If there is an issue connecting to TMDb (e.g., invalid API key, network error), an error message is shown and the app stops further execution.

---

## Technical Details

### **Key Libraries Used**
- `streamlit`: For building the interactive web UI.
- `tmdbv3api`: For accessing TMDb's movie, genre, and discovery endpoints.

### **API Key**
- The TMDb API key is required and set in the script. Replace the placeholder with your own key if deploying publicly.

### **Image Handling**
- Movie posters are fetched using TMDb's image base URL. If a movie lacks a poster, a placeholder image is used.

### **Grid Layout**
- Streamlit's `st.columns` is used to create a responsive grid for displaying movie posters and titles.

---

## How to Run the Project

1. **Install Dependencies:**
   - Open a terminal in the project directory.
   - Run:
     ```powershell
     pip install streamlit tmdbv3api
     ```

2. **Run the App:**
   - In the terminal, execute:
     ```powershell
     streamlit run system.py
     ```
   - This will open the app in your default web browser.

3. **Usage:**
   - Select a genre from the dropdown.
   - Click the "Get Recommendations" button.
   - View the top 20 movies with posters in the selected genre.

---

## File Structure

```
Movie/
│
├── system.py      # Main Streamlit app script
├── README.md      # This documentation file
```

---

## Notes
- The app uses a public TMDb API key for demonstration. For production, use your own key and keep it secure.
- The app only displays movies with at least 100 votes to ensure quality recommendations.
- The UI is simple and can be extended with more features (e.g., search, ratings, trailers).

---

## Credits
- [TMDb API](https://www.themoviedb.org/documentation/api) for movie data.
- [Streamlit](https://streamlit.io/) for the web app framework.
- [tmdbv3api](https://pypi.org/project/tmdbv3api/) Python wrapper for TMDb.

---

## License
This project is for educational/demo purposes. Please check TMDb's terms of use for API usage policies.
