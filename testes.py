"""Testes do cadastro de contatos.

Rodam num banco temporario em memoria, entao nao sujam o contatos.db.

    python3 testes.py
"""

import unittest

import banco


class TesteCadastro(unittest.TestCase):

    def setUp(self):
        # ":memory:" cria um banco que vive so durante o teste.
        self.conexao = banco.conectar(":memory:")

    def tearDown(self):
        self.conexao.close()

    def test_incluir_e_buscar(self):
        banco.incluir_contato(self.conexao, "Ana Souza", "ana@exemplo.com")
        encontrados = banco.buscar_por_nome(self.conexao, "ana")

        self.assertEqual(len(encontrados), 1)
        self.assertEqual(encontrados[0]["email"], "ana@exemplo.com")

    def test_busca_ignora_maiuscula(self):
        banco.incluir_contato(self.conexao, "Bruno Lima")
        self.assertEqual(len(banco.buscar_por_nome(self.conexao, "LIMA")), 1)

    def test_contato_com_varios_telefones(self):
        contato_id = banco.incluir_contato(self.conexao, "Carla Dias")
        banco.incluir_telefone(self.conexao, contato_id, "21 99999-0001", "celular")
        banco.incluir_telefone(self.conexao, contato_id, "21 2222-0002", "fixo")

        telefones = banco.telefones_do_contato(self.conexao, contato_id)
        self.assertEqual(len(telefones), 2)

    def test_listagem_conta_telefones(self):
        com_tel = banco.incluir_contato(self.conexao, "Com Telefone")
        banco.incluir_telefone(self.conexao, com_tel, "21 99999-0003")
        banco.incluir_contato(self.conexao, "Sem Telefone")

        por_nome = {c["nome"]: c["qtd_telefones"] for c in banco.listar_contatos(self.conexao)}

        self.assertEqual(por_nome["Com Telefone"], 1)
        # O LEFT JOIN precisa trazer quem nao tem telefone, com zero.
        self.assertEqual(por_nome["Sem Telefone"], 0)

    def test_alterar(self):
        contato_id = banco.incluir_contato(self.conexao, "Nome Antigo", "antigo@ex.com")
        alterou = banco.alterar_contato(self.conexao, contato_id, "Nome Novo", "novo@ex.com")

        self.assertTrue(alterou)
        self.assertEqual(banco.obter_contato(self.conexao, contato_id)["nome"], "Nome Novo")

    def test_alterar_inexistente_devolve_false(self):
        self.assertFalse(banco.alterar_contato(self.conexao, 999, "X", "x@ex.com"))

    def test_remover_contato_apaga_telefones(self):
        """O ON DELETE CASCADE nao pode deixar telefone orfao."""
        contato_id = banco.incluir_contato(self.conexao, "Para Remover")
        banco.incluir_telefone(self.conexao, contato_id, "21 99999-0004")

        banco.remover_contato(self.conexao, contato_id)

        self.assertIsNone(banco.obter_contato(self.conexao, contato_id))
        self.assertEqual(len(banco.telefones_do_contato(self.conexao, contato_id)), 0)

    def test_dados_persistem_no_arquivo(self):
        """Reabrir o banco tem que trazer os dados de volta."""
        import tempfile, os

        caminho = os.path.join(tempfile.mkdtemp(), "teste.db")

        primeira = banco.conectar(caminho)
        banco.incluir_contato(primeira, "Persistente")
        primeira.close()

        segunda = banco.conectar(caminho)
        self.assertEqual(len(banco.buscar_por_nome(segunda, "Persistente")), 1)
        segunda.close()

    def test_nome_com_aspas_nao_quebra_a_consulta(self):
        """Consultas parametrizadas evitam SQL injection."""
        banco.incluir_contato(self.conexao, "O'Brien; DROP TABLE contatos;--")

        # Se o SQL fosse montado por concatenacao, isto quebraria a tabela.
        self.assertEqual(len(banco.listar_contatos(self.conexao)), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
