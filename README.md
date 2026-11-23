# 🎵 Rewindify

> **Uma máquina do tempo musical.** Conecte seu Spotify, descubra seus gostos favoritos em diferentes épocas e gere cartões visuais incríveis prontos para compartilhar nas redes sociais.

---

## ✨ Funcionalidades do Projeto

### 1. 📊 Estatísticas Personalizadas
* **Top 5 Músicas Mais Ouvidas:** Faixas que não saíram do seu fone de ouvido.
* **Top 5 Artistas Favoritos:** Os artistas que dominaram sua reprodução.
* **Top 5 Álbuns:** Ranking inteligente calculado a partir do seu histórico de faixas.

### 2. ⏳ Intervalos de Tempo Selecionáveis
* **Últimas 4 Semanas:** Sua obsessão do momento (Curto Prazo).
* **Últimos 6 Meses:** A trilha sonora da sua rotina recente (Médio Prazo).
* **Histórico Completo (All Time):** Seus gostos definitivos e clássicos pessoais (Longo Prazo).

### 3. 🎨 Gerador de Cartões Visuais (Estilo Stories / Feed)
* Pré-visualização em tempo real do cartão com capa oficial, nome e posição (#1 a #5).
* Temas visuais selecionáveis:
  * 🟢 **Spotify Dark:** O visual clássico e elegante do Spotify.
  * 🟣 **Midnight Neon:** Gradiente vibrante no estilo *Spotify Wrapped*.
  * 🧾 **Retro Receipt:** Estilo comprovante/recibo minimalista.
* **Download Instantâneo em PNG:** Salve a imagem com 1 clique para postar no Instagram Stories, Twitter/X ou WhatsApp.

---

## 🛠️ Tecnologias Utilizadas

* **Linguagem:** Python 3.13
* **Backend:** Flask
* **API Externa:** Spotify Web API (via biblioteca `spotipy`)
* **Autenticação:** Spotify OAuth 2.0 (Seguro e com sessão local)
* **Frontend:** HTML5, TailwindCSS (design moderno e responsivo) e JavaScript (geração dos cartões)

---

## 🚀 Como Executar o Projeto Localmente

### 1. Pré-requisitos
* Python 3 instalado
* Conta no [Spotify Developer Dashboard](https://developer.spotify.com/dashboard) com um App criado

### 2. Configuração do `.env`
Crie um arquivo `.env` na raiz do projeto com suas credenciais:
```env
SPOTIPY_CLIENT_ID=seu_client_id
SPOTIPY_CLIENT_SECRET=seu_client_secret
SPOTIPY_REDIRECT_URI=http://127.0.0.1:5000/callback
FLASK_SECRET_KEY=uma_chave_secreta_aleatoria
```

### 3. Instalação e Execução
```powershell
# Criar ambiente virtual
python -m venv .venv

# Instalar dependências
.\.venv\Scripts\pip install -r requirements.txt

# Iniciar o servidor
.\.venv\Scripts\python app.py
```
Acesse no navegador: `http://127.0.0.1:5000`

---

## 🔮 Roadmap (Ideias para o Futuro)
- [ ] Opção de alternar entre Top 5 e Top 10.
- [ ] Integração com Last.fm para períodos com datas exatas.
- [ ] Compartilhamento direto para redes sociais.
- [ ] Cartão em formato de Fita K7 / Vinil.