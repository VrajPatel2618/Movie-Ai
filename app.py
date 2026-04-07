import os
import random
import requests
from flask import Flask, render_template, jsonify, request
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

API_KEY   = os.getenv("TMDB_API_KEY")
BASE_URL  = "https://api.themoviedb.org/3"
IMG_W500  = "https://image.tmdb.org/t/p/w500"
IMG_W1280 = "https://image.tmdb.org/t/p/w1280"

# ── Language helpers ────────────────────────────────────────────────────────
LANG_NAMES = {
    "en": "English",    "hi": "Hindi",      "ko": "Korean",     "ja": "Japanese",
    "es": "Spanish",    "fr": "French",     "de": "German",     "pt": "Portuguese",
    "it": "Italian",    "zh": "Chinese",    "ar": "Arabic",     "ru": "Russian",
    "ta": "Tamil",      "te": "Telugu",     "ml": "Malayalam",  "bn": "Bengali",
    "tr": "Turkish",    "nl": "Dutch",      "sv": "Swedish",    "pl": "Polish",
    "th": "Thai",       "id": "Indonesian",
}
LANG_FLAGS = {
    "en": "🇺🇸", "hi": "🇮🇳", "ko": "🇰🇷", "ja": "🇯🇵", "es": "🇪🇸",
    "fr": "🇫🇷", "de": "🇩🇪", "pt": "🇧🇷", "it": "🇮🇹", "zh": "🇨🇳",
    "ar": "🇸🇦", "ru": "🇷🇺", "ta": "🎬",  "te": "🎬",  "ml": "🎬",
    "bn": "🇧🇩", "tr": "🇹🇷", "th": "🇹🇭", "id": "🇮🇩",
}


def lang_label(code):
    return f"{LANG_FLAGS.get(code, '🌐')} {LANG_NAMES.get(code, code.upper())}"


# ── Streaming / download platforms ──────────────────────────────────────────
WATCH_INFO = {
    "movie": {
        "online": [
            {"name": "Netflix",        "url": "https://www.netflix.com",       "icon": "🎬", "type": "Subscription"},
            {"name": "Amazon Prime",   "url": "https://www.primevideo.com",    "icon": "📦", "type": "Subscription"},
            {"name": "Disney+",        "url": "https://www.disneyplus.com",    "icon": "🏰", "type": "Subscription"},
            {"name": "Apple TV+",      "url": "https://tv.apple.com",          "icon": "🍎", "type": "Subscription"},
            {"name": "Hulu",           "url": "https://www.hulu.com",          "icon": "🟢", "type": "Subscription"},
            {"name": "JioCinema",      "url": "https://www.jiocinema.com",     "icon": "📱", "type": "Free/Premium"},
            {"name": "Hotstar",        "url": "https://www.hotstar.com",       "icon": "⭐", "type": "Subscription"},
            {"name": "SonyLIV",        "url": "https://www.sonyliv.com",       "icon": "📺", "type": "Subscription"},
            {"name": "Zee5",           "url": "https://www.zee5.com",          "icon": "5️⃣", "type": "Subscription"},
            {"name": "YouTube (Free)", "url": "https://www.youtube.com/movies","icon": "▶️", "type": "Free"},
        ],
        "download": [
            {"name": "YTS",            "url": "https://yts.mx",                "icon": "⬇️", "note": "High quality, small size"},
            {"name": "1337x",          "url": "https://1337x.to",              "icon": "🔗", "note": "Large collection"},
            {"name": "The Pirate Bay", "url": "https://thepiratebay.org",      "icon": "🏴", "note": "Classic torrent site"},
            {"name": "RARBG Mirror",   "url": "https://rarbgmirror.com",       "icon": "📀", "note": "Movies & TV"},
            {"name": "Telegram",       "url": "https://telegram.org",          "icon": "✈️", "note": "Search movie name in Telegram"},
        ]
    },
    "tv": {
        "online": [
            {"name": "Netflix",        "url": "https://www.netflix.com",       "icon": "🎬", "type": "Subscription"},
            {"name": "Amazon Prime",   "url": "https://www.primevideo.com",    "icon": "📦", "type": "Subscription"},
            {"name": "Disney+",        "url": "https://www.disneyplus.com",    "icon": "🏰", "type": "Subscription"},
            {"name": "Apple TV+",      "url": "https://tv.apple.com",          "icon": "🍎", "type": "Subscription"},
            {"name": "JioCinema",      "url": "https://www.jiocinema.com",     "icon": "📱", "type": "Free/Premium"},
            {"name": "Hotstar",        "url": "https://www.hotstar.com",       "icon": "⭐", "type": "Subscription"},
            {"name": "SonyLIV",        "url": "https://www.sonyliv.com",       "icon": "📺", "type": "Subscription"},
            {"name": "Zee5",           "url": "https://www.zee5.com",          "icon": "5️⃣", "type": "Subscription"},
        ],
        "download": [
            {"name": "EZTV",           "url": "https://eztv.re",               "icon": "📡", "note": "TV shows specialist"},
            {"name": "1337x",          "url": "https://1337x.to",              "icon": "🔗", "note": "Large collection"},
            {"name": "The Pirate Bay", "url": "https://thepiratebay.org",      "icon": "🏴", "note": "Classic torrent site"},
            {"name": "Telegram",       "url": "https://telegram.org",          "icon": "✈️", "note": "Search series name in Telegram"},
        ]
    }
}


