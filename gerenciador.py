"""
gerenciador.py
Classe JogoPenaltis: controla as telas (estados), o placar e as regras
da disputa de pênaltis entre o usuário e a máquina.
"""
import random

import pygame

from entidades import Bola, Gol, Goleiro, ORDEM_CANTOS, BRANCO, PRETO
from jogadores import criar_lista_jogadores

LARGURA, ALTURA = 900, 640
COBRANCAS_NORMAIS = 5  # 5 para cada lado, depois alternadas

VERDE_CLARO = (46, 150, 60)
VERDE_ESCURO = (38, 130, 50)
VERDE_BOTAO = (20, 90, 35)
VERDE_BOTAO_HOVER = (30, 120, 50)
VERMELHO = (220, 50, 50)
VERDE_GOL = (60, 220, 90)
CINZA = (120, 120, 120)
CINZA_ESCURO = (60, 60, 60)
AMARELO = (250, 210, 40)
AZUL_GOLEIRO = (90, 170, 255)

# Mensagens conforme quem bateu
MENSAGENS = {
    "usuario": {
        "gol": "GOOOOOL! Você marcou!",
        "gol_forte": "O goleiro tocou, mas o chute foi forte demais. GOL!",
        "defesa": "O goleiro da máquina defendeu!",
        "fora": "Você isolou! A bola foi pra fora.",
    },
    "maquina": {
        "gol": "Gol da máquina.",
        "gol_forte": "Você tocou na bola, mas não segurou. Gol da máquina.",
        "defesa": "DEFESAÇA! Você pegou o pênalti!",
        "fora": "A máquina isolou! Pra fora!",
    },
}


