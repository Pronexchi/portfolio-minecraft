"""
FUJA DO CREEPER 2.0
===================
Você é o Steve. Colete diamantes e fuja dos Creepers!

CONTROLES
  Setas ou W A S D ... andar
  Clique do mouse .... lançar a Pérola do Ender (teleporte!)
  P ou ESC ........... pausar

COMO FUNCIONA
  - Você tem 3 vidas. Cada Creeper que encosta tira 1 vida.
  - A cada 5 diamantes o nível sobe: mais Creepers e mais rápidos!
  - Itens que aparecem de vez em quando:
      Poção azul ... turbo de velocidade
      Maçã dourada . ganha 1 vida
      Espada ....... derrote Creepers só de encostar
  - Seu recorde fica salvo no arquivo recorde.txt

Para rodar:  pip install pygame   e depois   python fuja_do_creeper.py
"""
import math
import os
import random

import pygame

# ---------- CONFIGURAÇÕES (mude aqui e veja o que acontece!) ----------
LARGURA, ALTURA = 800, 600
TAMANHO = 32                      # tamanho de cada "bloco"
FPS = 60

VELOCIDADE_STEVE = 4
VELOCIDADE_TURBO = 7
VELOCIDADE_CREEPER_INICIAL = 1.3
AUMENTO_POR_NIVEL = 0.15          # quanto o Creeper fica mais rápido a cada nível
VELOCIDADE_CREEPER_MAX = 2.8
MAX_CREEPERS = 5

VIDAS_INICIAIS = 3
VIDAS_MAX = 5
DIAMANTES_POR_NIVEL = 5

SEGUNDO = FPS                     # 60 quadros = 1 segundo
TEMPO_TURBO = 5 * SEGUNDO
TEMPO_ESPADA = 5 * SEGUNDO
TEMPO_INVENCIVEL = 2 * SEGUNDO    # depois de levar dano
RECARGA_PEROLA = 3 * SEGUNDO
TEMPO_ITEM_NA_TELA = 7 * SEGUNDO

PASTA = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_RECORDE = os.path.join(PASTA, "recorde.txt")

# Cores (vermelho, verde, azul)
GRAMA_1 = (88, 150, 60)
GRAMA_2 = (80, 140, 54)
BRANCO = (255, 255, 255)
PRETO = (20, 20, 20)
PELE = (200, 150, 110)
CABELO = (80, 50, 30)
OLHO_AZUL = (60, 70, 170)
VERDE = (60, 170, 50)
VERDE_ESCURO = (35, 110, 30)
CIANO = (80, 230, 230)
CIANO_ESCURO = (30, 150, 170)
VERMELHO = (220, 40, 40)
LARANJA = (250, 140, 30)
AMARELO = (255, 220, 60)
ROXO = (140, 60, 200)
ROXO_CLARO = (200, 140, 255)
CINZA = (200, 200, 210)
CINZA_ESCURO = (70, 70, 70)


# =====================================================================
#  O CREEPER
# =====================================================================
class Creeper:
    """Uma 'classe' é um molde: todo Creeper nasce com posição e velocidade."""

    def __init__(self, x, y, velocidade):
        self.x = x
        self.y = y
        self.velocidade = velocidade

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), TAMANHO, TAMANHO)

    def perseguir(self, alvo):
        # Calcula a direção até o Steve e anda um passinho nela.
        # (math.hypot é o Teorema de Pitágoras: distância em linha reta)
        dx = alvo.centerx - (self.x + TAMANHO / 2)
        dy = alvo.centery - (self.y + TAMANHO / 2)
        distancia = math.hypot(dx, dy)
        if distancia > 0:
            self.x += dx / distancia * self.velocidade
            self.y += dy / distancia * self.velocidade


# =====================================================================
#  FUNÇÕES DE APOIO
# =====================================================================
def posicao_aleatoria():
    # Sorteia um lugar na tela (começa em y=48 para não ficar embaixo do placar)
    x = random.randint(0, LARGURA - TAMANHO)
    y = random.randint(48, ALTURA - TAMANHO)
    return pygame.Rect(x, y, TAMANHO, TAMANHO)


