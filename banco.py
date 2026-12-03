"""Camada de acesso ao banco de dados.

Concentra todo o SQL aqui. O menu (app.py) so chama estas funcoes, sem
saber como os dados sao guardados.
"""

import sqlite3
from pathlib import Path

ARQUIVO_BANCO = Path(__file__).parent / "contatos.db"
ARQUIVO_SCHEMA = Path(__file__).parent / "schema.sql"


def conectar(caminho=ARQUIVO_BANCO):
    """Abre a conexao e garante que as tabelas existem."""
    conexao = sqlite3.connect(caminho)

    # Sem isto o SQLite ignora as chaves estrangeiras (padrao historico dele).
    conexao.execute("PRAGMA foreign_keys = ON")

    # Permite acessar as colunas pelo nome: linha["nome"].
    conexao.row_factory = sqlite3.Row

    conexao.executescript(ARQUIVO_SCHEMA.read_text(encoding="utf-8"))
    return conexao


# --------------------------------------------------------------------------
# Incluir
# --------------------------------------------------------------------------

def incluir_contato(conexao, nome, email=None):
    """Insere um contato e devolve o id gerado pelo banco."""
    cursor = conexao.execute(
        "INSERT INTO contatos (nome, email) VALUES (?, ?)",
        (nome, email),
    )
    conexao.commit()
    return cursor.lastrowid


def incluir_telefone(conexao, contato_id, numero, tipo="celular"):
    """Insere um telefone ligado a um contato existente."""
    cursor = conexao.execute(
        "INSERT INTO telefones (contato_id, numero, tipo) VALUES (?, ?, ?)",
        (contato_id, numero, tipo),
    )
    conexao.commit()
    return cursor.lastrowid


# --------------------------------------------------------------------------
# Consultar
# --------------------------------------------------------------------------

def listar_contatos(conexao):
    """Lista os contatos com a quantidade de telefones de cada um.

    LEFT JOIN para que contatos sem telefone tambem apareçam (com zero).
    """
    return conexao.execute(
        """
        SELECT  c.id,
                c.nome,
                c.email,
                COUNT(t.id) AS qtd_telefones
        FROM        contatos c
        LEFT JOIN   telefones t ON t.contato_id = c.id
        GROUP BY    c.id
        ORDER BY    c.nome
        """
    ).fetchall()


def buscar_por_nome(conexao, termo):
    """Busca contatos cujo nome contenha o termo, sem diferenciar maiuscula."""
    return conexao.execute(
        "SELECT * FROM contatos WHERE nome LIKE ? ORDER BY nome",
        (f"%{termo}%",),
    ).fetchall()


def obter_contato(conexao, contato_id):
    """Devolve um contato pelo id, ou None se nao existir."""
    return conexao.execute(
        "SELECT * FROM contatos WHERE id = ?", (contato_id,)
    ).fetchone()


def telefones_do_contato(conexao, contato_id):
    return conexao.execute(
        "SELECT * FROM telefones WHERE contato_id = ? ORDER BY id",
        (contato_id,),
    ).fetchall()


# --------------------------------------------------------------------------
# Alterar e remover
# --------------------------------------------------------------------------

def alterar_contato(conexao, contato_id, nome, email):
    """Atualiza um contato. Devolve True se algum registro foi alterado."""
    cursor = conexao.execute(
        "UPDATE contatos SET nome = ?, email = ? WHERE id = ?",
        (nome, email, contato_id),
    )
    conexao.commit()
    return cursor.rowcount > 0


def remover_contato(conexao, contato_id):
    """Remove o contato. Os telefones saem junto, pelo ON DELETE CASCADE."""
    cursor = conexao.execute("DELETE FROM contatos WHERE id = ?", (contato_id,))
    conexao.commit()
    return cursor.rowcount > 0


def remover_telefone(conexao, telefone_id):
    cursor = conexao.execute("DELETE FROM telefones WHERE id = ?", (telefone_id,))
    conexao.commit()
    return cursor.rowcount > 0
