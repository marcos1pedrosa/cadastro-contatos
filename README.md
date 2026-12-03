# Cadastro de Contatos — Python + SQLite

Sistema de cadastro de contatos com persistência em banco de dados relacional.
Os dados continuam salvos depois que o programa fecha.

Sem dependências externas: usa apenas a biblioteca padrão do Python (`sqlite3`).

```bash
python3 app.py       # executa o sistema
python3 testes.py    # executa os testes
```

---

## Modelo de dados

Duas tabelas relacionadas — um contato pode ter vários telefones (1:N):

```
contatos                      telefones
--------                      ---------
id         INTEGER PK   <──┐  id          INTEGER PK
nome       TEXT            └─ contato_id  INTEGER FK
email      TEXT               numero      TEXT
criado_em  TEXT               tipo        TEXT
```

A chave estrangeira usa `ON DELETE CASCADE`: ao remover um contato, o próprio banco
apaga os telefones dele, garantindo que não sobrem registros órfãos.

O esquema completo está em [`schema.sql`](schema.sql).

## Funcionalidades

| Operação | SQL envolvido |
|---|---|
| Incluir contato e telefones | `INSERT` em duas tabelas, reaproveitando o id gerado |
| Listar | `LEFT JOIN` + `GROUP BY` para contar os telefones de cada contato |
| Consultar | `SELECT ... WHERE nome LIKE ?`, busca parcial sem diferenciar maiúsculas |
| Alterar | `UPDATE`, com `rowcount` para saber se o registro existia |
| Remover | `DELETE`, com remoção em cascata dos telefones |

A listagem usa `LEFT JOIN` em vez de `JOIN` para que contatos ainda sem telefone
também apareçam, com contagem zero.

## Organização

```
app.py       menu interativo
banco.py     acesso ao banco — todo o SQL fica aqui
schema.sql   definição das tabelas
testes.py    testes automatizados
```

A separação entre `app.py` e `banco.py` isola a interface do acesso a dados: o menu
não sabe como as informações são armazenadas, e os testes exercitam o banco sem
precisar simular digitação do usuário.

## Segurança

Todas as consultas são parametrizadas (`?`), nunca montadas por concatenação de
strings — o que previne SQL injection. Há um teste cobrindo isso, com um nome
contendo aspas e um `DROP TABLE`.

## Testes

9 testes cobrindo CRUD, o relacionamento entre as tabelas, a remoção em cascata,
a persistência após reabrir o banco e a proteção contra SQL injection.

```
Ran 9 tests in 0.017s

OK
```

Os testes rodam em um banco em memória (`:memory:`), sem afetar os dados reais.

---

**Marcos Paulo Pedrosa da Silva**
Análise e Desenvolvimento de Sistemas — UVA
