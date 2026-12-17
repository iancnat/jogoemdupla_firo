import pygame
import sys
import math

pygame.init()

# CONFIGURACOES
LARGURA = 800
ALTURA = 800

tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("FIRO - Jogo de Tabuleiro")

relogio = pygame.time.Clock()

# CORES
FUNDO = (30, 30, 38)
BRANCO = (245, 245, 245)
PRETO = (15, 15, 15)
CINZA = (180, 180, 190)
VERDE = (70, 190, 110)
VERMELHO = (220, 65, 65)
DOURADO = (230, 190, 80)

fonte = pygame.font.SysFont("Arial", 25)
fonte_grande = pygame.font.SysFont("Arial", 38, bold=True)
fonte_pequena = pygame.font.SysFont("Arial", 19)

# POSICOES DAS 24 CASAS
posicoes = [
    (100, 100), (400, 100), (700, 100),
    (700, 400), (700, 700), (400, 700),
    (100, 700), (100, 400),

    (200, 200), (400, 200), (600, 200),
    (600, 400), (600, 600), (400, 600),
    (200, 600), (200, 400),

    (300, 300), (400, 300), (500, 300),
    (500, 400), (500, 500), (400, 500),
    (300, 500), (300, 400)
]

# CONEXOES ENTRE AS CASAS
adjacencias = [set() for _ in range(24)]

# Conexoes ao redor dos tres quadrados
for inicio in (0, 8, 16):
    for i in range(8):
        a = inicio + i
        b = inicio + (i + 1) % 8

        adjacencias[a].add(b)
        adjacencias[b].add(a)

# Conexoes entre os quadrados
for i in (1, 3, 5, 7):
    adjacencias[i].add(i + 8)
    adjacencias[i + 8].add(i)

    adjacencias[i + 8].add(i + 16)
    adjacencias[i + 16].add(i + 8)

# LINHAS DE TRES (FIRO)
linhas_firo = []

for inicio in (0, 8, 16):
    for i in (0, 2, 4, 6):
        linhas_firo.append((
            inicio + i,
            inicio + (i + 1) % 8,
            inicio + (i + 2) % 8
        ))

for i in (1, 3, 5, 7):
    linhas_firo.append((i, i + 8, i + 16))

# ESTADO DO JOGO
tabuleiro = [None] * 24

jogador_atual = BRANCO

pecas_brancas = 0
pecas_pretas = 0

fase = "colocacao"
capturando = False
selecionada = None
vencedor = None

# BOTAO REINICIAR
botao_reiniciar = pygame.Rect(610, 20, 160, 40)


# REINICIAR PARTIDA
def reiniciar_jogo():
    global tabuleiro
    global jogador_atual
    global pecas_brancas, pecas_pretas
    global fase, capturando
    global selecionada, vencedor

    tabuleiro = [None] * 24

    jogador_atual = BRANCO

    pecas_brancas = 0
    pecas_pretas = 0

    fase = "colocacao"
    capturando = False
    selecionada = None
    vencedor = None


# CONTAR PECAS
def contar_pecas(cor):
    return tabuleiro.count(cor)


# VERIFICAR SE UMA PECA ESTA EM UM FIRO
def esta_em_firo(indice, cor):

    for linha in linhas_firo:

        if indice in linha:

            if all(tabuleiro[i] == cor for i in linha):
                return True

    return False


# VERIFICAR SE FORMOU UM FIRO
def formou_firo(indice, cor):
    return esta_em_firo(indice, cor)


# VERIFICAR SE PODE CAPTURAR UMA PECA
def pode_capturar(indice):

    if tabuleiro[indice] != (PRETO if jogador_atual == BRANCO else BRANCO):
        return False

    adversario = tabuleiro[indice]

    pecas_fora_do_firo = [
        i for i in range(24)
        if tabuleiro[i] == adversario and not esta_em_firo(i, adversario)
    ]

    # Se existem pecas fora de firo, so elas podem ser capturadas
    if pecas_fora_do_firo:
        return indice in pecas_fora_do_firo

    # Se todas estao em firo, qualquer uma pode ser capturada
    return True


