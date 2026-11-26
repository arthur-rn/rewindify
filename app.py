import os
from collections import defaultdict, Counter
from flask import Flask, request, redirect, session, url_for, render_template, jsonify
from dotenv import load_dotenv
import spotipy
from spotipy.oauth2 import SpotifyOAuth

# 1. Carrega as variáveis do .env
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "sound_snap_secret_key_super_secreta_123")
app.config['SESSION_COOKIE_NAME'] = 'rewindify_session'

# 2. Configurações da API do Spotify
CLIENT_ID = os.getenv("SPOTIPY_CLIENT_ID")
CLIENT_SECRET = os.getenv("SPOTIPY_CLIENT_SECRET")
REDIRECT_URI = os.getenv("SPOTIPY_REDIRECT_URI", "http://127.0.0.1:5000/callback")

SCOPE = "user-top-read user-read-recently-played"

def create_spotify_oauth():
    return SpotifyOAuth(
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        redirect_uri=REDIRECT_URI,
        scope=SCOPE,
        cache_handler=spotipy.cache_handler.FlaskSessionCacheHandler(session),
        show_dialog=True
    )

def get_spotify_client():
    sp_oauth = create_spotify_oauth()
    token_info = sp_oauth.validate_token(sp_oauth.cache_handler.get_cached_token())
    if not token_info:
        return None
    return spotipy.Spotify(auth=token_info['access_token'])


# --- FUNÇÕES AUXILIARES DE BUSCA ---

def get_top_tracks(sp, time_range, limit=5):
    results = sp.current_user_top_tracks(limit=limit, time_range=time_range)
    items = []
    for idx, item in enumerate(results.get('items', []), 1):
        items.append({
            'rank': idx,
            'name': item['name'],
            'subtitle': ", ".join([a['name'] for a in item['artists']]),
            'image': item['album']['images'][0]['url'] if item['album']['images'] else '',
            'spotify_url': item['external_urls']['spotify']
        })
    return items

def get_top_artists_and_genre(sp, time_range, limit=5):
    """Busca artistas e calcula o gênero mais frequente com precisão"""
    items = []
    genre_counter = Counter()

    # 1. Tenta buscar direto de top_artists do período
    raw_artists = []
    try:
        results = sp.current_user_top_artists(limit=20, time_range=time_range)
        raw_artists = results.get('items', [])
    except Exception:
        raw_artists = []

    # 2. Se o período atual não tiver artistas suficientes (típico do 1 mês), busca o histórico consolidado (medium_term) para extrair os gêneros reais
    if not raw_artists:
        try:
            results_backup = sp.current_user_top_artists(limit=20, time_range='medium_term')
            for a in results_backup.get('items', []):
                for g in a.get('genres', []):
                    genre_counter[g.title()] += 1
        except Exception:
            pass

    if raw_artists and len(raw_artists) > 0:
        for idx, item in enumerate(raw_artists[:limit], 1):
            genres = ", ".join(item['genres'][:2]).title() if item.get('genres') else "Artista"
            items.append({
                'rank': idx,
                'name': item['name'],
                'subtitle': genres,
                'image': item['images'][0]['url'] if item.get('images') else '',
                'spotify_url': item['external_urls']['spotify']
            })
        for item in raw_artists:
            for g in item.get('genres', []):
                genre_counter[g.title()] += 1
    else:
        # Fallback: extrai os artistas das 50 principais faixas
        top_tracks = sp.current_user_top_tracks(limit=50, time_range=time_range).get('items', [])
        artist_scores = defaultdict(lambda: {'score': 0, 'data': None})

        for rank, track in enumerate(top_tracks):
            weight = 50 - rank
            for artist in track.get('artists', []):
                art_id = artist.get('id')
                if not art_id:
                    continue
                artist_scores[art_id]['score'] += weight
                if not artist_scores[art_id]['data']:
                    artist_scores[art_id]['data'] = {
                        'id': art_id,
                        'name': artist['name'],
                        'subtitle': 'Artista',
                        'image': track['album']['images'][0]['url'] if track.get('album', {}).get('images') else '',
                        'spotify_url': artist.get('external_urls', {}).get('spotify', '')
                    }

        sorted_artists = sorted(artist_scores.values(), key=lambda x: x['score'], reverse=True)[:limit]

        # Busca dados oficiais de cada artista (gênero e foto real)
        for entry in sorted_artists:
            art_id = entry['data'].get('id')
            if art_id:
                try:
                    art_info = sp.artist(art_id)
                    if art_info.get('images') and len(art_info['images']) > 0:
                        entry['data']['image'] = art_info['images'][0]['url']
                    if art_info.get('genres') and len(art_info['genres']) > 0:
                        entry['data']['subtitle'] = ", ".join(art_info['genres'][:2]).title()
                        for g in art_info['genres']:
                            genre_counter[g.title()] += 1
                except Exception:
                    pass

        for idx, entry in enumerate(sorted_artists, 1):
            item = entry['data']
            item['rank'] = idx
            items.append(item)

    # Identifica o gênero dominante real
    most_common = genre_counter.most_common(1)
    if most_common:
        top_genre = most_common[0][0]
    elif items and items[0].get('subtitle') and items[0]['subtitle'] != 'Artista':
        top_genre = items[0]['subtitle'].split(',')[0].strip()
    else:
        top_genre = "Pop / Urban"

    return items, top_genre


