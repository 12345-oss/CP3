# =============================================================
# Sistema de Streaming — Implementação em Python
# Aula 08 — Diagramas de Classes
# Engenharia de Software | FIAP 2026
# =============================================================
# Implementa as classes modeladas no Diagrama UML:
#
#  Conteudo (abstract)
#  ├── Filme       (herança)
#  └── Serie       (herança)
#       └── Episodio (composição)
#
#  Usuario
#  ├── Assinatura  (associação)
#  ├── Perfil      (composição — até 5 perfis)
#  └── Historico   (associação)
#
#  Player          (associação com Conteudo e Perfil)
#  Recomendacao    (dependência de Historico)
# =============================================================

from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from enum import Enum
from typing import Optional
import random


# ── Enumerações ───────────────────────────────────────────────

class PlanoAssinatura(Enum):
    BASICO    = ("Básico",    1,  "HD",   29.90)
    STANDARD  = ("Standard", 2,  "Full HD", 49.90)
    PREMIUM   = ("Premium",  4,  "4K Ultra HD", 69.90)

    def __init__(self, nome, max_telas, qualidade, preco):
        self.nome = nome
        self.max_telas = max_telas
        self.qualidade = qualidade
        self.preco = preco

class Genero(Enum):
    ACAO      = "Ação"
    COMEDIA   = "Comédia"
    DRAMA     = "Drama"
    TERROR    = "Terror"
    FICCAO    = "Ficção Científica"
    DOCUMENTARIO = "Documentário"
    ANIMACAO  = "Animação"


# ── Hierarquia de Conteúdo ────────────────────────────────────

class Conteudo(ABC):
    """Classe abstrata base — Diagrama de Classes: entidade pai."""

    def __init__(self, titulo: str, genero: Genero, ano: int,
                 classificacao: str, nota: float):
        self.id = id(self)
        self.titulo = titulo
        self.genero = genero
        self.ano = ano
        self.classificacao = classificacao  # "Livre", "10", "12", "14", "16", "18"
        self.nota = nota  # 0.0 a 10.0

    @abstractmethod
    def duracao_total(self) -> int:
        """Retorna duração total em minutos."""
        pass

    @abstractmethod
    def tipo(self) -> str:
        pass

    def __str__(self) -> str:
        return (f"{self.tipo()} | {self.titulo} ({self.ano}) "
                f"| ⭐ {self.nota:.1f} | {self.genero.value} | {self.classificacao}+")


class Filme(Conteudo):
    """Herança de Conteudo — representa um longa-metragem."""

    def __init__(self, titulo: str, genero: Genero, ano: int,
                 classificacao: str, nota: float, duracao_min: int, diretor: str):
        super().__init__(titulo, genero, ano, classificacao, nota)
        self._duracao_min = duracao_min
        self.diretor = diretor

    def duracao_total(self) -> int:
        return self._duracao_min

    def tipo(self) -> str:
        return "🎬 Filme"

    def __str__(self) -> str:
        return super().__str__() + f" | {self._duracao_min}min | Dir: {self.diretor}"


class Episodio:
    """Composição de Serie — cada episódio pertence a uma série."""

    def __init__(self, numero: int, titulo: str, duracao_min: int):
        self.numero = numero
        self.titulo = titulo
        self.duracao_min = duracao_min


class Serie(Conteudo):
    """Herança de Conteudo — composta por temporadas e episódios."""

    def __init__(self, titulo: str, genero: Genero, ano: int,
                 classificacao: str, nota: float, criador: str):
        super().__init__(titulo, genero, ano, classificacao, nota)
        self.criador = criador
        self.temporadas: dict[int, list[Episodio]] = {}

    def adicionar_temporada(self, numero: int, episodios: list[Episodio]) -> None:
        self.temporadas[numero] = episodios

    def duracao_total(self) -> int:
        return sum(ep.duracao_min for eps in self.temporadas.values() for ep in eps)

    def total_episodios(self) -> int:
        return sum(len(eps) for eps in self.temporadas.values())

    def tipo(self) -> str:
        return "📺 Série"

    def __str__(self) -> str:
        return (super().__str__() +
                f" | {len(self.temporadas)} temp. | {self.total_episodios()} eps.")


# ── Assinatura e Perfil ───────────────────────────────────────

class Assinatura:
    """Associação entre Usuario e PlanoAssinatura."""

    def __init__(self, plano: PlanoAssinatura):
        self.plano = plano
        self.data_inicio = datetime.now()
        self.data_renovacao = datetime.now() + timedelta(days=30)
        self.ativa = True

    def renovar(self) -> None:
        self.data_renovacao += timedelta(days=30)
        print(f"  ✔ Assinatura renovada até {self.data_renovacao.strftime('%d/%m/%Y')}.")

    def __str__(self) -> str:
        return (f"Plano {self.plano.nome} | R$ {self.plano.preco:.2f}/mês | "
                f"Qualidade: {self.plano.qualidade} | "
                f"Telas: {self.plano.max_telas}")


