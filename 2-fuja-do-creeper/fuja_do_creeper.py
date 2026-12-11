"""
FUJA DO CREEPER
===============
Colete diamantes e não deixe os Creepers te pegarem!

Controles: setas do teclado (ou W A S D).
Depois de perder, aperte ESPAÇO para jogar de novo.

Para rodar:  pip install pygame   e depois   python fuja_do_creeper.py
"""
import math
import random

import pygame

# ---------- CONFIGURAÇÕES (mude aqui e veja o que acontece!) ----------
LARGURA, ALTURA = 640, 480
TAMANHO = 32                    # tamanho de cada "bloco"
FPS = 60
VELOCIDADE_STEVE = 4
VELOCIDADE_CREEPER = 1.6        # o Creeper é mais lento, mas não desiste!
VIDAS = 3
DIAMANTES_PARA_NOVO_CREEPER = 5

# Cores (vermelho, verde, azul)
GRAMA_1 = (88, 150, 60)
GRAMA_2 = (80, 140, 54)
BRANCO = (255, 255, 255)
PRETO = (20, 20, 20)
PELE = (200, 150, 110)
CABELO = (80, 50, 30)
VERDE = (60, 170, 50)
VERDE_ESCURO = (35, 110, 30)
CIANO = (80, 230, 230)
CIANO_ESCURO = (30, 150, 170)
VERMELHO = (220, 40, 40)
CINZA = (70, 70, 70)


