"""
jogadores.py
Classe Jogador + dados dos artilheiros do Brasileirão (2001 a 2025).
"""


class Jogador:
    """Representa um batedor de pênalti."""

    def __init__(self, nome, ano, gols, time, estado, forca):
        self.nome = nome
        self.ano = ano
        self.gols = gols
        self.time = time
        self.estado = estado
        # Precisão = 65 + gols na temporada (no máximo 99)
        self.precisao = min(65 + gols, 99)
        self.forca = forca  # 0 a 100

    def __str__(self):
        return f"{self.nome} ({self.ano}) | Precisão: {self.precisao} | Força: {self.forca}"


# Artilheiros por ano. Acrescentei a chave 'forca' em cada um
# e deixei 'gols' como número (int) para poder fazer contas.
ARTILHEIROS = {
    2001: {"nome": "Romário", "gols": 21, "time": "Vasco", "estado": "RJ", "forca": 82},
    2002: {"nome": "Luis Fabiano", "gols": 19, "time": "São Paulo", "estado": "SP", "forca": 88},
    2003: {"nome": "Dimba", "gols": 31, "time": "Goiás", "estado": "GO", "forca": 80},
    2004: {"nome": "Washington", "gols": 34, "time": "Furacão", "estado": "PR", "forca": 90},
    2005: {"nome": "Romário", "gols": 22, "time": "Vasco", "estado": "RJ", "forca": 80},
    2006: {"nome": "Souza", "gols": 17, "time": "Goiás", "estado": "GO", "forca": 83},
    2007: {"nome": "Josiel", "gols": 20, "time": "Paraná", "estado": "PR", "forca": 79},
    2008: {"nome": "Washington", "gols": 21, "time": "Fluminense", "estado": "RJ", "forca": 89},
    2009: {"nome": "Adriano Imperador", "gols": 19, "time": "Varmengo", "estado": "RJ", "forca": 99},
    2010: {"nome": "Jonas", "gols": 23, "time": "Grêmio", "estado": "RS", "forca": 81},
    2011: {"nome": "Borges", "gols": 23, "time": "Santos", "estado": "SP", "forca": 84},
    2012: {"nome": "Fred", "gols": 20, "time": "Fluminense", "estado": "RJ", "forca": 85},
    2013: {"nome": "Éderson", "gols": 21, "time": "Furacão", "estado": "PR", "forca": 86},
    2014: {"nome": "Fred", "gols": 18, "time": "Fluminense", "estado": "RJ", "forca": 84},
    2015: {"nome": "Ricardo Oliveira", "gols": 20, "time": "Santos", "estado": "SP", "forca": 82},
    2016: {"nome": "Willian Pottker", "gols": 14, "time": "Ponte Preta", "estado": "SP", "forca": 85},
    2017: {"nome": "Henrique Dourado", "gols": 18, "time": "Fluminense", "estado": "RJ", "forca": 83},
    2018: {"nome": "Gabigol", "gols": 18, "time": "Santos", "estado": "SP", "forca": 84},
    2019: {"nome": "Gabigol", "gols": 25, "time": "Varmengo", "estado": "RJ", "forca": 87},
    2020: {"nome": "Luciano", "gols": 18, "time": "São Paulo", "estado": "SP", "forca": 82},
    2021: {"nome": "Hulk", "gols": 19, "time": "Galo", "estado": "MG", "forca": 98},
    2022: {"nome": "Cano", "gols": 27, "time": "Fluminense", "estado": "RJ", "forca": 83},
    2023: {"nome": "Paulinho", "gols": 20, "time": "Galo", "estado": "MG", "forca": 84},
    2024: {"nome": "Yuri Alberto", "gols": 15, "time": "Corinthians", "estado": "SP", "forca": 86},
    2025: {"nome": "Kaio Jorge", "gols": 21, "time": "Cruzeiro", "estado": "MG", "forca": 82},
}


def criar_lista_jogadores():
    """Transforma o dicionário ARTILHEIROS em uma lista de objetos Jogador."""
    lista = []
    for ano, dados in ARTILHEIROS.items():
        lista.append(
            Jogador(
                nome=dados["nome"],
                ano=ano,
                gols=int(dados["gols"]),
                time=dados["time"],
                estado=dados["estado"],
                forca=dados["forca"],
            )
        )
    return lista


# Teste rápido: rode "python jogadores.py" para ver a lista no terminal
if __name__ == "__main__":
    for jogador in criar_lista_jogadores():
        print(jogador)
