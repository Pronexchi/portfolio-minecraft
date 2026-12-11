# Fuja do Creeper

## O que é?
Um jogo em Python (PyGame): você é o Steve, coleta diamantes e foge dos Creepers que perseguem você!

## Como jogar
1. Instale o Python e rode `pip install pygame`
2. Rode: `python fuja_do_creeper.py`
3. Mova com as **setas** ou **W A S D**. Perdeu? Aperte **ESPAÇO**.

## Regras
- Você tem **3 vidas** (os corações). Cada Creeper que encosta tira 1.
- A cada **5 diamantes** chega mais um Creeper (até 4).
- Depois de levar dano, o Steve pisca e fica protegido por 2 segundos.

## Como funciona (explicado fácil)
O jogo repete 60 vezes por segundo estas 3 coisas (isso é o **laço do jogo**):
1. **Olhar** o que o jogador apertou
2. **Mexer** os personagens e ver se esbarraram (colisão)
3. **Desenhar** tudo na tela

O Creeper descobre onde o Steve está e dá um passinho nessa direção, a cada instante. Por isso ele nunca desiste!

## Desafios para você mudar (no começo do arquivo!)
- Deixe o Creeper mais rápido: `VELOCIDADE_CREEPER`
- Dê mais vidas ao Steve: `VIDAS`
- Chame mais Creepers mais cedo: `DIAMANTES_PARA_NOVO_CREEPER`
- Mude as cores do Steve ou do Creeper

## Versão completa
O arquivo `fuja_do_creeper_completo.py` é a versão 2.0, com menu, pausa, itens (poção, maçã, espada), teleporte com o mouse, níveis e recorde. Boa para quem já dominou a versão simples!
