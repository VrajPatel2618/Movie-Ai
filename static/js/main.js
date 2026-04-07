'use strict';

// ── State ─────────────────────────────────────────────────────────────────
let currentHero  = null;
let trendingType = 'movie';
let topRatedType = 'movie';
let searchType   = 'movie';
let trendLoaded  = false;

// ── DOM Helpers ───────────────────────────────────────────────────────────
const $   = id  => document.getElementById(id);
const qsa = sel => document.querySelectorAll(sel);

async function apiFetch(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

// ── Toast ─────────────────────────────────────────────────────────────────
let toastTimer;
function showToast(msg, type = 'success') {
  const t = $('toast');
  clearTimeout(toastTimer);
  t.textContent = msg;
  t.className   = `toast ${type}`;
  toastTimer = setTimeout(() => t.classList.add('hidden'), 2800);
}

function stars(r) { const n = Math.round(r / 2); return '★'.repeat(n) + '☆'.repeat(5 - n); }
function showLoader(id) { $(id).classList.remove('hidden'); }
function hideLoader(id) { $(id).classList.add('hidden'); }

// ── Render Grid ───────────────────────────────────────────────────────────
function renderGrid(containerId, movies) {
  const grid = $(containerId);
  grid.innerHTML = '';
  if (!movies || !movies.length) {
    grid.innerHTML = '<p style="color:var(--txt2);padding:2rem">No results found. Try a different language or genre.</p>';
    return;
  }
  movies.forEach((m) => {
    const isTV = m.media_type === 'tv';
    const card = document.createElement('div');
    card.className = 'movie-card';
    card.innerHTML = `
      <div class="card-poster-wrap">
        <img class="card-poster" src="${m.poster}" alt="${m.title}" loading="lazy"/>
        ${isTV ? '<span class="card-type-badge">📺 Series</span>' : ''}
        <div class="card-overlay">
          <p class="overlay-overview">${m.overview || 'No overview available.'}</p>
          <div style="font-size: 0.85rem; color: #ccc; margin-bottom: 0.5rem; text-align: center;">${m.orig_lang_label || ''}</div>
          <div class="overlay-btns">
            <button class="overlay-where-btn">📺 Where to Watch</button>
          </div>
        </div>
      </div>
      <div class="card-body">
        <p class="card-title">${m.title}</p>
        <div class="card-footer">
          <span class="card-rating">⭐ ${m.rating.toFixed(1)}</span>
          <span class="card-year">${m.year}</span>
        </div>
      </div>`;

    card.querySelector('.card-poster-wrap').addEventListener('click', e => {
      if (e.target.closest('button')) return;
      fetchAndOpenModal(m);
    });
    card.querySelector('.overlay-where-btn').addEventListener('click', () => {
      openWhere(m.title, m.media_type || 'movie');
    });
    grid.appendChild(card);
  });
}

// ── Hero ──────────────────────────────────────────────────────────────────
async function loadHero() {
  try {
    const m = await apiFetch('/api/movies/hero');
    currentHero = m;
    if (m.backdrop || m.poster)
      $('heroBg').style.backgroundImage = `url('${m.backdrop || m.poster}')`;
    $('heroTitle').textContent    = m.title;
    $('heroOverview').textContent = m.overview;
    $('heroRating').textContent   = `⭐ ${m.rating.toFixed(1)}  ${stars(m.rating)}`;
    $('heroYear').textContent     = `📅 ${m.year}`;
  } catch(e) { console.error('Hero error', e); }
}
$('heroRefresh').addEventListener('click', loadHero);
$('heroWhere').addEventListener('click', () => { if (currentHero) openWhere(currentHero.title, 'movie'); });

// ── Detail Modal ──────────────────────────────────────────────────────────
function openModal(m) {
  const isTV = m.media_type === 'tv';
  $('modalMediaBadge').textContent = isTV ? '📺 TV Series' : '🎬 Movie';
  $('modalMediaBadge').className   = `modal-media-badge ${isTV ? 'tv-badge' : 'movie-badge'}`;
  $('modalTitle').textContent      = m.title;
  $('modalOverview').textContent   = m.overview || 'No overview available.';
  $('modalRating').textContent     = `⭐ ${m.rating.toFixed(1)}  ${stars(m.rating)}`;
  $('modalYear').textContent       = `📅 ${m.year}`;
  $('modalVotes').textContent      = `🗳 ${(m.votes||0).toLocaleString()} votes`;
  const seasEl = $('modalSeasons');
  seasEl.textContent = m.seasons ? `📺 ${m.seasons} Season${m.seasons>1?'s':''}` : '';
  $('modalLang').textContent       = m.orig_lang_label || '';
  $('modalPoster').src      = m.poster;
  $('modalPoster').alt      = m.title;
  $('modalBackdrop').style.backgroundImage = `url('${m.backdrop || m.poster}')`;
  $('modalWhereBtn').onclick = () => { closeModal(); openWhere(m.title, m.media_type || 'movie'); };

  $('modalOverlay').classList.remove('hidden');
  document.body.style.overflow = 'hidden';
}

async function fetchAndOpenModal(m) {
  openModal(m); // open immediate with what we have
  try {
    const url = m.media_type === 'tv' ? `/api/tv/${m.id}/detail` : `/api/movies/${m.id}/detail`;
    const full = await apiFetch(url);
    if (full.spoken_languages && full.spoken_languages.length) {
      $('modalLang').textContent = full.spoken_languages.join(', ');
    }
  } catch (e) {
    console.error("error fetching details", e);
  }
}
function closeModal() {
  $('modalOverlay').classList.add('hidden');
  document.body.style.overflow = '';
}
$('modalClose').addEventListener('click', closeModal);
$('modalOverlay').addEventListener('click', e => { if (e.target === $('modalOverlay')) closeModal(); });

// ── Where to Watch modal ──────────────────────────────────────────────────
async function openWhere(title, mediaType) {
  $('whereTitle').textContent = `📺 Where to Watch`;
  $('whereSub').textContent   = `"${title}" — streaming & download options`;
  $('onlinePlatforms').innerHTML   = '<p style="color:var(--txt2);font-size:.85rem">Loading…</p>';
  $('downloadPlatforms').innerHTML = '';
  $('whereOverlay').classList.remove('hidden');
  document.body.style.overflow = 'hidden';

  try {
    const info = await apiFetch(`/api/watch-info/${mediaType}`);
    $('onlinePlatforms').innerHTML = info.online.map(p => {
      const tagClass = p.type && p.type.toLowerCase().includes('free') ? 'tag-free' : 'tag-sub';
      return `<a class="platform-card" href="${p.url}" target="_blank" rel="noopener">
        <span class="platform-icon">${p.icon}</span>
        <span><div class="platform-name">${p.name}</div><div class="platform-meta">Click to open</div></span>
        <span class="platform-tag ${tagClass}">${p.type || 'Stream'}</span>
      </a>`;
    }).join('');
    $('downloadPlatforms').innerHTML = info.download.map(p => `
      <a class="platform-card" href="${p.url}" target="_blank" rel="noopener">
        <span class="platform-icon">${p.icon}</span>
        <span><div class="platform-name">${p.name}</div><div class="platform-meta">${p.note}</div></span>
        <span class="platform-tag tag-torrent">Torrent</span>
      </a>`).join('');
  } catch(e) {
    $('onlinePlatforms').innerHTML = '<p style="color:var(--txt2)">Failed to load.</p>';
  }
}
function closeWhere() {
  $('whereOverlay').classList.add('hidden');
  document.body.style.overflow = '';
}
$('whereClose').addEventListener('click', closeWhere);
$('whereOverlay').addEventListener('click', e => { if (e.target === $('whereOverlay')) closeWhere(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') { closeModal(); closeWhere(); } });

// ── Tabs ──────────────────────────────────────────────────────────────────
function switchTab(name) {
  qsa('.nav-tab').forEach(t => t.classList.toggle('active', t.dataset.tab === name));
  qsa('.tab-pane').forEach(p => {
    p.classList.toggle('active', p.id === `tab-${name}`);
    p.classList.toggle('hidden', p.id !== `tab-${name}`);
  });
  if (name === 'trending' && !trendLoaded) { loadTrending(); trendLoaded = true; }
  if (name === 'series' && !$('tvGenreSelect').options.length) loadTVGenres();
}
qsa('.nav-tab').forEach(t => t.addEventListener('click', () => switchTab(t.dataset.tab)));

// ── Genres ────────────────────────────────────────────────────────────────
async function loadMovieGenres() {
  try {
    const genres = await apiFetch('/api/genres/movie');
    $('genreSelect').innerHTML = genres.map(g => `<option value="${g.id}">${g.name}</option>`).join('');
  } catch(e) { $('genreSelect').innerHTML = '<option>Error loading</option>'; }
}
async function loadTVGenres() {
  try {
    const genres = await apiFetch('/api/genres/tv');
    $('tvGenreSelect').innerHTML = genres.map(g => `<option value="${g.id}">${g.name}</option>`).join('');
  } catch(e) { $('tvGenreSelect').innerHTML = '<option>Error loading</option>'; }
}

// ── Browse Movies ─────────────────────────────────────────────────────────
$('btnFetch').addEventListener('click', async () => {
  const id   = $('genreSelect').value;
  const name = $('genreSelect').selectedOptions[0]?.text || '';
  const lang = $('langSelect').value;
  $('browseTitle').textContent = `${name} Movies${lang ? ' · ' + $('langSelect').selectedOptions[0].text : ''}`;
  $('browseGrid').innerHTML = '';
  showLoader('browseLoader');
  try {
    const movies = await apiFetch(
      `/api/movies/genre/${id}?sort_by=${$('sortSelect').value}&min_rating=${$('ratingSlider').value}&year_from=${$('yearFrom').value}&year_to=${$('yearTo').value}&lang=${lang}`
    );
    hideLoader('browseLoader');
    renderGrid('browseGrid', movies);
  } catch(e) { hideLoader('browseLoader'); showToast('Failed to load movies.', 'error'); }
});
$('ratingSlider').addEventListener('input', e => { $('ratingVal').textContent = parseFloat(e.target.value).toFixed(1); });

// ── Browse Series ─────────────────────────────────────────────────────────
$('btnFetchTV').addEventListener('click', async () => {
  const id   = $('tvGenreSelect').value;
  const name = $('tvGenreSelect').selectedOptions[0]?.text || '';
  const lang = $('tvLangSelect').value;
  $('seriesTitle').textContent = `${name} Series${lang ? ' · ' + $('tvLangSelect').selectedOptions[0].text : ''}`;
  $('seriesGrid').innerHTML = '';
  showLoader('seriesLoader');
  try {
    const series = await apiFetch(
      `/api/tv/genre/${id}?sort_by=${$('tvSortSelect').value}&min_rating=${$('tvRatingSlider').value}&year_from=${$('tvYearFrom').value}&year_to=${$('tvYearTo').value}&lang=${lang}`
    );
    hideLoader('seriesLoader');
    renderGrid('seriesGrid', series);
  } catch(e) { hideLoader('seriesLoader'); showToast('Failed to load series.', 'error'); }
});
$('tvRatingSlider').addEventListener('input', e => { $('tvRatingVal').textContent = parseFloat(e.target.value).toFixed(1); });

// ── Toggle helper ─────────────────────────────────────────────────────────
function setToggle(activeBtn, inactiveBtn, type, setter) {
  activeBtn.classList.add('active');
  inactiveBtn.classList.remove('active');
  setter(type);
}

// ── Trending ──────────────────────────────────────────────────────────────
async function loadTrending() {
  $('trendingGrid').innerHTML = '';
  showLoader('trendingLoader');
  const lang = $('trendLangSelect').value;
  const url  = trendingType === 'movie'
    ? `/api/movies/trending?lang=${lang}`
    : `/api/tv/trending?lang=${lang}`;
  $('trendTitle').textContent = trendingType === 'movie' ? '🔥 Trending Movies This Week' : '🔥 Trending Series This Week';
  try {
    const data = await apiFetch(url);
    hideLoader('trendingLoader');
    renderGrid('trendingGrid', data);
  } catch(e) { hideLoader('trendingLoader'); showToast('Failed to load trending.', 'error'); }
}
$('btnTrending').addEventListener('click', loadTrending);
$('trendLangSelect').addEventListener('change', loadTrending);
$('trendMovieBtn').addEventListener('click', () => { setToggle($('trendMovieBtn'),$('trendTVBtn'),'movie', v => trendingType=v); loadTrending(); });
$('trendTVBtn').addEventListener('click',    () => { setToggle($('trendTVBtn'),$('trendMovieBtn'),'tv',   v => trendingType=v); loadTrending(); });

// ── Top Rated ─────────────────────────────────────────────────────────────
async function loadTopRated() {
  $('topratedGrid').innerHTML = '';
  showLoader('topratedLoader');
  const lang = $('topLangSelect').value;
  const yf = $('trYearFrom').value, yt = $('trYearTo').value;
  const url  = topRatedType === 'movie'
    ? `/api/movies/toprated?year_from=${yf}&year_to=${yt}&lang=${lang}`
    : `/api/tv/toprated`;
  try {
    const data = await apiFetch(url);
    hideLoader('topratedLoader');
    renderGrid('topratedGrid', data);
  } catch(e) { hideLoader('topratedLoader'); showToast('Failed to load top rated.', 'error'); }
}
$('btnTopRated').addEventListener('click', loadTopRated);
$('topMovieBtn').addEventListener('click', () => { setToggle($('topMovieBtn'),$('topTVBtn'),'movie', v => topRatedType=v); });
$('topTVBtn').addEventListener('click',    () => { setToggle($('topTVBtn'),$('topMovieBtn'),'tv',   v => topRatedType=v); });

// ── Search ────────────────────────────────────────────────────────────────
$('searchMovieBtn').addEventListener('click', () => { setToggle($('searchMovieBtn'),$('searchTVBtn'),'movie', v => searchType=v); });
$('searchTVBtn').addEventListener('click',    () => { setToggle($('searchTVBtn'),$('searchMovieBtn'),'tv',   v => searchType=v); });

async function doSearch(query) {
  if (!query.trim()) return showToast('Type something to search.', 'info');
  switchTab('search');
  $('searchInput').value = query;
  $('searchGrid').innerHTML = '';
  $('searchResultsHeader').classList.remove('hidden');
  $('searchResultsTitle').textContent = `Searching for "${query}"…`;
  showLoader('searchLoader');
  const lang = $('searchLangSelect').value;
  const url  = searchType === 'movie'
    ? `/api/movies/search?q=${encodeURIComponent(query)}&lang=${lang}`
    : `/api/tv/search?q=${encodeURIComponent(query)}&lang=${lang}`;
  try {
    const data = await apiFetch(url);
    hideLoader('searchLoader');
    $('searchResultsTitle').textContent = `${data.length} result${data.length!==1?'s':''} for "${query}"`;
    renderGrid('searchGrid', data);
  } catch(e) { hideLoader('searchLoader'); showToast('Search failed.', 'error'); }
}
$('btnSearch').addEventListener('click', () => doSearch($('searchInput').value));
$('searchInput').addEventListener('keydown', e => { if (e.key==='Enter') doSearch($('searchInput').value); });
$('navSearchInput').addEventListener('keydown', e => { if (e.key==='Enter') doSearch($('navSearchInput').value); });

// ── Navbar scroll ─────────────────────────────────────────────────────────
window.addEventListener('scroll', () => {
  $('navbar').classList.toggle('scrolled', window.scrollY > 60);
});

// ── Init ──────────────────────────────────────────────────────────────────
(async function init() {
  await loadMovieGenres();
  await loadHero();
})();