# --- ROTAS ---

@app.route('/')
def index():
    sp = get_spotify_client()
    user_info = None
    if sp:
        try:
            user_info = sp.current_user()
        except Exception:
            session.clear()
            return redirect(url_for('index'))
    return render_template('index.html', user=user_info)

@app.route('/login')
def login():
    sp_oauth = create_spotify_oauth()
    return redirect(sp_oauth.get_authorize_url())

@app.route('/callback')
def callback():
    sp_oauth = create_spotify_oauth()
    session.clear()
    code = request.args.get('code')
    if code:
        sp_oauth.get_access_token(code)
    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


@app.route('/api/top')
def get_top():
    sp = get_spotify_client()
    if not sp:
        return jsonify({'error': 'Não autenticado'}), 401

    category = request.args.get('type', 'summary')
    time_range = request.args.get('time_range', 'short_term')
    limit = int(request.args.get('limit', 5))

    try:
        if category == 'summary':
            tracks = get_top_tracks(sp, time_range, limit=5)
            artists, top_genre = get_top_artists_and_genre(sp, time_range, limit=5)
            top_artist = artists[0] if artists else None

            return jsonify({
                'category': 'summary',
                'time_range': time_range,
                'top_artist': top_artist,
                'top_genre': top_genre,
                'tracks': tracks,
                'artists': artists
            })

        elif category == 'tracks':
            items = get_top_tracks(sp, time_range, limit=limit)
            return jsonify({'items': items, 'category': category, 'time_range': time_range})

        elif category == 'artists':
            items, _ = get_top_artists_and_genre(sp, time_range, limit=limit)
            return jsonify({'items': items, 'category': category, 'time_range': time_range})

        elif category == 'albums':
            top_tracks = sp.current_user_top_tracks(limit=50, time_range=time_range).get('items', [])
            album_scores = defaultdict(lambda: {'score': 0, 'data': None})

            for rank, track in enumerate(top_tracks):
                album = track['album']
                album_id = album['id']
                weight = 50 - rank

                album_scores[album_id]['score'] += weight
                if not album_scores[album_id]['data']:
                    album_scores[album_id]['data'] = {
                        'name': album['name'],
                        'subtitle': ", ".join([a['name'] for a in album['artists']]),
                        'image': album['images'][0]['url'] if album['images'] else '',
                        'spotify_url': album['external_urls']['spotify']
                    }

            sorted_albums = sorted(album_scores.values(), key=lambda x: x['score'], reverse=True)[:limit]
            items = []
            for idx, entry in enumerate(sorted_albums, 1):
                item = entry['data']
                item['rank'] = idx
                items.append(item)

            return jsonify({'items': items, 'category': category, 'time_range': time_range})

        return jsonify({'error': 'Categoria inválida'}), 400

    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
