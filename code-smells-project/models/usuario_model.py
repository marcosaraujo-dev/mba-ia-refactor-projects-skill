"""Acesso a dados de usuários. A senha (hash) nunca sai deste módulo, exceto em buscar_credenciais_por_email."""

CAMPOS_PUBLICOS = ("id", "nome", "email", "tipo", "criado_em")


def _para_dict(linha):
    return {campo: linha[campo] for campo in CAMPOS_PUBLICOS}


def listar(db):
    return [_para_dict(l) for l in db.execute("SELECT * FROM usuarios").fetchall()]


def buscar_por_id(db, usuario_id):
    linha = db.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    return _para_dict(linha) if linha else None


def existe(db, usuario_id):
    return db.execute("SELECT 1 FROM usuarios WHERE id = ?", (usuario_id,)).fetchone() is not None


def buscar_credenciais_por_email(db, email):
    """Contas com o e-mail informado, incluindo o hash, para verificação de login."""
    return db.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchall()


def criar(db, nome, email, senha_hash, tipo):
    cursor = db.execute(
        "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
        (nome, email, senha_hash, tipo),
    )
    return cursor.lastrowid
