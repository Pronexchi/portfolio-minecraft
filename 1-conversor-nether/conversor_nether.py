"""
CONVERSOR DE COORDENADAS DO MINECRAFT
=====================================
Problema: você achou uma fortaleza no Nether e quer saber onde
construir o portal no Overworld para chegar perto dela.

Regra do jogo: 1 bloco no Nether = 8 blocos no Overworld.
Por isso o Nether é um "atalho" para viajar longe!
"""


def overworld_para_nether(x, z):
    # Dividimos por 8 (// ignora a parte quebrada do número)
    return x // 8, z // 8


def nether_para_overworld(x, z):
    # Multiplicamos por 8
    return x * 8, z * 8


def pedir_numero(pergunta):
    # Fica perguntando até a pessoa digitar um número de verdade
    while True:
        try:
            return int(input(pergunta))
        except ValueError:
            print("Opa! Digite só números inteiros (ex: 120 ou -45).")


def main():
    print("=== Conversor de Coordenadas do Minecraft ===")
    print("1 - Overworld -> Nether")
    print("2 - Nether -> Overworld")
    print("0 - Sair")

    while True:
        escolha = input("\nO que você quer fazer? (1, 2 ou 0): ")

        if escolha == "0":
            print("Até a próxima, minerador!")
            break

        if escolha not in ("1", "2"):
            print("Escolha 1, 2 ou 0.")
            continue

        x = pedir_numero("Digite o X: ")
        z = pedir_numero("Digite o Z: ")

        if escolha == "1":
            novo_x, novo_z = overworld_para_nether(x, z)
            print(f"No Nether, vá para X={novo_x} e Z={novo_z}")
        else:
            novo_x, novo_z = nether_para_overworld(x, z)
            print(f"No Overworld, vá para X={novo_x} e Z={novo_z}")


# Só roda o programa se o arquivo for executado diretamente
if __name__ == "__main__":
    main()