# VERIFICAR SE O JOGADOR TEM MOVIMENTOS
def tem_movimentos(cor):

    # Com tres pecas, o jogador pode pular para qualquer casa vazia
    if contar_pecas(cor) == 3:
        return any(peca is None for peca in tabuleiro)

    for i in range(24):

        if tabuleiro[i] == cor:

            for vizinho in adjacencias[i]:

                if tabuleiro[vizinho] is None:
                    return True

    return False


# VERIFICAR VITORIA

def verificar_vitoria():

    global vencedor

    if vencedor is not None:
        return

    # So verifica vitoria depois da colocacao das 18 pecas
    if fase != "movimentacao":
        return

    adversario = PRETO if jogador_atual == BRANCO else BRANCO

    # Verificar se o jogador atual perdeu
    if contar_pecas(jogador_atual) < 3:
        vencedor = adversario
        return

    # Verificar se o adversario perdeu
    if contar_pecas(adversario) < 3:
        vencedor = jogador_atual
        return

    # Verificar se o jogador atual nao pode movimentar
    if not tem_movimentos(jogador_atual):
        vencedor = adversario



# FINALIZAR TURNO
def finalizar_turno():

    global jogador_atual
    global fase
    global selecionada

    selecionada = None

    # Se todas as pecas ja foram colocadas, inicia a movimentacao
    if pecas_brancas == 9 and pecas_pretas == 9:
        fase = "movimentacao"

    jogador_atual = PRETO if jogador_atual == BRANCO else BRANCO

    verificar_vitoria()


# DESENHAR TEXTO CENTRALIZADO
def desenhar_texto(texto, fonte_usada, cor, y):

    imagem = fonte_usada.render(texto, True, cor)
    retangulo = imagem.get_rect(center=(400, y))
    tela.blit(imagem, retangulo)


# DESENHAR TABULEIRO
def desenhar_tabuleiro():

    tela.fill(FUNDO)

    # Quadrados do tabuleiro
    pygame.draw.rect(tela, CINZA, (100, 100, 600, 600), 4)
    pygame.draw.rect(tela, CINZA, (200, 200, 400, 400), 4)
    pygame.draw.rect(tela, CINZA, (300, 300, 200, 200), 4)

    # Ligacoes centrais
    pygame.draw.line(tela, CINZA, (400, 100), (400, 300), 4)
    pygame.draw.line(tela, CINZA, (400, 500), (400, 700), 4)

    pygame.draw.line(tela, CINZA, (100, 400), (300, 400), 4)
    pygame.draw.line(tela, CINZA, (500, 400), (700, 400), 4)

    # Titulo
    titulo = fonte_grande.render("FIRO", True, DOURADO)
    tela.blit(titulo, (30, 20))

    # Botao reiniciar
    pygame.draw.rect(tela, VERDE, botao_reiniciar, border_radius=8)

    texto_botao = fonte_pequena.render(
        "REINICIAR", True, PRETO
    )

    tela.blit(texto_botao, (botao_reiniciar.x + 28, botao_reiniciar.y + 11))

    # Informacoes do jogo
    if vencedor is not None:
        texto = "PARTIDA ENCERRADA!"
    elif capturando:
        texto = "FIRO! Escolha uma peca adversaria."
    elif fase == "colocacao":
        texto = "Fase: Colocacao das pecas"
    else:
        texto = "Fase: Movimentacao"

    desenhar_texto(texto, fonte, BRANCO, 80)

    # Desenhar posicoes e pecas
    for i, pos in enumerate(posicoes):

        pygame.draw.circle(tela, CINZA, pos, 12)

        if tabuleiro[i] is not None:

            cor = tabuleiro[i]

            pygame.draw.circle(tela, cor, pos, 19)

            borda = DOURADO if i == selecionada else CINZA
            pygame.draw.circle(tela, borda, pos, 19, 2)

        elif i == selecionada:
            pygame.draw.circle(tela, VERDE, pos, 24, 3)

    # Jogador atual
    if jogador_atual == BRANCO:
        nome = "BRANCO"
        cor_texto = BRANCO
    else:
        nome = "PRETO"
        cor_texto = BRANCO

    if vencedor is None:
        desenhar_texto(
            "Vez do jogador " + nome,
            fonte,
            cor_texto,
            725
        )

    # Quantidade de pecas
    texto_pecas = fonte_pequena.render(
        f"Brancas: {pecas_brancas}/9     Pretas: {pecas_pretas}/9",
        True,
        BRANCO
    )

    tela.blit(texto_pecas, (245, 760))

    # Tela de vitoria
    if vencedor is not None:

        if vencedor == BRANCO:
            nome_vencedor = "JOGADOR BRANCO VENCEU!"
        else:
            nome_vencedor = "JOGADOR PRETO VENCEU!"

        # Fundo da mensagem
        caixa = pygame.Rect(125, 325, 550, 140)

        pygame.draw.rect(tela, FUNDO, caixa, border_radius=15)
        pygame.draw.rect(tela, DOURADO, caixa, 4, border_radius=15)

        desenhar_texto(
            nome_vencedor,
            fonte_grande,
            DOURADO,
            365
        )

        desenhar_texto(
            "Clique em REINICIAR para jogar novamente",
            fonte_pequena,
            BRANCO,
            415
        )

    pygame.display.flip()