class Perfil:
    """Composição de Usuario — cada conta tem até 5 perfis."""

    def __init__(self, nome: str, infantil: bool = False):
        self.nome = nome
        self.infantil = infantil
        self.historico: list[dict] = []  # conteúdos assistidos
        self.lista: list[Conteudo] = []  # "Minha Lista"

    def registrar_reproducao(self, conteudo: Conteudo, progresso: int) -> None:
        entrada = next((h for h in self.historico if h["id"] == conteudo.id), None)
        if entrada:
            entrada["progresso"] = progresso
            entrada["ultima_vez"] = datetime.now().strftime("%d/%m/%Y %H:%M")
        else:
            self.historico.append({
                "id": conteudo.id,
                "titulo": conteudo.titulo,
                "tipo": conteudo.tipo(),
                "genero": conteudo.genero,
                "progresso": progresso,
                "ultima_vez": datetime.now().strftime("%d/%m/%Y %H:%M"),
            })

    def adicionar_lista(self, conteudo: Conteudo) -> None:
        if not any(c.id == conteudo.id for c in self.lista):
            self.lista.append(conteudo)
            print(f"  ✔ '{conteudo.titulo}' adicionado à Minha Lista.")
        else:
            print("  Já está na sua lista.")

    def __str__(self) -> str:
        tipo = "👶 Infantil" if self.infantil else "👤 Padrão"
        return f"{self.nome} ({tipo}) | {len(self.historico)} títulos assistidos"


# ── Usuario ───────────────────────────────────────────────────

class Usuario:
    """Entidade central — associa Assinatura, Perfis e Histórico."""

    MAX_PERFIS = 5

    def __init__(self, email: str, nome: str, plano: PlanoAssinatura):
        self.email = email
        self.nome = nome
        self.assinatura = Assinatura(plano)
        self.perfis: list[Perfil] = [Perfil(nome)]  # perfil padrão criado automaticamente
        self.perfil_ativo: Optional[Perfil] = self.perfis[0]

    def criar_perfil(self, nome: str, infantil: bool = False) -> bool:
        if len(self.perfis) >= self.MAX_PERFIS:
            print(f"  ✗ Limite de {self.MAX_PERFIS} perfis atingido.")
            return False
        self.perfis.append(Perfil(nome, infantil))
        print(f"  ✔ Perfil '{nome}' criado.")
        return True

    def selecionar_perfil(self, nome: str) -> bool:
        perfil = next((p for p in self.perfis if p.nome.lower() == nome.lower()), None)
        if perfil:
            self.perfil_ativo = perfil
            print(f"  ✔ Perfil '{perfil.nome}' selecionado.")
            return True
        print("  ✗ Perfil não encontrado.")
        return False


# ── Player ────────────────────────────────────────────────────

class Player:
    """Reproduz conteúdo e atualiza o histórico do perfil ativo."""

    def reproduzir(self, conteudo: Conteudo, perfil: Perfil,
                   qualidade: str = "Full HD") -> None:
        print(f"\n  ▶  Reproduzindo: {conteudo.titulo}")
        print(f"     Qualidade  : {qualidade}")
        print(f"     Perfil     : {perfil.nome}")
        print(f"     Duração    : {conteudo.duracao_total()} min")

        # Simula progresso (0 a 100%)
        progresso = random.randint(5, 100)
        perfil.registrar_reproducao(conteudo, progresso)

        if progresso == 100:
            print(f"     Status     : ✔ Concluído")
        else:
            print(f"     Status     : ⏸ Pausado em {progresso}%")


# ── Motor de Recomendação ─────────────────────────────────────

class Recomendacao:
    """Gera recomendações baseadas no histórico do perfil (dependência)."""

    @staticmethod
    def recomendar(perfil: Perfil, catalogo: list[Conteudo], n: int = 3) -> list[Conteudo]:
        if not perfil.historico:
            return random.sample(catalogo, min(n, len(catalogo)))

        # Identifica gêneros favoritos
        generos_vistos = [h["genero"] for h in perfil.historico]
        genero_favorito = max(set(generos_vistos), key=generos_vistos.count)

        ids_vistos = {h["id"] for h in perfil.historico}
        candidatos = [c for c in catalogo if c.genero == genero_favorito and c.id not in ids_vistos]

        if len(candidatos) < n:
            outros = [c for c in catalogo if c.id not in ids_vistos and c not in candidatos]
            candidatos += random.sample(outros, min(n - len(candidatos), len(outros)))

        return candidatos[:n]


# ── Catálogo e execução ───────────────────────────────────────