class JogoPenaltis:
    # Estados (telas) do jogo
    MENU_USUARIO = "menu_usuario"    # usuário escolhe o próprio batedor
    MENU_MAQUINA = "menu_maquina"    # usuário escolhe o batedor da máquina
    MIRANDO = "mirando"              # usuário escolhe onde chutar
    DEFENDENDO = "defendendo"        # usuário escolhe para onde o goleiro pula
    CHUTANDO = "chutando"            # animação da bola
    RESULTADO = "resultado"          # mostra a mensagem do lance
    FIM = "fim"

    def __init__(self, tela):
        self.tela = tela
        self.rodando = True
        self.jogadores = criar_lista_jogadores()

        self.gol = Gol((LARGURA - 400) // 2, 110, 400, 220)
        self.goleiro = Goleiro(self.gol, reflexo=70)
        self.bola = Bola(LARGURA // 2, 560)

        # Fontes criadas uma vez só (criar a cada quadro deixa o jogo lento)
        self.fonte_pequena = pygame.font.SysFont("arial", 18)
        self.fonte = pygame.font.SysFont("arial", 22, bold=True)
        self.fonte_grande = pygame.font.SysFont("arial", 40, bold=True)

        self.botoes_menu = self._montar_botoes_menu()
        self.reiniciar()

    # ------------------------------------------------------------------
    # Controle da partida
    # ------------------------------------------------------------------
    def reiniciar(self):
        self.estado = self.MENU_USUARIO
        self.batedor_usuario = None
        self.batedor_maquina = None
        # Lista de cobranças de cada lado: True = gol, False = não foi gol
        self.cobrancas = {"usuario": [], "maquina": []}
        self.vez = "usuario"  # o usuário bate primeiro
        self.resultado = None
        self.inicio_resultado = 0
        self._preparar_cobranca()

    def _preparar_cobranca(self):
        self.bola.resetar()
        self.goleiro.resetar()
        # Goleiro amarelo = máquina defendendo; azul = você defendendo
        self.goleiro.cor = AMARELO if self.vez == "usuario" else AZUL_GOLEIRO

    def placar(self, lado):
        return sum(self.cobrancas[lado])

    def numero_cobranca(self):
        ja_bateu = self.estado in (self.RESULTADO, self.FIM)  # a cobrança atual já foi registrada
        return len(self.cobrancas[self.vez]) + (0 if ja_bateu else 1)

    def nas_alternadas(self):
        return self.numero_cobranca() > COBRANCAS_NORMAIS

    def calcular_resultado(self, batedor, canto_chute, canto_goleiro):
        """Regra do pênalti, igual para os dois lados:
        1) Precisão: chance de a bola ir onde o batedor mirou.
           Ex.: precisão 90 -> 90% acerta o alvo, 10% isola.
        2) Se o goleiro pulou no canto errado, é gol.
        3) Se pulou no canto certo, a força decide:
           chance de defesa = reflexo - (força - 70)."""
        if random.randint(1, 100) > batedor.precisao:
            return "fora"
        if canto_chute != canto_goleiro:
            return "gol"
        return "defesa" if self.goleiro.consegue_defender(batedor) else "gol_forte"

    def executar_cobranca(self, canto_usuario):
        """canto_usuario = onde o usuário chuta (na vez dele)
        ou para onde ele pula como goleiro (na vez da máquina)."""
        if self.vez == "usuario":
            batedor = self.batedor_usuario
            canto_chute = canto_usuario
            canto_goleiro = self.goleiro.sortear_canto()
        else:
            batedor = self.batedor_maquina
            canto_chute = random.choice(ORDEM_CANTOS)
            canto_goleiro = self.goleiro.pular_para(canto_usuario)

        self.resultado = self.calcular_resultado(batedor, canto_chute, canto_goleiro)
        if self.resultado == "fora":
            destino = self.gol.ponto_fora(canto_chute)
        else:
            destino = self.gol.cantos[canto_chute]

        self.bola.chutar(destino)
        self.estado = self.CHUTANDO

    def _registrar_resultado(self):
        foi_gol = self.resultado in ("gol", "gol_forte")
        self.cobrancas[self.vez].append(foi_gol)
        self.estado = self.RESULTADO
        self.inicio_resultado = pygame.time.get_ticks()

    def disputa_decidida(self):
        gols_u, gols_m = self.placar("usuario"), self.placar("maquina")
        feitas_u, feitas_m = len(self.cobrancas["usuario"]), len(self.cobrancas["maquina"])

        # Nas 5 primeiras: acaba antes se um lado não consegue mais alcançar o outro
        if feitas_u <= COBRANCAS_NORMAIS and feitas_m <= COBRANCAS_NORMAIS:
            restam_u = COBRANCAS_NORMAIS - feitas_u
            restam_m = COBRANCAS_NORMAIS - feitas_m
            if gols_u > gols_m + restam_m or gols_m > gols_u + restam_u:
                return True

        # Depois das 5 (e nas alternadas): acaba quando os dois bateram
        # o mesmo número de vezes e o placar está diferente
        if feitas_u == feitas_m and feitas_u >= COBRANCAS_NORMAIS and gols_u != gols_m:
            return True
        return False

    def _proxima_cobranca(self):
        if self.disputa_decidida():
            self.estado = self.FIM
            return
        self.vez = "maquina" if self.vez == "usuario" else "usuario"
        self._preparar_cobranca()
        self.estado = self.MIRANDO if self.vez == "usuario" else self.DEFENDENDO

    # ------------------------------------------------------------------
    # Eventos (mouse e teclado)
    # ------------------------------------------------------------------
    def tratar_evento(self, evento):
        if evento.type == pygame.QUIT:
            self.rodando = False
            return

        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
            if self.estado == self.MENU_USUARIO:
                self.rodando = False
            else:
                self.reiniciar()  # volta ao primeiro menu
            return

        clique = evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1

        if self.estado in (self.MENU_USUARIO, self.MENU_MAQUINA):
            if clique:
                self._clique_menu(evento.pos)

        elif self.estado in (self.MIRANDO, self.DEFENDENDO):
            canto = None
            if clique:
                canto = self.gol.canto_clicado(evento.pos)
            elif evento.type == pygame.KEYDOWN and pygame.K_1 <= evento.key <= pygame.K_5:
                canto = ORDEM_CANTOS[evento.key - pygame.K_1]
            if canto:
                self.executar_cobranca(canto)

        elif self.estado == self.RESULTADO:
            if clique or evento.type == pygame.KEYDOWN:
                self._proxima_cobranca()

        elif self.estado == self.FIM:
            if clique or (evento.type == pygame.KEYDOWN and evento.key == pygame.K_RETURN):
                self.reiniciar()

    def _clique_menu(self, pos):
        for rect, jogador in self.botoes_menu:
            if not rect.collidepoint(pos):
                continue
            if self.estado == self.MENU_USUARIO:
                self.batedor_usuario = jogador
                self.estado = self.MENU_MAQUINA
            elif jogador is not self.batedor_usuario:  # não pode escolher o mesmo
                self.batedor_maquina = jogador
                self.estado = self.MIRANDO

    # ------------------------------------------------------------------
    # Atualização (lógica a cada quadro)
    # ------------------------------------------------------------------
    def atualizar(self):
        if self.estado == self.CHUTANDO:
            self.bola.mover()
            self.goleiro.mover()
            if self.bola.chegou():
                self._registrar_resultado()
        elif self.estado == self.RESULTADO:
            self.goleiro.mover()
            if pygame.time.get_ticks() - self.inicio_resultado > 1800:
                self._proxima_cobranca()

    # ------------------------------------------------------------------
    # Desenho das telas
    # ------------------------------------------------------------------
    def desenhar(self):
        if self.estado in (self.MENU_USUARIO, self.MENU_MAQUINA):
            self._desenhar_menu()
            return

        self._desenhar_campo()
        mostrar_alvos = self.estado in (self.MIRANDO, self.DEFENDENDO)
        self.gol.desenhar(self.tela, self.fonte, mostrar_alvos=mostrar_alvos)
        self.goleiro.desenhar(self.tela)
        self.bola.desenhar(self.tela)
        self._desenhar_placar()

        if self.estado == self.MIRANDO:
            self._texto_centralizado("SUA VEZ DE BATER: clique em um alvo ou use as teclas 1 a 5",
                                     605, self.fonte_pequena)
        elif self.estado == self.DEFENDENDO:
            self._texto_centralizado(
                f"{self.batedor_maquina.nome} vai bater! VOCÊ É O GOLEIRO: escolha onde pular (1 a 5)",
                605, self.fonte_pequena)
        elif self.estado == self.RESULTADO:
            foi_gol = self.cobrancas[self.vez][-1]
            bom_para_usuario = foi_gol == (self.vez == "usuario")
            cor = VERDE_GOL if bom_para_usuario else VERMELHO
            self._texto_com_fundo(MENSAGENS[self.vez][self.resultado], 400, cor)
        elif self.estado == self.FIM:
            self._desenhar_fim()

    def _montar_botoes_menu(self):
        """Cria um retângulo clicável para cada jogador (2 colunas)."""
        botoes = []
        por_coluna = (len(self.jogadores) + 1) // 2
        for i, jogador in enumerate(self.jogadores):
            coluna, linha = divmod(i, por_coluna)
            rect = pygame.Rect(25 + coluna * 435, 95 + linha * 40, 415, 34)
            botoes.append((rect, jogador))
        return botoes

    def _desenhar_menu(self):
        self.tela.fill(VERDE_ESCURO)
        if self.estado == self.MENU_USUARIO:
            titulo = "ESCOLHA O SEU BATEDOR"
            subtitulo = "Artilheiros do Brasileirão 2001-2025  |  P = precisão  F = força"
        else:
            titulo = "ESCOLHA O BATEDOR DA MÁQUINA"
            subtitulo = f"Você: {self.batedor_usuario.nome} ({self.batedor_usuario.ano})  |  ESC volta"
        self._texto_centralizado(titulo, 20, self.fonte_grande)
        self._texto_centralizado(subtitulo, 68, self.fonte_pequena)

        mouse = pygame.mouse.get_pos()
        for rect, jogador in self.botoes_menu:
            bloqueado = self.estado == self.MENU_MAQUINA and jogador is self.batedor_usuario
            if bloqueado:
                cor = CINZA_ESCURO
            elif rect.collidepoint(mouse):
                cor = VERDE_BOTAO_HOVER
            else:
                cor = VERDE_BOTAO
            pygame.draw.rect(self.tela, cor, rect, border_radius=6)
            nome = self.fonte_pequena.render(f"{jogador.nome} ({jogador.ano}) - {jogador.time}", True, BRANCO)
            status = self.fonte_pequena.render(f"P {jogador.precisao}  F {jogador.forca}", True, BRANCO)
            self.tela.blit(nome, (rect.x + 10, rect.y + 7))
            self.tela.blit(status, (rect.right - status.get_width() - 10, rect.y + 7))

    def _desenhar_campo(self):
        # Faixas do gramado
        for i, y in enumerate(range(0, ALTURA, 64)):
            cor = VERDE_CLARO if i % 2 == 0 else VERDE_ESCURO
            pygame.draw.rect(self.tela, cor, (0, y, LARGURA, 64))
        linha_fundo = self.gol.rect.bottom
        pygame.draw.line(self.tela, BRANCO, (0, linha_fundo), (LARGURA, linha_fundo), 3)
        # Grande área e pequena área
        pygame.draw.lines(self.tela, BRANCO, False,
                          [(110, linha_fundo), (110, 480), (790, 480), (790, linha_fundo)], 3)
        pygame.draw.lines(self.tela, BRANCO, False,
                          [(260, linha_fundo), (260, 380), (640, 380), (640, linha_fundo)], 3)
        # Marca do pênalti
        pygame.draw.circle(self.tela, BRANCO, (int(self.bola.inicio.x), int(self.bola.inicio.y) + 12), 5)

    def _desenhar_placar(self):
        pygame.draw.rect(self.tela, PRETO, (0, 0, LARGURA, 98))
        linhas = [("usuario", "Você", self.batedor_usuario, 10),
                  ("maquina", "Máquina", self.batedor_maquina, 40)]
        for lado, rotulo, jog, y in linhas:
            cor = AMARELO if lado == self.vez else BRANCO  # destaca quem está batendo
            texto = f"{rotulo}: {jog.nome} ({jog.ano})  P{jog.precisao} F{jog.forca}"
            self.tela.blit(self.fonte_pequena.render(texto, True, cor), (20, y))
            self._desenhar_bolinhas(self.cobrancas[lado], 480, y + 10)

        placar = self.fonte_grande.render(
            f"{self.placar('usuario')} x {self.placar('maquina')}", True, BRANCO)
        self.tela.blit(placar, placar.get_rect(center=(820, 35)))

        fase = "ALTERNADAS" if self.nas_alternadas() else f"Cobrança {self.numero_cobranca()} de {COBRANCAS_NORMAIS}"
        quem = "você bate" if self.vez == "usuario" else "a máquina bate"
        self.tela.blit(self.fonte_pequena.render(f"{fase}  |  Agora {quem}", True, AMARELO), (20, 72))

    def _desenhar_bolinhas(self, lista, x, y):
        """Verde = gol, vermelho = perdeu, cinza = ainda vai bater."""
        mostrar = max(COBRANCAS_NORMAIS, len(lista))
        inicio = max(0, mostrar - 10)  # nas alternadas mostra só as 10 últimas
        for pos, i in enumerate(range(inicio, mostrar)):
            if i < len(lista):
                cor = VERDE_GOL if lista[i] else VERMELHO
            else:
                cor = CINZA
            pygame.draw.circle(self.tela, cor, (x + pos * 24, y), 9)

    def _desenhar_fim(self):
        sombra = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        sombra.fill((0, 0, 0, 170))
        self.tela.blit(sombra, (0, 0))
        venceu = self.placar("usuario") > self.placar("maquina")
        titulo = "VOCÊ VENCEU!" if venceu else "A MÁQUINA VENCEU..."
        self._texto_centralizado(titulo, 220, self.fonte_grande, VERDE_GOL if venceu else VERMELHO)
        detalhe = " (nas alternadas)" if len(self.cobrancas["usuario"]) > COBRANCAS_NORMAIS else ""
        self._texto_centralizado(
            f"Placar final: {self.placar('usuario')} x {self.placar('maquina')}{detalhe}", 290, self.fonte)
        self._texto_centralizado("Clique ou aperte ENTER para uma nova disputa", 350, self.fonte_pequena)

    # Funções auxiliares de texto
    def _texto_centralizado(self, texto, y, fonte, cor=BRANCO):
        superficie = fonte.render(texto, True, cor)
        self.tela.blit(superficie, superficie.get_rect(midtop=(LARGURA // 2, y)))

    def _texto_com_fundo(self, texto, y, cor):
        superficie = self.fonte.render(texto, True, cor)
        caixa = superficie.get_rect(center=(LARGURA // 2, y)).inflate(30, 16)
        pygame.draw.rect(self.tela, PRETO, caixa, border_radius=8)
        self.tela.blit(superficie, superficie.get_rect(center=caixa.center))
