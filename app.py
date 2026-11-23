import os
import time
from collections import defaultdict
from flask import Flask, request, redirect, session, url_for, render_template, jsonify
from dotenv import load_dotenv
import spotipy
from spotipy.oauth2 import SpotifyOAuth

# 1. Carrega as variáveis do .env
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "uma_chave_padrao_qualquer")
app.config['SESSION_COOKIE_NAME'] = 'rewindify_session'

# 2. Configurações da API do Spotify
CLIENT_ID = os.getenv("SPOTIPY_CLIENT_ID")
CLIENT_SECRET = os.getenv("SPOTIPY_CLIENT_SECRET")
REDIRECT_URI = os.getenv("SPOTIPY_REDIRECT_URI", "http://127.0.0.1:5000/callback")

# Escopos de permissão necessários
SCOPE = "user-top-read user-read-recently-played"

def create_spotify_oauth():
    """Cria o gerenciador de autenticação OAuth do Spotify"""
    return SpotifyOAuth(
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        redirect_uri=REDIRECT_URI,
        scope=SCOPE,
        cache_handler=spotipy.cache_handler.FlaskSessionCacheHandler(session),
        show_dialog=True
    )

def get_spotify_client():
    """Retorna o cliente autenticado do Spotify ou None se não estiver logado"""
    sp_oauth = create_spotify_oauth()
    token_info = sp_oauth.validate_token(sp_oauth.cache_handler.get_cached_token())
    if not token_info:
        return None
    return spotipy.Spotify(auth=token_info['access_token'])


# --- ROTAS DE NAVEGAÇÃO E AUTENTICAÇÃO ---

@app.route('/')
def index():
    """Página principal"""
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
    """Redireciona para o login oficial do Spotify"""
    sp_oauth = create_spotify_oauth()
    auth_url = sp_oauth.get_authorize_url()
    return redirect(auth_url)

@app.route('/callback')
def callback():
    """Recebe o retorno do Spotify após o login"""
    sp_oauth = create_spotify_oauth()
    session.clear()
    code = request.args.get('code')
    if code:
        sp_oauth.get_access_token(code)
    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    """Desconecta o usuário"""
    session.clear()
    return redirect(url_for('index'))


# --- ROTA DA API QUE TRAZ OS DADOS (TOP 5 / TOP 10) ---

@app.route('/api/top')
def get_top():
    """Retorna as estatísticas do usuário em formato JSON"""
    sp = get_spotify_client()
    if not sp:
        return jsonify({'error': 'Não autenticado'}), 401

    category = request.args.get('type', 'tracks')  # tracks, artists, albums
    time_range = request.args.get('time_range', 'short_term')  # short_term, medium_term, long_term
    limit = int(request.args.get('limit', 5))  # padrão: Top 5

    try:
        if category == 'tracks':
            results = sp.current_user_top_tracks(limit=limit, time_range=time_range)
            items = []
            for idx, item in enumerate(results['items'], 1):
                items.append({
                    'rank': idx,
                    'name': item['name'],
                    'subtitle': ", ".join([a['name'] for a in item['artists']]),
                    'image': item['album']['images'][0]['url'] if item['album']['images'] else '',
                    'spotify_url': item['external_urls']['spotify']
                })
            return jsonify({'items': items, 'category': category, 'time_range': time_range})

        elif category == 'artists':
            results = sp.current_user_top_artists(limit=limit, time_range=time_range)
            items = []
            for idx, item in enumerate(results['items'], 1):
                genres = ", ".join(item['genres'][:2]).title() if item['genres'] else "Artista"
                items.append({
                    'rank': idx,
                    'name': item['name'],
                    'subtitle': genres,
                    'image': item['images'][0]['url'] if item['images'] else '',
                    'spotify_url': item['external_urls']['spotify']
                })
            return jsonify({'items': items, 'category': category, 'time_range': time_range})

        elif category == 'albums':
            # Buscamos as top 50 músicas para derivar o ranking de álbuns
            top_tracks = sp.current_user_top_tracks(limit=50, time_range=time_range)['items']
            
            # Algoritmo de peso: a faixa #1 dá 50 pontos, a #2 dá 49 pontos, etc.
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

            # Ordena os álbuns pela pontuação acumulada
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
    # Roda o servidor local na porta 5000
    app.run(debug=True, port=5000)