# ⚽ Disputa de Pênaltis: Artilheiros do Brasileirão

Jogo de pênaltis feito em Python com Pygame, usando Orientação a Objetos.
O usuário escolhe um dos 25 artilheiros do Brasileirão (2001 a 2025) para ele e outro para a máquina. Os dois disputam uma série de pênaltis: 5 cobranças para cada lado e, se empatar, alternadas.

## Plano do trabalho

- **O que quero aprender:** desenvolvimento de jogos em Python com Pygame, lógica de estados (menu, jogo, fim de jogo) e animação.
- **Problema abordado:** criar um jogo de disputa de pênaltis que use Orientação a Objetos para organizar as entidades (Jogador, Goleiro, Bola, Gol e o gerenciador do jogo) e probabilidades baseadas nos atributos dos atletas.
- **Ferramentas:** Python, Pygame, Mermaid (diagrama de classes), Git e GitHub.
- **Resultado esperado:** um jogo funcional em que o usuário escolhe o seu batedor e o batedor da máquina entre 25 artilheiros, cada um com precisão e força próprias. Na vez de bater, o usuário escolhe um dos 5 cantos do gol; na vez da máquina, ele é o goleiro e escolhe onde pular. São 5 cobranças para cada lado e alternadas em caso de empate.

## Como executar

```bash
pip install pygame-ce
python main.py
```

## Como jogar

1. Escolha o **seu** batedor.
2. Escolha o batedor da **máquina** (não pode ser o mesmo).
3. Na sua vez, clique em um dos 5 alvos (ou teclas **1 a 5**) para chutar:
   1 = esquerda superior, 2 = direita superior, 3 = meio, 4 = esquerda inferior, 5 = direita inferior.
4. Na vez da máquina, você é o goleiro (camisa azul): escolha o canto para pular.
5. São 5 cobranças para cada lado, alternando, e você bate primeiro. A disputa acaba antes se um lado não puder mais alcançar o outro.
6. Se empatar depois das 5, vem as **alternadas**: uma cobrança para cada lado até um marcar e o outro não.
7. **ESC** volta para o menu (no primeiro menu, ESC fecha o jogo).

## Regras de precisão e força

As regras valem igual para você e para a máquina:

1. **Precisão** = 65 + gols marcados no campeonato (máximo 99). É a chance de a bola ir exatamente onde o batedor mirou. Com precisão 90, a bola vai no alvo em 90% das vezes e é isolada (vai pra fora) em 10%.
2. Se a bola foi no alvo e o goleiro pulou no **canto errado**, é gol.
3. Se o goleiro pulou no **canto certo**, a **força** decide. Chance de defesa = `reflexo do goleiro (70) - (força - 70)`. Exemplo: força 82 dá 58% de defesa; força 98 (Hulk) dá só 42%.
4. A máquina chuta e pula em cantos sorteados (20% de chance para cada canto).

## Estrutura dos arquivos

```
jogo-penaltis/
├── jogadores.py     # Classe Jogador + dicionário dos artilheiros
├── entidades.py     # Classes Gol, Goleiro e Bola
├── gerenciador.py   # Classe JogoPenaltis (estados, placar e regras)
├── main.py          # Abre a janela e roda o loop do jogo
└── README.md
```

## Diagrama de classes

```mermaid
classDiagram
    class JogoPenaltis {
        +list jogadores
                +Gol gol
        +Goleiro goleiro
        +Bola bola
        +Jogador batedor_usuario
        +Jogador batedor_maquina
        +dict cobrancas
        +str vez
        +str estado
        +calcular_resultado(batedor, canto_chute, canto_goleiro) str
        +executar_cobranca(canto)
        +disputa_decidida() bool
        +tratar_evento(evento)
        +atualizar()
        +desenhar()
    }
    class Jogador {
        +str nome
        +int ano
        +int gols
        +str time
        +str estado
        +int precisao
        +int forca
    }
    class Gol {
        +Rect rect
        +dict cantos
        +canto_clicado(pos) str
        +ponto_fora(canto) tuple
        +desenhar(tela)
    }
    class Goleiro {
        +int reflexo
        +str canto_escolhido
        +pular_para(canto)
        +sortear_canto() str
        +consegue_defender(jogador) bool
        +mover()
        +desenhar(tela)
    }
    class Bola {
        +Vector2 posicao
        +Vector2 destino
        +float progresso
        +chutar(destino)
        +mover()
        +chegou() bool
        +desenhar(tela)
    }

    JogoPenaltis --> "25" Jogador : gerencia
    JogoPenaltis --> Gol : usa
    JogoPenaltis --> Goleiro : enfrenta
    JogoPenaltis --> Bola : controla
    Goleiro --> Gol : defende
```
