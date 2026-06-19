
# auth.py

import bcrypt
import pandas as pd
from sqlalchemy import text

from database import engine


def autenticar(usuario, senha):
    """
    Retorna True se o usuário e a senha estiverem corretos.
    Caso contrário, retorna False.
    """

    query = text("""
        SELECT usuario, senha_hash
        FROM usuarios
        WHERE usuario = :usuario
    """)

    with engine.connect() as conn:
        df = pd.read_sql(
            query,
            conn,
            params={"usuario": usuario}
        )

    if df.empty:
        return False

    senha_hash = df.iloc[0]["senha_hash"]

    return bcrypt.checkpw(
        senha.encode("utf-8"),
        senha_hash.encode("utf-8")
    )


def obter_usuario(usuario):
    """
    Retorna os dados do usuário.
    """

    query = text("""
        SELECT id,
               usuario,
               nome
        FROM usuarios
        WHERE usuario = :usuario
    """)

    with engine.connect() as conn:
        df = pd.read_sql(
            query,
            conn,
            params={"usuario": usuario}
        )

    if df.empty:
        return None

    return df.iloc[0].to_dict()


def usuario_existe(usuario):
    """
    Verifica se o usuário já existe.
    """

    query = text("""
        SELECT 1
        FROM usuarios
        WHERE usuario = :usuario
    """)

    with engine.connect() as conn:
        result = conn.execute(
            query,
            {"usuario": usuario}
        ).fetchone()

    return result is not None

