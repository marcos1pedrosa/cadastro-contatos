-- Esquema do banco de dados do cadastro de contatos.
-- Duas tabelas relacionadas: um contato pode ter varios telefones (1:N).

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS contatos (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    nome       TEXT NOT NULL,
    email      TEXT,
    criado_em  TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS telefones (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    contato_id  INTEGER NOT NULL,
    numero      TEXT NOT NULL,
    tipo        TEXT NOT NULL DEFAULT 'celular',

    -- Chave estrangeira: liga o telefone ao seu contato.
    -- ON DELETE CASCADE faz o banco apagar os telefones junto com o contato,
    -- evitando registros orfaos.
    FOREIGN KEY (contato_id) REFERENCES contatos(id) ON DELETE CASCADE
);

-- Indice para acelerar a busca dos telefones de um contato.
CREATE INDEX IF NOT EXISTS idx_telefones_contato ON telefones(contato_id);