def tmdb_get(endpoint, params=None):
    p = {"api_key": API_KEY, "language": "en-US"}
    if params:
        p.update(params)
    r = requests.get(f"{BASE_URL}{endpoint}", params=p, timeout=10)
    r.raise_for_status()
    return r.json()


def fmt_movie(m):
    poster    = f"{IMG_W500}{m['poster_path']}"   if m.get("poster_path")   else "https://placehold.co/500x750/1a1a25/555?text=No+Poster"
    backdrop  = f"{IMG_W1280}{m['backdrop_path']}" if m.get("backdrop_path") else None
    orig_lang = m.get("original_language", "")
    # spoken_languages only present on detail pages; use empty list for list views
    spoken    = [lang_label(l.get("iso_639_1", "")) for l in m.get("spoken_languages", [])]
    return {
        "id":               m.get("id"),
        "title":            m.get("title") or m.get("name", "Unknown"),
        "overview":         m.get("overview", ""),
        "rating":           round(m.get("vote_average", 0) or 0, 1),
        "votes":            m.get("vote_count", 0),
        "year":             (m.get("release_date") or m.get("first_air_date") or "")[:4] or "—",
        "poster":           poster,
        "backdrop":         backdrop,
        "media_type":       m.get("media_type", "movie"),
        "orig_lang":        orig_lang,
        "orig_lang_label":  lang_label(orig_lang),
        "spoken_languages": spoken,
    }


def fmt_tv(m):
    poster    = f"{IMG_W500}{m['poster_path']}"   if m.get("poster_path")   else "https://placehold.co/500x750/1a1a25/555?text=No+Poster"
    backdrop  = f"{IMG_W1280}{m['backdrop_path']}" if m.get("backdrop_path") else None
    orig_lang = m.get("original_language", "")
    spoken    = [lang_label(l.get("iso_639_1", "")) for l in m.get("spoken_languages", [])]
    return {
        "id":               m.get("id"),
        "title":            m.get("name") or m.get("original_name", "Unknown"),
        "overview":         m.get("overview", ""),
        "rating":           round(m.get("vote_average", 0) or 0, 1),
        "votes":            m.get("vote_count", 0),
        "year":             (m.get("first_air_date") or "")[:4] or "—",
        "seasons":          m.get("number_of_seasons"),
        "poster":           poster,
        "backdrop":         backdrop,
        "media_type":       "tv",
        "orig_lang":        orig_lang,
        "orig_lang_label":  lang_label(orig_lang),
        "spoken_languages": spoken,
    }


# ── Routes ──────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