def novo_creeper(jogo):
    # O Creeper sempre nasce na borda da tela, longe do Steve
    steve = jogo["steve"]
    while True:
        lado = random.choice(["cima", "baixo", "esquerda", "direita"])
        if lado == "cima":
            x, y = random.randint(0, LARGURA - TAMANHO), 0
        elif lado == "baixo":
            x, y = random.randint(0, LARGURA - TAMANHO), ALTURA - TAMANHO
        elif lado == "esquerda":
            x, y = 0, random.randint(0, ALTURA - TAMANHO)
        else:
            x, y = LARGURA - TAMANHO, random.randint(0, ALTURA - TAMANHO)
        if math.hypot(x - steve.x, y - steve.y) > 250:
            return Creeper(x, y, jogo["vel_creeper"])


def novo_jogo():
    jogo = {
        "steve": pygame.Rect(LARGURA // 2, ALTURA // 2, TAMANHO, TAMANHO),
        "creepers": [],
        "diamante": posicao_aleatoria(),
        "pontos": 0,
        "nivel": 1,
        "vidas": VIDAS_INICIAIS,
        "vel_creeper": VELOCIDADE_CREEPER_INICIAL,
        "frame": 0,                       # relógio do jogo (conta os quadros)
        "invencivel_ate": 0,
        "turbo_ate": 0,
        "espada_ate": 0,
        "perola_pronta_em": 0,
        "item": None,                     # item no chão (poção, maçã, espada)
        "proximo_item": 5 * SEGUNDO,
        "particulas": [],
        "mensagem": ("", BRANCO),
        "mensagem_ate": 0,
    }
    jogo["creepers"].append(novo_creeper(jogo))
    return jogo


def avisar(jogo, texto, cor=BRANCO):
    jogo["mensagem"] = (texto, cor)
    jogo["mensagem_ate"] = jogo["frame"] + 2 * SEGUNDO


def criar_explosao(jogo, centro, cores, quantidade):
    # Cada partícula sai do centro em uma direção aleatória
    for _ in range(quantidade):
        angulo = random.uniform(0, 2 * math.pi)
        forca = random.uniform(1, 5)
        jogo["particulas"].append({
            "x": centro[0], "y": centro[1],
            "vx": math.cos(angulo) * forca,
            "vy": math.sin(angulo) * forca,
            "vida": random.randint(20, 45),
            "cor": random.choice(cores),
        })


def ler_recorde():
    try:
        with open(ARQUIVO_RECORDE) as arquivo:
            return int(arquivo.read().strip())
    except (OSError, ValueError):
        return 0          # ainda não existe recorde


def salvar_recorde(valor):
    try:
        with open(ARQUIVO_RECORDE, "w") as arquivo:
            arquivo.write(str(valor))
    except OSError:
        pass


# =====================================================================
#  LÓGICA DO JOGO
# =====================================================================
def subir_de_nivel(jogo):
    jogo["nivel"] += 1
    jogo["vel_creeper"] = min(
        VELOCIDADE_CREEPER_MAX,
        VELOCIDADE_CREEPER_INICIAL + AUMENTO_POR_NIVEL * (jogo["nivel"] - 1),
    )
    for creeper in jogo["creepers"]:
        creeper.velocidade = jogo["vel_creeper"]
    if len(jogo["creepers"]) < MAX_CREEPERS:
        jogo["creepers"].append(novo_creeper(jogo))
    avisar(jogo, f"NÍVEL {jogo['nivel']}! Mais perigoso...", AMARELO)


def cuidar_do_item(jogo):
    f = jogo["frame"]
    item = jogo["item"]

    if item is None:
        if f >= jogo["proximo_item"]:
            jogo["item"] = {
                "tipo": random.choice(["pocao", "maca", "espada"]),
                "rect": posicao_aleatoria(),
                "expira": f + TEMPO_ITEM_NA_TELA,
            }
        return

    if f >= item["expira"]:                       # sumiu sem ninguém pegar
        jogo["item"] = None
        jogo["proximo_item"] = f + 4 * SEGUNDO
    elif jogo["steve"].colliderect(item["rect"]):  # o Steve pegou!
        if item["tipo"] == "pocao":
            jogo["turbo_ate"] = f + TEMPO_TURBO
            avisar(jogo, "Poção de velocidade! Corra!", CIANO)
        elif item["tipo"] == "maca":
            jogo["vidas"] = min(VIDAS_MAX, jogo["vidas"] + 1)
            avisar(jogo, "Maçã dourada! +1 vida", AMARELO)
        else:
            jogo["espada_ate"] = f + TEMPO_ESPADA
            avisar(jogo, "Espada! Encoste nos Creepers!", CINZA)
        criar_explosao(jogo, item["rect"].center, [AMARELO, BRANCO], 15)
        jogo["item"] = None
        jogo["proximo_item"] = f + random.randint(6, 10) * SEGUNDO


def lancar_perola(jogo, posicao):
    f = jogo["frame"]
    if f < jogo["perola_pronta_em"]:
        return                                   # ainda recarregando
    steve = jogo["steve"]
    criar_explosao(jogo, steve.center, [ROXO, ROXO_CLARO], 15)
    steve.center = posicao
    steve.clamp_ip(pygame.Rect(0, 0, LARGURA, ALTURA))
    criar_explosao(jogo, steve.center, [ROXO, ROXO_CLARO], 15)
    jogo["perola_pronta_em"] = f + RECARGA_PEROLA


def atualizar(jogo, teclas):
    jogo["frame"] += 1
    f = jogo["frame"]
    steve = jogo["steve"]

    # 1) Mover o Steve (mais rápido se estiver com turbo)
    velocidade = VELOCIDADE_TURBO if f < jogo["turbo_ate"] else VELOCIDADE_STEVE
    if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
        steve.x -= velocidade
    if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
        steve.x += velocidade
    if teclas[pygame.K_UP] or teclas[pygame.K_w]:
        steve.y -= velocidade
    if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
        steve.y += velocidade
    steve.clamp_ip(pygame.Rect(0, 0, LARGURA, ALTURA))

    # 2) Mover os Creepers
    for creeper in jogo["creepers"]:
        creeper.perseguir(steve)

    # 3) Pegou o diamante?
    if steve.colliderect(jogo["diamante"]):
        jogo["pontos"] += 1
        criar_explosao(jogo, jogo["diamante"].center, [CIANO, BRANCO], 12)
        jogo["diamante"] = posicao_aleatoria()
        if jogo["pontos"] % DIAMANTES_POR_NIVEL == 0:
            subir_de_nivel(jogo)

    # 4) Itens especiais
    cuidar_do_item(jogo)

    # 5) Creeper encostou no Steve?
    for i, creeper in enumerate(jogo["creepers"]):
        if not steve.colliderect(creeper.rect):
            continue
        if f < jogo["espada_ate"]:                # com a espada, o Creeper perde!
            criar_explosao(jogo, creeper.rect.center, [VERDE, VERDE_ESCURO], 20)
            jogo["creepers"][i] = novo_creeper(jogo)
            avisar(jogo, "Creeper derrotado!", VERDE)
        elif f >= jogo["invencivel_ate"]:         # senão, perde uma vida
            jogo["vidas"] -= 1
            jogo["invencivel_ate"] = f + TEMPO_INVENCIVEL
            criar_explosao(jogo, steve.center, [LARANJA, AMARELO, VERMELHO], 40)
            jogo["creepers"][i] = novo_creeper(jogo)
            avisar(jogo, "BOOM! -1 vida", VERMELHO)

    # 6) Partículas (explosões) se movem e vão sumindo
    for p in jogo["particulas"]:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["vy"] += 0.1                            # gravidade
        p["vida"] -= 1
    jogo["particulas"] = [p for p in jogo["particulas"] if p["vida"] > 0]


# =====================================================================
#  DESENHO
# =====================================================================
def criar_fundo():
    # Grama quadriculada, igual aos blocos do Minecraft. Desenhada uma vez só.
    fundo = pygame.Surface((LARGURA, ALTURA))
    for linha in range(ALTURA // TAMANHO + 1):
        for coluna in range(LARGURA // TAMANHO + 1):
            cor = GRAMA_1 if (linha + coluna) % 2 == 0 else GRAMA_2
            pygame.draw.rect(fundo, cor,
                             (coluna * TAMANHO, linha * TAMANHO, TAMANHO, TAMANHO))
    return fundo


def escrever(tela, fonte, texto, x, y, cor=BRANCO, centro=False):
    sombra = fonte.render(texto, True, PRETO)
    imagem = fonte.render(texto, True, cor)
    if centro:
        x = x - imagem.get_width() // 2
    tela.blit(sombra, (x + 2, y + 2))
    tela.blit(imagem, (x, y))


def desenhar_steve(tela, r, turbo, espada):
    pygame.draw.rect(tela, PELE, r)
    pygame.draw.rect(tela, CABELO, (r.x, r.y, r.w, 10))
    pygame.draw.rect(tela, BRANCO, (r.x + 5, r.y + 13, 8, 6))
    pygame.draw.rect(tela, OLHO_AZUL, (r.x + 9, r.y + 13, 4, 6))
    pygame.draw.rect(tela, BRANCO, (r.x + 19, r.y + 13, 8, 6))
    pygame.draw.rect(tela, OLHO_AZUL, (r.x + 19, r.y + 13, 4, 6))
    pygame.draw.rect(tela, (150, 95, 60), (r.x + 13, r.y + 20, 6, 4))
    pygame.draw.rect(tela, (110, 60, 40), (r.x + 10, r.y + 26, 12, 3))
    pygame.draw.rect(tela, PRETO, r, 2)
    if turbo:                                     # brilho azul do turbo
        pygame.draw.rect(tela, CIANO, r.inflate(10, 10), 2)
    if espada:                                    # espadinha do lado
        pygame.draw.line(tela, (110, 70, 40), (r.right, r.centery + 6),
                         (r.right + 6, r.centery), 5)
        pygame.draw.line(tela, CINZA, (r.right + 4, r.centery + 2),
                         (r.right + 20, r.centery - 18), 5)


def desenhar_creeper(tela, r):
    pygame.draw.rect(tela, VERDE, r)
    for dx, dy, w, h in [(3, 3, 6, 5), (21, 5, 7, 6), (4, 24, 7, 6), (24, 22, 5, 6)]:
        pygame.draw.rect(tela, VERDE_ESCURO, (r.x + dx, r.y + dy, w, h))
    pygame.draw.rect(tela, PRETO, (r.x + 6, r.y + 8, 7, 7))      # olho
    pygame.draw.rect(tela, PRETO, (r.x + 19, r.y + 8, 7, 7))     # olho
    pygame.draw.rect(tela, PRETO, (r.x + 12, r.y + 15, 8, 6))    # nariz
    pygame.draw.rect(tela, PRETO, (r.x + 8, r.y + 21, 6, 8))     # boca
    pygame.draw.rect(tela, PRETO, (r.x + 18, r.y + 21, 6, 8))    # boca
    pygame.draw.rect(tela, VERDE_ESCURO, r, 2)


def desenhar_diamante(tela, r, frame):
    balanco = int(math.sin(frame / 10) * 3)       # sobe e desce devagar
    cx, cy = r.centerx, r.centery + balanco
    pontos = [(cx, cy - 15), (cx + 13, cy), (cx, cy + 15), (cx - 13, cy)]
    pygame.draw.polygon(tela, CIANO, pontos)
    pygame.draw.polygon(tela, CIANO_ESCURO, pontos, 3)
    pygame.draw.line(tela, BRANCO, (cx - 6, cy - 3), (cx, cy - 9), 3)


def desenhar_item(tela, item, frame):
    r = item["rect"]
    if item["expira"] - frame < 2 * SEGUNDO and (frame // 8) % 2 == 0:
        return                                    # pisca antes de sumir
    cx, cy = r.centerx, r.centery
    if item["tipo"] == "pocao":
        pygame.draw.rect(tela, (60, 120, 230), (cx - 9, cy - 3, 18, 15))
        pygame.draw.rect(tela, CINZA, (cx - 4, cy - 12, 8, 10))
        pygame.draw.rect(tela, (110, 70, 40), (cx - 5, cy - 15, 10, 4))
        pygame.draw.rect(tela, BRANCO, (cx - 6, cy, 4, 6))
    elif item["tipo"] == "maca":
        pygame.draw.circle(tela, AMARELO, (cx, cy + 2), 11)
        pygame.draw.circle(tela, LARANJA, (cx, cy + 2), 11, 3)
        pygame.draw.rect(tela, VERDE, (cx, cy - 12, 8, 5))
    else:
        pygame.draw.line(tela, (110, 70, 40), (cx - 10, cy + 10), (cx - 4, cy + 4), 5)
        pygame.draw.line(tela, CINZA, (cx - 6, cy + 6), (cx + 12, cy - 12), 6)
        pygame.draw.line(tela, BRANCO, (cx - 4, cy + 4), (cx + 10, cy - 10), 2)


def desenhar_coracao(tela, x, y, cheio):
    cor = VERMELHO if cheio else CINZA_ESCURO
    pygame.draw.circle(tela, cor, (x + 6, y + 6), 6)
    pygame.draw.circle(tela, cor, (x + 16, y + 6), 6)
    pygame.draw.polygon(tela, cor, [(x, y + 8), (x + 22, y + 8), (x + 11, y + 22)])


def desenhar_painel(tela, jogo, fontes):
    f = jogo["frame"]
    barra = pygame.Surface((LARGURA, 40), pygame.SRCALPHA)
    barra.fill((0, 0, 0, 110))
    tela.blit(barra, (0, 0))

    for i in range(VIDAS_MAX):
        desenhar_coracao(tela, 10 + i * 28, 9, i < jogo["vidas"])

    escrever(tela, fontes["media"],
             f"Diamantes: {jogo['pontos']}    Nível: {jogo['nivel']}",
             LARGURA - 20 - fontes["media"].size(
                 f"Diamantes: {jogo['pontos']}    Nível: {jogo['nivel']}")[0], 9)

    # Status dos poderes ativos
    y = ALTURA - 30
    if f < jogo["turbo_ate"]:
        segundos = (jogo["turbo_ate"] - f) // SEGUNDO + 1
        escrever(tela, fontes["pequena"], f"TURBO {segundos}s", 10, y, CIANO)
    if f < jogo["espada_ate"]:
        segundos = (jogo["espada_ate"] - f) // SEGUNDO + 1
        escrever(tela, fontes["pequena"], f"ESPADA {segundos}s", 150, y, CINZA)

    # Barra da pérola do Ender
    pronta = f >= jogo["perola_pronta_em"]
    cheio = 1 if pronta else 1 - (jogo["perola_pronta_em"] - f) / RECARGA_PEROLA
    escrever(tela, fontes["pequena"], "Pérola (clique)", LARGURA - 200, y - 22,
             ROXO_CLARO if pronta else CINZA)
    pygame.draw.rect(tela, PRETO, (LARGURA - 200, y + 4, 180, 12))
    pygame.draw.rect(tela, ROXO_CLARO if pronta else ROXO,
                     (LARGURA - 200, y + 4, int(180 * cheio), 12))

    # Mensagem no meio da tela
    if f < jogo["mensagem_ate"]:
        texto, cor = jogo["mensagem"]
        escrever(tela, fontes["media"], texto, LARGURA // 2, 60, cor, centro=True)


def desenhar_jogo(tela, jogo, fontes, fundo):
    f = jogo["frame"]
    tela.blit(fundo, (0, 0))
    desenhar_diamante(tela, jogo["diamante"], f)
    if jogo["item"]:
        desenhar_item(tela, jogo["item"], f)
    for creeper in jogo["creepers"]:
        desenhar_creeper(tela, creeper.rect)

    piscando = f < jogo["invencivel_ate"] and (f // 6) % 2 == 0
    if not piscando:
        desenhar_steve(tela, jogo["steve"], f < jogo["turbo_ate"], f < jogo["espada_ate"])

    for p in jogo["particulas"]:
        pygame.draw.rect(tela, p["cor"], (int(p["x"]), int(p["y"]), 6, 6))

    desenhar_painel(tela, jogo, fontes)

    # Mira do mouse: roxa quando a pérola está pronta, cinza quando recarrega
    mx, my = pygame.mouse.get_pos()
    cor = ROXO_CLARO if f >= jogo["perola_pronta_em"] else CINZA_ESCURO
    pygame.draw.circle(tela, cor, (mx, my), 12, 2)
    pygame.draw.circle(tela, cor, (mx, my), 2)


def escurecer(tela, alpha=170):
    cobertura = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
    cobertura.fill((0, 0, 0, alpha))
    tela.blit(cobertura, (0, 0))


def tela_menu(tela, fontes, recorde, frame):
    escurecer(tela)
    escrever(tela, fontes["grande"], "FUJA DO CREEPER", LARGURA // 2, 70, VERDE, True)
    linhas = [
        "Setas ou WASD: andar",
        "Clique do mouse: lançar a Pérola do Ender (teleporte)",
        "Pegue diamantes! A cada 5, o jogo fica mais difícil",
        "Poção = turbo   |   Maçã = +1 vida   |   Espada = derrota Creepers",
        "P: pausar",
    ]
    for i, linha in enumerate(linhas):
        escrever(tela, fontes["pequena"], linha, LARGURA // 2, 180 + i * 36, BRANCO, True)
    escrever(tela, fontes["media"], f"Recorde: {recorde} diamantes",
             LARGURA // 2, 390, AMARELO, True)
    if (frame // 30) % 2 == 0:
        escrever(tela, fontes["media"], "Aperte ENTER para começar",
                 LARGURA // 2, 460, CIANO, True)


def tela_pausa(tela, fontes):
    escurecer(tela, 140)
    escrever(tela, fontes["grande"], "PAUSADO", LARGURA // 2, 240, AMARELO, True)
    escrever(tela, fontes["media"], "Aperte P para continuar", LARGURA // 2, 310, BRANCO, True)


def tela_fim(tela, fontes, jogo, recorde, novo_recorde):
    escurecer(tela)
    escrever(tela, fontes["grande"], "BOOM! FIM DE JOGO", LARGURA // 2, 150, VERMELHO, True)
    escrever(tela, fontes["media"], f"Você coletou {jogo['pontos']} diamantes (nível {jogo['nivel']})",
             LARGURA // 2, 250, BRANCO, True)
    if novo_recorde:
        escrever(tela, fontes["media"], "NOVO RECORDE!", LARGURA // 2, 300, AMARELO, True)
    else:
        escrever(tela, fontes["media"], f"Recorde: {recorde}", LARGURA // 2, 300, AMARELO, True)
    escrever(tela, fontes["media"], "Aperte ESPAÇO para jogar de novo",
             LARGURA // 2, 380, CIANO, True)


# =====================================================================
#  PROGRAMA PRINCIPAL
# =====================================================================
def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Fuja do Creeper 2.0")
    relogio = pygame.time.Clock()
    fontes = {
        "grande": pygame.font.SysFont(None, 72),
        "media": pygame.font.SysFont(None, 34),
        "pequena": pygame.font.SysFont(None, 26),
    }
    fundo = criar_fundo()

    estado = "menu"                 # menu, jogando, pausa ou fim
    jogo = novo_jogo()
    recorde = ler_recorde()
    novo_recorde = False
    quadro_menu = 0
    rodando = True

    while rodando:
        # 1) EVENTOS: teclado e mouse
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False

            elif evento.type == pygame.KEYDOWN:
                if estado == "menu" and evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                    jogo = novo_jogo()
                    estado = "jogando"
                elif estado == "jogando" and evento.key in (pygame.K_p, pygame.K_ESCAPE):
                    estado = "pausa"
                elif estado == "pausa" and evento.key in (pygame.K_p, pygame.K_ESCAPE):
                    estado = "jogando"
                elif estado == "fim" and evento.key == pygame.K_SPACE:
                    jogo = novo_jogo()
                    estado = "jogando"

            elif evento.type == pygame.MOUSEBUTTONDOWN and estado == "jogando":
                lancar_perola(jogo, evento.pos)

        # 2) LÓGICA: só anda o jogo se estiver jogando
        if estado == "jogando":
            atualizar(jogo, pygame.key.get_pressed())
            if jogo["vidas"] <= 0:
                novo_recorde = jogo["pontos"] > recorde
                if novo_recorde:
                    recorde = jogo["pontos"]
                    salvar_recorde(recorde)
                estado = "fim"

        # 3) DESENHO
        desenhar_jogo(tela, jogo, fontes, fundo)
        if estado == "menu":
            quadro_menu += 1
            tela_menu(tela, fontes, recorde, quadro_menu)
        elif estado == "pausa":
            tela_pausa(tela, fontes)
        elif estado == "fim":
            tela_fim(tela, fontes, jogo, recorde, novo_recorde)

        pygame.display.flip()
        relogio.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