# ---------- FUNÇÕES DE DESENHO ----------
def criar_fundo():
    # Grama quadriculada, como os blocos do Minecraft (desenhada uma vez só)
    fundo = pygame.Surface((LARGURA, ALTURA))
    for linha in range(ALTURA // TAMANHO):
        for coluna in range(LARGURA // TAMANHO):
            cor = GRAMA_1 if (linha + coluna) % 2 == 0 else GRAMA_2
            pygame.draw.rect(fundo, cor,
                             (coluna * TAMANHO, linha * TAMANHO, TAMANHO, TAMANHO))
    return fundo


def desenhar_steve(tela, r):
    pygame.draw.rect(tela, PELE, r)
    pygame.draw.rect(tela, CABELO, (r.x, r.y, r.w, 10))                # cabelo
    pygame.draw.rect(tela, (60, 70, 170), (r.x + 7, r.y + 13, 6, 6))   # olho
    pygame.draw.rect(tela, (60, 70, 170), (r.x + 19, r.y + 13, 6, 6))  # olho
    pygame.draw.rect(tela, (110, 60, 40), (r.x + 10, r.y + 25, 12, 3)) # boca


def desenhar_creeper(tela, r):
    pygame.draw.rect(tela, VERDE, r)
    pygame.draw.rect(tela, PRETO, (r.x + 6, r.y + 8, 7, 7))     # olho
    pygame.draw.rect(tela, PRETO, (r.x + 19, r.y + 8, 7, 7))    # olho
    pygame.draw.rect(tela, PRETO, (r.x + 12, r.y + 15, 8, 6))   # nariz
    pygame.draw.rect(tela, PRETO, (r.x + 8, r.y + 21, 6, 8))    # boca
    pygame.draw.rect(tela, PRETO, (r.x + 18, r.y + 21, 6, 8))   # boca
    pygame.draw.rect(tela, VERDE_ESCURO, r, 2)


def desenhar_diamante(tela, r):
    cx, cy = r.center
    pontos = [(cx, cy - 15), (cx + 13, cy), (cx, cy + 15), (cx - 13, cy)]
    pygame.draw.polygon(tela, CIANO, pontos)
    pygame.draw.polygon(tela, CIANO_ESCURO, pontos, 3)


def desenhar_coracao(tela, x, y, cheio):
    cor = VERMELHO if cheio else CINZA
    pygame.draw.circle(tela, cor, (x + 6, y + 6), 6)
    pygame.draw.circle(tela, cor, (x + 16, y + 6), 6)
    pygame.draw.polygon(tela, cor, [(x, y + 8), (x + 22, y + 8), (x + 11, y + 22)])


def escrever(tela, fonte, texto, x, y, centro=False):
    sombra = fonte.render(texto, True, PRETO)
    imagem = fonte.render(texto, True, BRANCO)
    if centro:
        x = x - imagem.get_width() // 2
    tela.blit(sombra, (x + 2, y + 2))
    tela.blit(imagem, (x, y))


# ---------- FUNÇÕES DO JOGO ----------
def posicao_aleatoria():
    # Sorteia um lugar na tela (a partir de y=40 para não ficar embaixo dos corações)
    x = random.randint(0, LARGURA - TAMANHO)
    y = random.randint(40, ALTURA - TAMANHO)
    return pygame.Rect(x, y, TAMANHO, TAMANHO)


def novo_creeper(steve):
    # O Creeper nasce em um canto da tela, sempre longe do Steve
    cantos = [(0, 0), (LARGURA - TAMANHO, 0),
              (0, ALTURA - TAMANHO), (LARGURA - TAMANHO, ALTURA - TAMANHO)]
    while True:
        x, y = random.choice(cantos)
        if math.hypot(x - steve.x, y - steve.y) > 200:
            return [float(x), float(y)]      # guardamos com vírgula para andar suave


def mover_steve(steve, teclas):
    if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
        steve.x -= VELOCIDADE_STEVE
    if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
        steve.x += VELOCIDADE_STEVE
    if teclas[pygame.K_UP] or teclas[pygame.K_w]:
        steve.y -= VELOCIDADE_STEVE
    if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
        steve.y += VELOCIDADE_STEVE
    steve.clamp_ip(pygame.Rect(0, 0, LARGURA, ALTURA))   # não deixa sair da tela


def mover_creeper(creeper, steve):
    # Calcula a direção até o Steve e anda um passinho nela.
    # (math.hypot mede a distância em linha reta, como o Teorema de Pitágoras)
    dx = steve.centerx - (creeper[0] + TAMANHO / 2)
    dy = steve.centery - (creeper[1] + TAMANHO / 2)
    distancia = math.hypot(dx, dy)
    if distancia > 0:
        creeper[0] += dx / distancia * VELOCIDADE_CREEPER
        creeper[1] += dy / distancia * VELOCIDADE_CREEPER


def novo_jogo():
    steve = pygame.Rect(LARGURA // 2, ALTURA // 2, TAMANHO, TAMANHO)
    return {
        "steve": steve,
        "creepers": [novo_creeper(steve)],
        "diamante": posicao_aleatoria(),
        "pontos": 0,
        "vidas": VIDAS,
        "protegido": 0,       # quadros em que o Steve fica protegido após levar dano
    }


def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Fuja do Creeper")
    relogio = pygame.time.Clock()
    fonte = pygame.font.SysFont(None, 32)
    fonte_grande = pygame.font.SysFont(None, 56)
    fundo = criar_fundo()

    jogo = novo_jogo()
    game_over = False
    rodando = True

    while rodando:
        # 1) Eventos: fechou a janela? apertou espaço?
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            if evento.type == pygame.KEYDOWN and game_over:
                if evento.key == pygame.K_SPACE:
                    jogo = novo_jogo()
                    game_over = False

        # 2) Lógica: mexe os personagens e vê quem esbarrou em quem
        if not game_over:
            steve = jogo["steve"]
            mover_steve(steve, pygame.key.get_pressed())

            for creeper in jogo["creepers"]:
                mover_creeper(creeper, steve)

            # Pegou o diamante?
            if steve.colliderect(jogo["diamante"]):
                jogo["pontos"] += 1
                jogo["diamante"] = posicao_aleatoria()
                # A cada 5 diamantes, chega mais um Creeper
                if jogo["pontos"] % DIAMANTES_PARA_NOVO_CREEPER == 0:
                    if len(jogo["creepers"]) < 4:
                        jogo["creepers"].append(novo_creeper(steve))

            # Um Creeper te pegou?
            if jogo["protegido"] > 0:
                jogo["protegido"] -= 1
            else:
                for i, creeper in enumerate(jogo["creepers"]):
                    area = pygame.Rect(int(creeper[0]), int(creeper[1]), TAMANHO, TAMANHO)
                    if steve.colliderect(area):
                        jogo["vidas"] -= 1
                        jogo["protegido"] = 2 * FPS               # 2 segundos de proteção
                        jogo["creepers"][i] = novo_creeper(steve) # o Creeper "explode" e renasce longe
                        break
                if jogo["vidas"] <= 0:
                    game_over = True

        # 3) Desenho: pinta tudo na tela
        tela.blit(fundo, (0, 0))
        desenhar_diamante(tela, jogo["diamante"])
        for creeper in jogo["creepers"]:
            desenhar_creeper(tela, pygame.Rect(int(creeper[0]), int(creeper[1]), TAMANHO, TAMANHO))
        # Enquanto está protegido, o Steve pisca
        if jogo["protegido"] == 0 or (jogo["protegido"] // 6) % 2 == 0:
            desenhar_steve(tela, jogo["steve"])

        for i in range(VIDAS):
            desenhar_coracao(tela, 10 + i * 28, 8, i < jogo["vidas"])
        escrever(tela, fonte, f"Diamantes: {jogo['pontos']}", LARGURA - 170, 10)

        if game_over:
            escrever(tela, fonte_grande, "BOOM! Fim de jogo", LARGURA // 2, 170, centro=True)
            escrever(tela, fonte, f"Você coletou {jogo['pontos']} diamantes",
                     LARGURA // 2, 230, centro=True)
            escrever(tela, fonte, "Aperte ESPAÇO para jogar de novo",
                     LARGURA // 2, 270, centro=True)

        pygame.display.flip()
        relogio.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