# ── Genres ────
@app.route("/api/genres/movie")
def api_movie_genres():
    try:
        data = tmdb_get("/genre/movie/list")
        return jsonify(data.get("genres", []))
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/genres/tv")
def api_tv_genres():
    try:
        data = tmdb_get("/genre/tv/list")
        return jsonify(data.get("genres", []))
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── Movie detail (with spoken languages) ────
@app.route("/api/movies/<int:movie_id>/detail")
def api_movie_detail(movie_id):
    try:
        data = tmdb_get(f"/movie/{movie_id}")
        return jsonify(fmt_movie(data))
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── TV detail (with spoken languages) ────
@app.route("/api/tv/<int:tv_id>/detail")
def api_tv_detail(tv_id):
    try:
        data = tmdb_get(f"/tv/{tv_id}")
        return jsonify(fmt_tv(data))
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── Movies by genre ────
@app.route("/api/movies/genre/<int:genre_id>")
def api_by_genre(genre_id):
    try:
        lang   = request.args.get("lang", "")
        params = {
            "with_genres":       genre_id,
            "sort_by":           request.args.get("sort_by", "popularity.desc"),
            "vote_average.gte":  request.args.get("min_rating", 0),
            "vote_count.gte":    50,
            "primary_release_date.gte": f"{request.args.get('year_from','1970')}-01-01",
            "primary_release_date.lte": f"{request.args.get('year_to','2025')}-12-31",
        }
        if lang:
            params["with_original_language"] = lang
        data = tmdb_get("/discover/movie", params)
        return jsonify([fmt_movie(m) for m in data.get("results", [])[:20]])
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── TV by genre ────
@app.route("/api/tv/genre/<int:genre_id>")
def api_tv_by_genre(genre_id):
    try:
        lang   = request.args.get("lang", "")
        params = {
            "with_genres":      genre_id,
            "sort_by":          request.args.get("sort_by", "popularity.desc"),
            "vote_average.gte": request.args.get("min_rating", 0),
            "vote_count.gte":   50,
            "first_air_date.gte": f"{request.args.get('year_from','1970')}-01-01",
            "first_air_date.lte": f"{request.args.get('year_to','2025')}-12-31",
        }
        if lang:
            params["with_original_language"] = lang
        data = tmdb_get("/discover/tv", params)
        return jsonify([fmt_tv(m) for m in data.get("results", [])[:20]])
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── Trending ────
@app.route("/api/movies/trending")
def api_trending():
    try:
        lang    = request.args.get("lang", "")
        data    = tmdb_get("/trending/movie/week")
        results = data.get("results", [])
        if lang:
            results = [m for m in results if m.get("original_language") == lang]
        return jsonify([fmt_movie(m) for m in results[:20]])
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/tv/trending")
def api_tv_trending():
    try:
        lang    = request.args.get("lang", "")
        data    = tmdb_get("/trending/tv/week")
        results = data.get("results", [])
        if lang:
            results = [m for m in results if m.get("original_language") == lang]
        return jsonify([fmt_tv(m) for m in results[:20]])
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── Top Rated ────
@app.route("/api/movies/toprated")
def api_toprated():
    try:
        lang   = request.args.get("lang", "")
        params = {
            "sort_by":          "vote_average.desc",
            "vote_count.gte":   500,
            "primary_release_date.gte": f"{request.args.get('year_from','1970')}-01-01",
            "primary_release_date.lte": f"{request.args.get('year_to','2025')}-12-31",
        }
        if lang:
            params["with_original_language"] = lang
        data = tmdb_get("/discover/movie", params)
        return jsonify([fmt_movie(m) for m in data.get("results", [])[:20]])
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/tv/toprated")
def api_tv_toprated():
    try:
        data = tmdb_get("/tv/top_rated")
        return jsonify([fmt_tv(m) for m in data.get("results", [])[:20]])
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── Search ────
@app.route("/api/movies/search")
def api_search():
    q    = request.args.get("q", "").strip()
    lang = request.args.get("lang", "")
    if not q:
        return jsonify([])
    try:
        data    = tmdb_get("/search/movie", {"query": q})
        results = data.get("results", [])
        if lang:
            results = [m for m in results if m.get("original_language") == lang]
        return jsonify([fmt_movie(m) for m in results[:20]])
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/tv/search")
def api_tv_search():
    q    = request.args.get("q", "").strip()
    lang = request.args.get("lang", "")
    if not q:
        return jsonify([])
    try:
        data    = tmdb_get("/search/tv", {"query": q})
        results = data.get("results", [])
        if lang:
            results = [m for m in results if m.get("original_language") == lang]
        return jsonify([fmt_tv(m) for m in results[:20]])
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── Hero ────
@app.route("/api/movies/hero")
def api_hero():
    try:
        data    = tmdb_get("/trending/movie/week")
        results = data.get("results", [])
        if not results:
            return jsonify({"error": "no results"}), 404
        pick = random.choice(results[:10])
        return jsonify(fmt_movie(pick))
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── Where to watch ────
@app.route("/api/watch-info/<media_type>")
def api_watch_info(media_type):
    info = WATCH_INFO.get(media_type, WATCH_INFO["movie"])
    return jsonify(info)


if __name__ == "__main__":
    app.run(debug=False, port=5000)
