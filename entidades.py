"""
entidades.py
Classes dos objetos que aparecem em campo: Gol, Goleiro e Bola.
"""
import math
import random

import pygame

# Cores (RGB)
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
CINZA_REDE = (200, 200, 200)
AZUL_ALVO = (40, 120, 255)
AMARELO = (250, 210, 40)
LARANJA = (255, 140, 0)
PELE = (200, 150, 110)

# Ordem dos cantos = teclas 1 a 5
ORDEM_CANTOS = [
    "esquerda superior",
    "direita superior",
    "meio",
    "esquerda inferior",
    "direita inferior",
]


class Gol:
    """Guarda a posição das traves e as coordenadas dos 5 cantos."""

    def __init__(self, x, y, largura, altura):
        self.rect = pygame.Rect(x, y, largura, altura)
        m = 45  # distância dos alvos até as traves
        self.cantos = {
            "esquerda superior": (x + m, y + m),
            "direita superior": (x + largura - m, y + m),
            "meio": (x + largura // 2, y + altura // 2),
            "esquerda inferior": (x + m, y + altura - m),
            "direita inferior": (x + largura - m, y + altura - m),
        }

    def canto_clicado(self, pos, raio=35):
        """Retorna o canto clicado com o mouse, ou None."""
        for canto, coord in self.cantos.items():
            if pygame.math.Vector2(pos).distance_to(coord) < raio:
                return canto
        return None

    def ponto_fora(self, canto):
        """Calcula para onde a bola vai quando o chute sai pela linha de fundo."""
        x, y = self.cantos[canto]
        if "esquerda" in canto:
            x = self.rect.left - 50
        elif "direita" in canto:
            x = self.rect.right + 50
        if "superior" in canto or canto == "meio":
            y = self.rect.top - 45  # por cima do travessão
        return (x, y)

    def desenhar(self, tela, fonte, mostrar_alvos=True):
        # Rede
        for x in range(self.rect.left, self.rect.right, 20):
            pygame.draw.line(tela, CINZA_REDE, (x, self.rect.top), (x, self.rect.bottom), 1)
        for y in range(self.rect.top, self.rect.bottom, 20):
            pygame.draw.line(tela, CINZA_REDE, (self.rect.left, y), (self.rect.right, y), 1)
        # Traves e travessão
        pygame.draw.line(tela, BRANCO, self.rect.topleft, self.rect.bottomleft, 8)
        pygame.draw.line(tela, BRANCO, self.rect.topright, self.rect.bottomright, 8)
        pygame.draw.line(tela, BRANCO, self.rect.topleft, self.rect.topright, 8)

        if mostrar_alvos:
            for numero, canto in enumerate(ORDEM_CANTOS, start=1):
                coord = self.cantos[canto]
                pygame.draw.circle(tela, AZUL_ALVO, coord, 22, 4)
                texto = fonte.render(str(numero), True, AZUL_ALVO)
                tela.blit(texto, texto.get_rect(center=coord))


class Goleiro:
    """Goleiro. Pode ser controlado pela máquina (sorteia o canto)
    ou pelo usuário (quando é a vez da máquina bater)."""

    def __init__(self, gol, reflexo=70):
        self.gol = gol
        self.reflexo = reflexo  # 0 a 100
        self.cor = AMARELO
        self.posicao_inicial = pygame.math.Vector2(gol.rect.centerx, gol.rect.bottom - 55)
        self.resetar()

    def resetar(self):
        self.posicao = self.posicao_inicial.copy()
        self.destino = self.posicao_inicial.copy()
        self.canto_escolhido = None

    def pular_para(self, canto):
        """Define o canto do pulo (usado pelo usuário e pela máquina)."""
        self.canto_escolhido = canto
        self.destino = pygame.math.Vector2(self.gol.cantos[canto])
        return canto

    def sortear_canto(self):
        """A máquina sorteia um dos 5 cantos para pular."""
        return self.pular_para(random.choice(ORDEM_CANTOS))

    def consegue_defender(self, jogador):
        """Quando o goleiro acerta o canto, ainda pode não segurar um chute muito forte.
        Chance de defesa = reflexo - (força do batedor - 70)."""
        chance = self.reflexo - (jogador.forca - 70)
        chance = max(0, min(100, chance))
        return random.randint(1, 100) <= chance

    def mover(self):
        # Anda 15% da distância que falta a cada quadro (movimento suave)
        self.posicao += (self.destino - self.posicao) * 0.15

    def desenhar(self, tela):
        x, y = int(self.posicao.x), int(self.posicao.y)
        pulando = abs(self.destino.x - self.posicao_inicial.x) > 10
        if pulando:
            # Corpo "deitado" no ar
            direcao = 1 if self.destino.x > self.posicao_inicial.x else -1
            corpo = pygame.Rect(0, 0, 100, 36)
            corpo.center = (x, y)
            pygame.draw.rect(tela, self.cor, corpo, border_radius=12)
            pygame.draw.circle(tela, PELE, (x + direcao * 40, y - 22), 14)   # cabeça
            pygame.draw.circle(tela, LARANJA, (x + direcao * 62, y - 6), 11)  # luvas
            pygame.draw.circle(tela, LARANJA, (x + direcao * 58, y + 12), 11)
        else:
            # Em pé, braços abertos
            corpo = pygame.Rect(0, 0, 40, 90)
            corpo.center = (x, y)
            pygame.draw.rect(tela, self.cor, corpo, border_radius=10)
            pygame.draw.circle(tela, PELE, (x, y - 60), 15)  # cabeça
            pygame.draw.line(tela, self.cor, (x - 18, y - 30), (x - 45, y - 55), 10)
            pygame.draw.line(tela, self.cor, (x + 18, y - 30), (x + 45, y - 55), 10)
            pygame.draw.circle(tela, LARANJA, (x - 47, y - 58), 11)
            pygame.draw.circle(tela, LARANJA, (x + 47, y - 58), 11)


class Bola:
    """Bola com animação suave da marca do pênalti até o destino."""

    RAIO_INICIAL = 14

    def __init__(self, x, y):
        self.inicio = pygame.math.Vector2(x, y)
        self.resetar()

    def resetar(self):
        self.posicao = self.inicio.copy()
        self.destino = self.inicio.copy()
        self.progresso = 0.0  # 0 = na marca do pênalti, 1 = chegou
        self.em_movimento = False
        self.passo = 0.0

    def chutar(self, destino, duracao_quadros=40):
        self.destino = pygame.math.Vector2(destino)
        self.progresso = 0.0
        self.passo = 1 / duracao_quadros
        self.em_movimento = True

    def mover(self):
        if not self.em_movimento:
            return
        self.progresso = min(1.0, self.progresso + self.passo)
        t = 1 - (1 - self.progresso) ** 2           # começa rápida e desacelera
        self.posicao = self.inicio.lerp(self.destino, t)
        self.posicao.y -= math.sin(math.pi * t) * 40  # pequena curva para cima
        if self.progresso >= 1.0:
            self.em_movimento = False

    def chegou(self):
        return self.progresso >= 1.0 and not self.em_movimento

    def desenhar(self, tela):
        # A bola diminui conforme se afasta (efeito de profundidade)
        raio = int(self.RAIO_INICIAL - 5 * self.progresso)
        centro = (int(self.posicao.x), int(self.posicao.y))
        pygame.draw.circle(tela, BRANCO, centro, raio)
        pygame.draw.circle(tela, PRETO, centro, raio, 2)
        pygame.draw.circle(tela, PRETO, centro, max(2, raio // 3))
