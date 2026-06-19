import bcrypt
from sqlalchemy import text

from database import engine

# Dados do administrador
usuario = "admin"
senha = "admin123"
nome = "Administrador"

# Gera o hash da senha
senha_hash = bcrypt.hashpw(
    senha.encode("utf-8"),
    bcrypt.gensalt()
).decode("utf-8")

# Insere o usuário caso ele ainda não exista
with engine.begin() as conn:

    conn.execute(

        text(
            """
            INSERT INTO usuarios
            (
                usuario,
                senha_hash,
                nome
            )

            VALUES
            (
                :usuario,
                :senha_hash,
                :nome
            )

            ON CONFLICT (usuario)
            DO NOTHING
            """
        ),

        {
            "usuario": usuario,
            "senha_hash": senha_hash,
            "nome": nome
        }

    )

print("Usuário administrador criado (ou já existente).")
print(f"Usuário: {usuario}")
print(f"Senha: {senha}")