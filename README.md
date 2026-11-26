# 🎵 Rewindify

> **Seus gostos musicais em formato Story.** Conecte seu Spotify, descubra seus hábitos musicais em diferentes épocas e gere cartões verticais em alta definição (9:16) prontos para compartilhar no Instagram Stories, WhatsApp Status e outras redes.

---

## ✨ Funcionalidades Atuais

### 1. 📊 Categorias e Métricas Inteligentes
* **Minha Trilha Sonora (Resumo Geral):** Layout hero com o seu Artista #1 em destaque, cálculo do seu gênero musical mais ouvido e grids sincronizados com o seu Top 5 Músicas e Top 5 Artistas.
* **Top Músicas:** As 5 faixas que não saíram do seu fone de ouvido, com capa de álbum em alta qualidade e nome dos artistas.
* **Top Artistas:** Os 5 artistas mais ouvidos com fotos oficiais e gêneros associados.
* **Top Álbuns:** Ranking inteligente dos 5 álbuns mais escutados, extraído e consolidado a partir do seu histórico de reprodução.

### 2. ⏳ Períodos Selecionáveis
* **1 Mês (Curto Prazo):** A obsessão musical do seu momento atual.
* **6 Meses (Médio Prazo):** A trilha sonora da sua rotina recente.
* **Histórico Completo (Longo Prazo):** Seus gostos definitivos e clássicos de todos os tempos.

### 3. 🎨 Story Studio (Customização Visual Completa)
* **Proporção Vertical 9:16:** Formato otimizado para stories de celulares.
* **Temas Rápidos Pré-configurados:**
  * 🟢 **Dark:** Visual clássico e elegante do Spotify.
  * 🟣 **Violet:** Gradiente vibrante e atmosférico estilo *Wrapped*.
  * 🌅 **Sunset:** Tons quentes e modernos.
  * 🏙️ **Cyber:** Visual neon futurista.
  * 🌲 **Forest:** Tons orgânicos e sóbrios de verde.
  * 🧾 **Recibo (Retro):** Estilo minimalista claro inspirado em tickets de compra.
* **Cores Customizadas:** Seletor de cores (*Color Picker*) em tempo real para o Fundo (*Background*) e Destaques (*Accent Color*).
* **Tipografias Exclusivas (Google Fonts):**
  * **Moderna:** *Plus Jakarta Sans* (geométrica e limpa)
  * **Pôster:** *Oswald* (impactante e condensada)
  * **Retrô:** *Space Mono* (estilo máquina de escrever / terminal)
  * **Editorial:** *Playfair Display* (elegante e clássica com serifa)
* **Título Personalizável:** Altere o cabeçalho padrão para o texto que quiser em tempo real.
* **Controles Rápidos (Toggles):**
  * Exibir ou ocultar a sua foto de perfil do Spotify no topo do Story.
  * Exibir ou ocultar a numeração dos rankings (#1 ao #5).

### 4. 📲 Exportação & Compartilhamento de Alta Resolução
* **Renderização Pixel-Perfect (`html-to-image`):** Exportação nativa via SVG `<foreignObject>` direto pelo navegador. Garante que o PNG baixado seja 100% idêntico à pré-visualização, mantendo o enquadramento exato das fontes, sombras, cantos arredondados, efeitos de brilho (*blur*) e *object-fit* das imagens.
* **Alta Definição (Escala 3x):** Imagens nítidas e cristalinas, sem borrões ao postar nas redes sociais.
* **Compartilhamento Nativo (Web Share API):** Botão "Compartilhar" que aciona diretamente a gaveta nativa do celular (Instagram Stories, WhatsApp, salvar no rolo da câmera).
* **Download Instantâneo em PNG:** Salve o arquivo localmente com apenas um clique.

---

## 🛠️ Tecnologias Utilizadas

* **Backend:** Python 3.13 & [Flask](https://flask.palletsprojects.com/)
* **API do Spotify:** [Spotify Web API](https://developer.spotify.com/documentation/web-api) integrada via biblioteca [`spotipy`](https://spotipy.readthedocs.io/)
* **Autenticação:** Spotify OAuth 2.0 (Seguro, com sessão local e renovação de token)
* **Frontend:** HTML5 semântico, JavaScript moderno (ES6+) e [Tailwind CSS](https://tailwindcss.com/)
* **Captura de Imagem:** [`html-to-image`](https://github.com/bubkoo/html-to-image) (renderização SVG nativa)
* **Integração Móvel:** [Web Share API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Share_API) para compartilhamento nativo

---

## 🚀 Como Executar o Projeto Localmente

### 1. Pré-requisitos
* Python 3.10+ instalado no computador
* Conta no [Spotify Developer Dashboard](https://developer.spotify.com/dashboard) com uma aplicação cadastrada

### 2. Configuração do Spotify Developer Dashboard
No seu app dentro do dashboard do Spotify:
1. Vá em **Settings**.
2. Em **Redirect URIs**, adicione:
   ```text
   http://127.0.0.1:5000/callback
   ```
   *(Caso vá testar pelo celular na mesma rede Wi-Fi, adicione também `http://SEU_IP_LOCAL:5000/callback`)*.
3. Copie o seu **Client ID** e **Client Secret**.

### 3. Configuração do `.env`
Crie um arquivo `.env` na raiz do projeto (`Rewindify/`) com as suas chaves:
```env
SPOTIPY_CLIENT_ID=seu_client_id_aqui
SPOTIPY_CLIENT_SECRET=seu_client_secret_aqui
SPOTIPY_REDIRECT_URI=http://127.0.0.1:5000/callback
FLASK_SECRET_KEY=uma_chave_secreta_super_segura
```

### 4. Instalação e Execução

No terminal:

```powershell
# 1. Entre na pasta do projeto
cd Rewindify

# 2. Crie e ative o ambiente virtual
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Inicie o servidor Flask
python app.py
```

Abra o seu navegador e acesse: **`http://127.0.0.1:5000`**

---

## 📱 Como Testar no Celular

Como a aplicação roda em **Python/Flask** (necessitando de backend para lidar com autenticação e requisições à API do Spotify), você pode testar no celular de duas formas:

### Opção 1: Rede Wi-Fi Local (Mesma Rede)
1. Descubra o IP do seu computador rodando `ipconfig` no terminal (procure por **Endereço IPv4**, ex: `192.168.1.15`).
2. Garanta que o final do `app.py` esteja configurado com `app.run(host='0.0.0.0', port=5000)`.
3. No navegador do seu celular (conectado ao mesmo Wi-Fi), acesse: `http://192.168.1.15:5000`.

### Opção 2: Deploy Gratuito na Nuvem (Render / Railway)
1. Suba o código para o seu repositório no **GitHub**.
2. Crie uma conta no **[Render.com](https://render.com/)** e conecte seu repositório como um **Web Service**.
3. Adicione as variáveis de ambiente do `.env` nas configurações do Render.
4. Adicione a URL gerada pelo Render (ex: `https://meu-rewindify.onrender.com/callback`) no painel do Spotify Developer.

---

## 🔮 Roadmap & Próximas Atualizações

- [x] Compartilhamento nativo para redes sociais (Web Share API).
- [x] Renderização pixel-perfect com suporte nativo a fontes e imagens.
- [x] Customização tipográfica e seletor de cores dinâmico.
- [ ] Opção de alternar entre Top 5 e Top 10 itens.
- [ ] Cartão estilo Fita Cassete / Vinil / Mini Disc.
- [ ] Suporte a playlists geradas automaticamente a partir do Top 5.
