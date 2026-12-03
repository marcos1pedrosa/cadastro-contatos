"""Menu interativo do cadastro de contatos.

Mesma ideia dos programas em C: um menu em laco, cada opcao chama uma
funcao. A diferenca e que aqui os dados ficam salvos no banco e continuam
la na proxima vez que o programa abrir.
"""

import banco


def ler_inteiro(mensagem):
    """Le um numero inteiro, repetindo ate o usuario digitar algo valido."""
    while True:
        texto = input(mensagem).strip()
        if texto.isdigit():
            return int(texto)
        print("Valor invalido. Digite um numero.")


def mostrar_contato(conexao, contato):
    print(f"\n[{contato['id']}] {contato['nome']}")
    print(f"  E-mail: {contato['email'] or '(nao informado)'}")
    print(f"  Cadastrado em: {contato['criado_em']}")

    telefones = banco.telefones_do_contato(conexao, contato["id"])
    if telefones:
        print("  Telefones:")
        for tel in telefones:
            print(f"    [{tel['id']}] {tel['numero']} ({tel['tipo']})")
    else:
        print("  Telefones: nenhum cadastrado")


def opcao_incluir(conexao):
    nome = input("Nome: ").strip()
    if not nome:
        print("O nome nao pode ficar vazio.")
        return

    email = input("E-mail (Enter para pular): ").strip() or None
    contato_id = banco.incluir_contato(conexao, nome, email)
    print(f"Contato cadastrado com o id {contato_id}.")

    # Um contato pode ter varios telefones, entao perguntamos em laco.
    while True:
        numero = input("Telefone (Enter para encerrar): ").strip()
        if not numero:
            break
        tipo = input("  Tipo [celular/fixo/trabalho]: ").strip() or "celular"
        banco.incluir_telefone(conexao, contato_id, numero, tipo)
        print("  Telefone adicionado.")


def opcao_listar(conexao):
    contatos = banco.listar_contatos(conexao)
    if not contatos:
        print("Nenhum contato cadastrado.")
        return

    print(f"\n{'ID':<5}{'NOME':<28}{'E-MAIL':<30}{'TELEFONES':>10}")
    print("-" * 73)
    for c in contatos:
        email = c["email"] or "-"
        print(f"{c['id']:<5}{c['nome']:<28}{email:<30}{c['qtd_telefones']:>10}")
    print(f"\nTotal: {len(contatos)} contato(s).")


def opcao_consultar(conexao):
    termo = input("Buscar por nome: ").strip()
    encontrados = banco.buscar_por_nome(conexao, termo)
    if not encontrados:
        print("Nenhum contato encontrado.")
        return
    for contato in encontrados:
        mostrar_contato(conexao, contato)


def opcao_alterar(conexao):
    contato_id = ler_inteiro("Id do contato a alterar: ")
    contato = banco.obter_contato(conexao, contato_id)
    if contato is None:
        print("Contato nao encontrado.")
        return

    mostrar_contato(conexao, contato)
    print("\nEnter mantem o valor atual.")
    nome = input(f"Novo nome [{contato['nome']}]: ").strip() or contato["nome"]
    email = input(f"Novo e-mail [{contato['email'] or '-'}]: ").strip() or contato["email"]

    banco.alterar_contato(conexao, contato_id, nome, email)
    print("Contato atualizado.")


def opcao_remover(conexao):
    contato_id = ler_inteiro("Id do contato a remover: ")
    contato = banco.obter_contato(conexao, contato_id)
    if contato is None:
        print("Contato nao encontrado.")
        return

    mostrar_contato(conexao, contato)
    confirmacao = input("\nConfirma a remocao? (s/n): ").strip().lower()
    if confirmacao == "s":
        banco.remover_contato(conexao, contato_id)
        print("Contato removido (os telefones sairam junto).")
    else:
        print("Remocao cancelada.")


def main():
    conexao = banco.conectar()
    opcoes = {
        1: opcao_incluir,
        2: opcao_listar,
        3: opcao_consultar,
        4: opcao_alterar,
        5: opcao_remover,
    }

    try:
        while True:
            print("\n===== CADASTRO DE CONTATOS =====")
            print("1 - Incluir")
            print("2 - Listar")
            print("3 - Consultar")
            print("4 - Alterar")
            print("5 - Remover")
            print("0 - Sair")

            try:
                opcao = ler_inteiro("Opcao: ")
            except EOFError:
                break

            if opcao == 0:
                print("Saindo...")
                break

            acao = opcoes.get(opcao)
            if acao is None:
                print("Opcao invalida.")
            else:
                acao(conexao)
    finally:
        conexao.close()


if __name__ == "__main__":
    main()