# IDENTIFICAR CASA CLICADA
def encontrar_posicao(mouse_pos):

    for i, pos in enumerate(posicoes):

        distancia = math.dist(mouse_pos, pos)

        if distancia < 25:
            return i

    return None


# CAPTURAR PECA
def capturar_peca(indice):

    global capturando
    global pecas_brancas, pecas_pretas

    if not pode_capturar(indice):
        return

    if tabuleiro[indice] == BRANCO:
        pecas_brancas -= 1
    else:
        pecas_pretas -= 1

    tabuleiro[indice] = None

    capturando = False

    finalizar_turno()


# COLOCAR PECA
def colocar_peca(indice):

    global pecas_brancas, pecas_pretas
    global capturando

    if tabuleiro[indice] is not None:
        return

    tabuleiro[indice] = jogador_atual

    if jogador_atual == BRANCO:
        pecas_brancas += 1
    else:
        pecas_pretas += 1

    if formou_firo(indice, jogador_atual):
        capturando = True
    else:
        finalizar_turno()


# MOVIMENTAR PECA
def movimentar_peca(indice):

    global selecionada
    global capturando

    if selecionada is None:

        if tabuleiro[indice] == jogador_atual:
            selecionada = indice

        return

    # Permitir escolher outra peca propria
    if tabuleiro[indice] == jogador_atual:
        selecionada = indice
        return

    # Verificar se o destino esta vazio
    if tabuleiro[indice] is not None:
        return

    # Verificar movimento permitido
    pode_mover = False

    # Com tres pecas, pode pular para qualquer posicao vazia
    if contar_pecas(jogador_atual) == 3:
        pode_mover = True

    # Com mais de tres, so pode ir para casas vizinhas
    elif indice in adjacencias[selecionada]:
        pode_mover = True

    if not pode_mover:
        return

    # Realizar movimento
    tabuleiro[indice] = jogador_atual
    tabuleiro[selecionada] = None

    selecionada = None

    if formou_firo(indice, jogador_atual):
        capturando = True
    else:
        finalizar_turno()


# CONTROLAR CLIQUES
def verificar_clique(mouse_pos):

    global selecionada

    if botao_reiniciar.collidepoint(mouse_pos):
        reiniciar_jogo()
        return

    if vencedor is not None:
        return

    indice = encontrar_posicao(mouse_pos)

    if indice is None:
        return

    # Momento de capturar
    if capturando:
        capturar_peca(indice)
        return

    # Fase de colocacao
    if fase == "colocacao":
        colocar_peca(indice)

    # Fase de movimentacao
    elif fase == "movimentacao":
        movimentar_peca(indice)


# LOOP PRINCIPAL
rodando = True

while rodando:

    for evento in pygame.event.get():

        if evento.type == pygame.QUIT:
            rodando = False

        if evento.type == pygame.MOUSEBUTTONDOWN:
            if evento.button == 1:
                verificar_clique(evento.pos)

    desenhar_tabuleiro()

    relogio.tick(60)

pygame.quit()
sys.exit()
