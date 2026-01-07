from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from passlib.context import CryptContext
import sqlite3
from starlette.middleware.sessions import SessionMiddleware

# =========================
# CONFIGURAÇÃO APP
# =========================
app = FastAPI(title="CS2 ScriptLab")
app.add_middleware(SessionMiddleware, secret_key="cs2-secret-key")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# =========================
# BANCO DE DADOS
# =========================
conn = sqlite3.connect("users.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE,
    password TEXT,
    plan TEXT
)
""")
conn.commit()

# =========================
# FUNÇÕES AUXILIARES
# =========================
def hash_password(password):
    return pwd_context.hash(password)

def verify_password(password, hashed):
    return pwd_context.verify(password, hashed)

def get_user(email):
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    return cursor.fetchone()

# =========================
# DADOS DO SISTEMA
# =========================
def tendencias_cs2():
    return [
        "Clutches improváveis em partidas ranqueadas",
        "Skins raras em gameplay real",
        "Reações de streamers em partidas decisivas",
        "Comparação de AKs após atualizações"
    ]

def noticias_cs2():
    return [
        "Valve ajusta balanceamento de armas no CS2",
        "Atualização melhora desempenho competitivo",
        "Mudanças no ranking movimentam o cenário"
    ]

def gerar_roteiro(tipo, plataforma, tom, tema):
    return f"""
HOOK (0–3s):
Você não vai acreditar no que acontece com {tema} no CS2…

INTRODUÇÃO:
Hoje vamos falar sobre {tema} dentro do Counter-Strike 2, algo que poucos jogadores realmente entendem.

DESENVOLVIMENTO:
Explique o contexto da gameplay, destaque o momento mais tenso e conecte com o cenário atual do jogo.

CLÍMAX:
O momento decisivo acontece aqui, quando tudo parece perdido, mas o resultado surpreende completamente.

ENCERRAMENTO / CTA:
Se curtiu, deixa o like, se inscreve e comenta qual parte mais te impressionou.
"""

# =========================
# INTERFACE HTML (INLINE)
# =========================
def render_page(content):
    return f"""
<!DOCTYPE html>
<html lang="pt-br">
<head>
<meta charset="UTF-8">
<title>CS2 ScriptLab</title>
<style>
body {{
    background:#0f1115;
    color:#f5f5f5;
    font-family:Arial;
    margin:0;
}}
header {{
    background:#ff6a00;
    padding:20px;
    text-align:center;
}}
.container {{
    padding:30px;
    max-width:900px;
    margin:auto;
}}
input, select, button {{
    width:100%;
    padding:10px;
    margin-top:10px;
    background:#1b1f26;
    color:white;
    border:1px solid #ff6a00;
}}
button {{
    background:#ff6a00;
    font-weight:bold;
    cursor:pointer;
}}
.box {{
    background:#1b1f26;
    padding:15px;
    margin-top:20px;
    border-left:4px solid #ff6a00;
}}
footer {{
    background:#0a0c10;
    padding:15px;
    text-align:center;
    color:#aaa;
}}
a {{ color:#ff6a00; text-decoration:none; }}
</style>
</head>
<body>
<header>
<h1>CS2 ScriptLab</h1>
<p>Roteiros, tendências e inteligência criativa para criadores de CS2</p>
</header>
<div class="container">
{content}
</div>
<footer>
Plano YOUTUBER — R$ 69,90/mês | Acesso total
</footer>
</body>
</html>
"""

# =========================
# ROTAS
# =========================
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    if not request.session.get("user"):
        return RedirectResponse("/login")

    trends = "".join(f"<li>{t}</li>" for t in tendencias_cs2())
    news = "".join(f"<li>{n}</li>" for n in noticias_cs2())

    return render_page(f"""
<form method="post" action="/gerar">
<select name="tipo"><option>Gameplay</option><option>Skins</option></select>
<select name="plataforma"><option>YouTube</option><option>Shorts</option></select>
<select name="tom"><option>Hype</option><option>Informativo</option></select>
<input name="tema" placeholder="AK-47 | Fire Serpent">
<button type="submit">Gerar Roteiro</button>
</form>

<div class="box">
<h3>🔥 Em Alta</h3>
<ul>{trends}</ul>
</div>

<div class="box">
<h3>📰 Notícias CS2</h3>
<ul>{news}</ul>
</div>

<a href="/logout">Sair</a>
""")

@app.post("/gerar", response_class=HTMLResponse)
def gerar(request: Request, tipo:str=Form(...), plataforma:str=Form(...), tom:str=Form(...), tema:str=Form(...)):
    roteiro = gerar_roteiro(tipo, plataforma, tom, tema)
    return render_page(f"<div class='box'><pre>{roteiro}</pre></div><a href='/'>Voltar</a>")

@app.get("/login", response_class=HTMLResponse)
def login():
    return render_page("""
<form method="post">
<input name="email" placeholder="Email">
<input name="password" type="password" placeholder="Senha">
<button>Entrar</button>
</form>
<a href="/register">Criar conta</a>
""")

@app.post("/login")
def login_post(request: Request, email:str=Form(...), password:str=Form(...)):
    user = get_user(email)
    if user and verify_password(password, user[2]):
        request.session["user"] = email
        return RedirectResponse("/", status_code=302)
    return RedirectResponse("/login", status_code=302)

@app.get("/register", response_class=HTMLResponse)
def register():
    return render_page("""
<form method="post">
<input name="email" placeholder="Email">
<input name="password" type="password" placeholder="Senha">
<button>Criar conta</button>
</form>
""")

@app.post("/register")
def register_post(email:str=Form(...), password:str=Form(...)):
    cursor.execute(
        "INSERT INTO users (email,password,plan) VALUES (?,?,?)",
        (email, hash_password(password), "YOUTUBER")
    )
    conn.commit()
    return RedirectResponse("/login", status_code=302)

@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=302)
