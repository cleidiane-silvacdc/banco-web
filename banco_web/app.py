from flask import Flask, render_template, request, redirect, session
import sqlite3
import random

app = Flask(__name__)
app.secret_key = "banco"

# ================= DATABASE =================
def conectar():
    return sqlite3.connect("banco.db")

# ================= CRIAR TABELA =================
def criar_tabela():

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS clientes(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        nome TEXT,
        cpf TEXT,
        idade INTEGER,
        renda REAL,

        agencia TEXT,
        conta TEXT,

        saldo REAL,

        usuario TEXT,
        senha TEXT,

        score INTEGER,
        inadimplente INTEGER,

        cartao INTEGER,
        limite_cartao REAL,

        cheque_especial REAL
    )
    """)

    conn.commit()
    conn.close()


# CHAMAR FUNÇÃO
criar_tabela()
# ================= GERAR CONTA =================
def gerar_agencia():
    return "0001"

def gerar_conta():
    numero = random.randint(10000, 99999)
    digito = random.randint(0, 9)

    return f"{numero}-{digito}"

# ================= LOGIN =================
@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        usuario = request.form["usuario"]
        senha = request.form["senha"]

        conn = conectar()
        cursor = conn.cursor()

        cursor.execute("""
        SELECT * FROM clientes
        WHERE usuario=? AND senha=?
        """, (usuario, senha))

        cliente = cursor.fetchone()

        conn.close()

        if cliente:
            session["usuario"] = usuario
            return redirect("/dashboard")

    return render_template("login.html")

# ================= CADASTRO =================
@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():

    if request.method == "POST":

        nome = request.form["nome"]
        cpf = request.form["cpf"]
        idade = request.form["idade"]
        renda = request.form["renda"]
        usuario = request.form["usuario"]
        senha = request.form["senha"]

        conn = conectar()
        cursor = conn.cursor()

        cursor.execute("""
INSERT INTO clientes
(
    nome,
    cpf,
    idade,
    renda,
    agencia,
    conta,
    saldo,
    usuario,
    senha,
    score,
    inadimplente,
    cartao,
    limite_cartao,
    cheque_especial
)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", (

    nome,
    cpf,
    idade,
    renda,

    gerar_agencia(),
    gerar_conta(),

    0,

    usuario,
    senha,

    700,
    0,

    0,
    0,

    0
))

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("cadastro.html")

# ================= DASHBOARD =================
@app.route("/dashboard")
def dashboard():

    usuario = session.get("usuario")

    if not usuario:
        return redirect("/")

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM clientes
    WHERE usuario=?
    """, (usuario,))

    cliente = cursor.fetchone()

    conn.close()

    return render_template("dashboard.html", cliente=cliente)

# ================= FUNÇÕES AUXILIARES =================
# ================= EMPRESTIMO =================
@app.route("/emprestimo", methods=["POST"])
def emprestimo():

    usuario = session.get("usuario")

    if not usuario:
        return redirect("/")

    valor = float(request.form["valor"])

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT renda, inadimplente
    FROM clientes
    WHERE usuario=?
    """, (usuario,))

    cliente = cursor.fetchone()

    renda = cliente[0]
    inadimplente = cliente[1]

    if inadimplente == 1:
        return "Cliente inadimplente"

    if valor > renda * 5:
        return "Empréstimo negado"

    cursor.execute("""
    UPDATE clientes
    SET saldo = saldo + ?
    WHERE usuario=?
    """, (valor, usuario))

    conn.commit()
    conn.close()

    return redirect("/dashboard")

# ================= INADIMPLENCIA =================
@app.route("/inadimplencia")
def inadimplencia():

    usuario = session.get("usuario")

    if not usuario:
        return redirect("/")

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE clientes
    SET inadimplente = 1
    WHERE usuario=?
    """, (usuario,))

    conn.commit()
    conn.close()

    return redirect("/dashboard")

# ================= NEGOCIAR DIVIDA =================

@app.route("/negociar")
def negociar():

    usuario = session.get("usuario")

    if not usuario:
        return redirect("/")

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE clientes
    SET inadimplente = 0
    WHERE usuario=?
    """, (usuario,))

    conn.commit()
    conn.close()

    return redirect("/dashboard")

# ================= CARTAO DE CREDITO =================
@app.route("/cartao")
def cartao():

    usuario = session.get("usuario")

    if not usuario:
        return redirect("/")

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT renda, score
    FROM clientes
    WHERE usuario=?
    """, (usuario,))

    cliente = cursor.fetchone()

    renda = cliente[0]
    score = cliente[1]

    if renda >= 2000 and score >= 700:

        limite = renda * 0.5

        cursor.execute("""
        UPDATE clientes
        SET cartao = 1,
            limite_cartao = ?
        WHERE usuario=?
        """, (limite, usuario))

        conn.commit()

    conn.close()

    return redirect("/dashboard")


# ================= EXECUTAR =================
app.run(debug=True)