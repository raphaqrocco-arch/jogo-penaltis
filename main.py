"""
main.py
Arquivo que você executa para abrir o jogo:  python main.py
"""
import sys

import pygame

from gerenciador import ALTURA, LARGURA, JogoPenaltis


def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Disputa de Pênaltis - Artilheiros do Brasileirão")
    relogio = pygame.time.Clock()

    jogo = JogoPenaltis(tela)

    # Loop principal: eventos -> lógica -> desenho
    while jogo.rodando:
        for evento in pygame.event.get():
            jogo.tratar_evento(evento)
        jogo.atualizar()
        jogo.desenhar()
        pygame.display.flip()
        relogio.tick(60)  # 60 quadros por segundo

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