def montar_catalogo() -> list[Conteudo]:
    catalogo = [
        Filme("Interestelar",         Genero.FICCAO,  2014, "12", 9.3, 169, "Christopher Nolan"),
        Filme("O Poderoso Chefão",    Genero.DRAMA,   1972, "14", 9.2, 175, "Francis Ford Coppola"),
        Filme("Parasita",             Genero.DRAMA,   2019, "16", 9.0, 132, "Bong Joon-ho"),
        Filme("Mulher-Maravilha",     Genero.ACAO,    2017, "12", 8.3, 141, "Patty Jenkins"),
        Filme("Shrek",                Genero.ANIMACAO, 2001, "Livre", 7.9, 90, "Andrew Adamson"),
    ]

    got = Serie("Game of Thrones", Genero.ACAO, 2011, "18", 9.2, "D.B. Weiss")
    got.adicionar_temporada(1, [Episodio(i, f"Episódio {i}", 58) for i in range(1, 11)])
    got.adicionar_temporada(2, [Episodio(i, f"Episódio {i}", 56) for i in range(1, 11)])

    bb = Serie("Breaking Bad", Genero.DRAMA, 2008, "18", 9.5, "Vince Gilligan")
    bb.adicionar_temporada(1, [Episodio(i, f"Episódio {i}", 48) for i in range(1, 8)])
    bb.adicionar_temporada(2, [Episodio(i, f"Episódio {i}", 47) for i in range(1, 14)])

    st = Serie("Stranger Things", Genero.FICCAO, 2016, "14", 8.7, "Irmãos Duffer")
    st.adicionar_temporada(1, [Episodio(i, f"Episódio {i}", 52) for i in range(1, 9)])

    catalogo += [got, bb, st]
    return catalogo


def exibir_catalogo(catalogo: list[Conteudo]) -> None:
    print(f"\n  {'─'*60}")
    print(f"  {'Catálogo de Conteúdos'}")
    print(f"  {'─'*60}")
    for c in catalogo:
        print(f"  {c}")
    print(f"  {'─'*60}")


def main():
    print("=" * 60)
    print("   🎬  Sistema de Streaming — Simulador")
    print("   Aula 08 | Diagramas de Classes | FIAP 2026")
    print("=" * 60)

    catalogo = montar_catalogo()
    player = Player()

    # Cria usuário demo
    usuario = Usuario("ana@email.com", "Ana Lima", PlanoAssinatura.PREMIUM)
    usuario.criar_perfil("Ana Lima Jr.", infantil=True)

    print(f"\n  👤 Usuário: {usuario.nome}")
    print(f"  📦 Assinatura: {usuario.assinatura}")

    while True:
        print(f"\n  Perfil ativo: {usuario.perfil_ativo.nome}")
        print("\n  ── Menu ──")
        print("  [1] Ver catálogo")
        print("  [2] Reproduzir conteúdo")
        print("  [3] Ver recomendações")
        print("  [4] Ver histórico")
        print("  [5] Adicionar à Minha Lista")
        print("  [6] Trocar perfil")
        print("  [7] Ver info da assinatura")
        print("  [0] Sair")

        op = input("\n  Opção: ").strip()

        if op == "0":
            print("\n  Até logo! 🎬")
            break
        elif op == "1":
            exibir_catalogo(catalogo)
        elif op == "2":
            exibir_catalogo(catalogo)
            try:
                idx = int(input("  Número do item (1 a ...): ")) - 1
                if 0 <= idx < len(catalogo):
                    player.reproduzir(catalogo[idx], usuario.perfil_ativo,
                                      usuario.assinatura.plano.qualidade)
                else:
                    print("  ✗ Índice inválido.")
            except ValueError:
                print("  ✗ Entrada inválida.")
        elif op == "3":
            recs = Recomendacao.recomendar(usuario.perfil_ativo, catalogo)
            print("\n  ⭐ Recomendados para você:")
            for r in recs:
                print(f"  • {r}")
        elif op == "4":
            hist = usuario.perfil_ativo.historico
            if not hist:
                print("  Nenhum conteúdo assistido ainda.")
            else:
                print(f"\n  Histórico de {usuario.perfil_ativo.nome}:")
                for h in hist:
                    print(f"  • {h['titulo']} | {h['progresso']}% | {h['ultima_vez']}")
        elif op == "5":
            exibir_catalogo(catalogo)
            try:
                idx = int(input("  Número do item: ")) - 1
                if 0 <= idx < len(catalogo):
                    usuario.perfil_ativo.adicionar_lista(catalogo[idx])
            except ValueError:
                print("  ✗ Entrada inválida.")
        elif op == "6":
            print("  Perfis disponíveis:")
            for p in usuario.perfis:
                print(f"  • {p}")
            nome = input("  Nome do perfil: ").strip()
            usuario.selecionar_perfil(nome)
        elif op == "7":
            print(f"\n  📦 {usuario.assinatura}")
        else:
            print("  ✗ Opção inválida.")


if __name__ == "__main__":
    main()
