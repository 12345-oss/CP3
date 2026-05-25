# =============================================================
# Biblioteca Digital — Implementação em Python
# Aula 05 — UML e Casos de Uso
# Engenharia de Software | FIAP 2026
# =============================================================
# Implementa os Casos de Uso modelados no diagrama UML:
#   UC01 - Cadastrar Usuário
#   UC02 - Buscar Livro
#   UC03 - Realizar Empréstimo
#   UC04 - Devolver Livro
#   UC05 - Consultar Histórico de Empréstimos
# Atores: Usuário (leitor) | Administrador (bibliotecário)
# =============================================================

from datetime import datetime, timedelta


# ── PARTE 1: Entidades do sistema ────────────────────────────

class Livro:
    """Entidade Livro conforme diagrama de casos de uso."""

    def __init__(self, isbn: str, titulo: str, autor: str, ano: int, quantidade: int = 3):
        self.isbn = isbn
        self.titulo = titulo
        self.autor = autor
        self.ano = ano
        self.quantidade_total = quantidade
        self.quantidade_disponivel = quantidade

    def esta_disponivel(self) -> bool:
        return self.quantidade_disponivel > 0

    def emprestar(self) -> bool:
        if self.esta_disponivel():
            self.quantidade_disponivel -= 1
            return True
        return False

    def devolver(self) -> None:
        if self.quantidade_disponivel < self.quantidade_total:
            self.quantidade_disponivel += 1

    def __str__(self) -> str:
        status = "✔ Disponível" if self.esta_disponivel() else "✗ Indisponível"
        return (f"  ISBN: {self.isbn}\n"
                f"  Título: {self.titulo}\n"
                f"  Autor: {self.autor}\n"
                f"  Ano: {self.ano}\n"
                f"  Status: {status} ({self.quantidade_disponivel}/{self.quantidade_total} cópias)")


class Usuario:
    """Entidade Usuário (ator Leitor no diagrama de casos de uso)."""

    def __init__(self, matricula: str, nome: str, email: str):
        self.matricula = matricula
        self.nome = nome
        self.email = email
        self.emprestimos_ativos: list[dict] = []
        self.historico: list[dict] = []

    def tem_emprestimo_ativo(self, isbn: str) -> bool:
        return any(e["isbn"] == isbn and e["devolvido"] is False for e in self.emprestimos_ativos)

    def __str__(self) -> str:
        return f"{self.nome} (Matrícula: {self.matricula})"


# ── PARTE 2: Casos de uso — Empréstimo e Devolução ──────────

class BibliotecaDigital:
    """Sistema central que orquestra todos os casos de uso."""

    LIMITE_EMPRESTIMOS = 3
    PRAZO_DEVOLUCAO_DIAS = 14

    def __init__(self):
        self.acervo: dict[str, Livro] = {}
        self.usuarios: dict[str, Usuario] = {}
        self._popular_acervo()
        self._popular_usuarios()

    def _popular_acervo(self):
        """Acervo inicial da Biblioteca Digital."""
        livros = [
            Livro("978-85-7522-692-5", "Engenharia de Software",       "Ian Sommerville",     2019, 4),
            Livro("978-85-7608-850-1", "Padrões de Projeto (GoF)",     "Gamma et al.",        2000, 2),
            Livro("978-85-7522-369-6", "Código Limpo",                 "Robert C. Martin",    2009, 3),
            Livro("978-85-7522-285-9", "O Programador Pragmático",     "Hunt & Thomas",       2020, 2),
            Livro("978-65-5520-047-2", "Domain-Driven Design",         "Eric Evans",          2016, 1),
            Livro("978-85-7608-434-3", "Arquitetura Limpa",            "Robert C. Martin",    2018, 3),
            Livro("978-85-7522-548-5", "Refactoring",                  "Martin Fowler",       2018, 2),
        ]
        for livro in livros:
            self.acervo[livro.isbn] = livro

    def _popular_usuarios(self):
        """Usuários cadastrados inicialmente."""
        usuarios = [
            Usuario("RM00001", "Ana Paula Silva",    "ana.silva@fiap.com.br"),
            Usuario("RM00002", "Bruno Melo Costa",   "bruno.melo@fiap.com.br"),
            Usuario("RM00003", "Carla Ferreira",     "carla.ferreira@fiap.com.br"),
        ]
        for u in usuarios:
            self.usuarios[u.matricula] = u

    # ── UC01: Cadastrar Usuário ─────────────────────────────
    def cadastrar_usuario(self, matricula: str, nome: str, email: str) -> Usuario | None:
        if matricula in self.usuarios:
            print(f"  ✗ Matrícula {matricula} já cadastrada.")
            return None
        usuario = Usuario(matricula, nome, email)
        self.usuarios[matricula] = usuario
        print(f"  ✔ Usuário '{nome}' cadastrado com sucesso!")
        return usuario

    # ── UC02: Buscar Livro ──────────────────────────────────
    def buscar_livro(self, termo: str) -> list[Livro]:
        termo = termo.lower()
        resultados = [
            livro for livro in self.acervo.values()
            if termo in livro.titulo.lower() or termo in livro.autor.lower() or termo in livro.isbn
        ]
        return resultados

    # ── UC03: Realizar Empréstimo ───────────────────────────
    def realizar_emprestimo(self, matricula: str, isbn: str) -> bool:
        usuario = self.usuarios.get(matricula)
        livro = self.acervo.get(isbn)

        if not usuario:
            print("  ✗ Usuário não encontrado.")
            return False
        if not livro:
            print("  ✗ Livro não encontrado no acervo.")
            return False
        if len(usuario.emprestimos_ativos) >= self.LIMITE_EMPRESTIMOS:
            print(f"  ✗ Limite de {self.LIMITE_EMPRESTIMOS} empréstimos simultâneos atingido.")
            return False
        if usuario.tem_emprestimo_ativo(isbn):
            print("  ✗ Você já possui este livro emprestado.")
            return False
        if not livro.emprestar():
            print(f"  ✗ '{livro.titulo}' não possui cópias disponíveis no momento.")
            return False

        devolucao = datetime.now() + timedelta(days=self.PRAZO_DEVOLUCAO_DIAS)
        emprestimo = {
            "isbn": isbn,
            "titulo": livro.titulo,
            "data_emprestimo": datetime.now().strftime("%d/%m/%Y"),
            "data_devolucao": devolucao.strftime("%d/%m/%Y"),
            "devolvido": False,
        }
        usuario.emprestimos_ativos.append(emprestimo)
        usuario.historico.append(emprestimo)

        print(f"\n  ✔ Empréstimo realizado com sucesso!")
        print(f"  Livro     : {livro.titulo}")
        print(f"  Usuário   : {usuario.nome}")
        print(f"  Devolução : {devolucao.strftime('%d/%m/%Y')} (em {self.PRAZO_DEVOLUCAO_DIAS} dias)")
        return True

    # ── UC04: Devolver Livro ────────────────────────────────
    def devolver_livro(self, matricula: str, isbn: str) -> bool:
        usuario = self.usuarios.get(matricula)
        if not usuario:
            print("  ✗ Usuário não encontrado.")
            return False

        emprestimo = next(
            (e for e in usuario.emprestimos_ativos if e["isbn"] == isbn and not e["devolvido"]),
            None
        )
        if not emprestimo:
            print("  ✗ Empréstimo ativo não encontrado para este livro.")
            return False

        emprestimo["devolvido"] = True
        emprestimo["data_devolucao_real"] = datetime.now().strftime("%d/%m/%Y")
        usuario.emprestimos_ativos = [e for e in usuario.emprestimos_ativos if not e["devolvido"]]

        livro = self.acervo[isbn]
        livro.devolver()

        print(f"\n  ✔ Devolução registrada com sucesso!")
        print(f"  Livro   : {livro.titulo}")
        print(f"  Usuário : {usuario.nome}")
        return True


# ── PARTE 3: Interface de linha de comando ───────────────────

def menu_biblioteca(biblioteca: BibliotecaDigital) -> None:
    """Interface CLI para interação com o sistema."""
    print("=" * 55)
    print("   📚  Biblioteca Digital — FIAP")
    print("   Aula 05 | UML e Casos de Uso")
    print("=" * 55)

    while True:
        print("\n  ── Menu Principal ──")
        print("  [1] Buscar livro")
        print("  [2] Ver acervo completo")
        print("  [3] Realizar empréstimo")
        print("  [4] Devolver livro")
        print("  [5] Cadastrar usuário")
        print("  [6] Ver meus empréstimos")
        print("  [0] Sair")

        opcao = input("\n  Opção: ").strip()

        if opcao == "0":
            print("\n  Até logo! 📖")
            break

        elif opcao == "1":
            termo = input("  Buscar por título ou autor: ")
            resultados = biblioteca.buscar_livro(termo)
            if resultados:
                print(f"\n  {len(resultados)} resultado(s) encontrado(s):\n")
                for livro in resultados:
                    print(livro)
                    print()
            else:
                print("  Nenhum livro encontrado.")

        elif opcao == "2":
            print(f"\n  Acervo completo ({len(biblioteca.acervo)} títulos):\n")
            for livro in biblioteca.acervo.values():
                print(livro)
                print()

        elif opcao == "3":
            matricula = input("  Matrícula do usuário: ").strip()
            termo = input("  ISBN do livro: ").strip()
            biblioteca.realizar_emprestimo(matricula, termo)

        elif opcao == "4":
            matricula = input("  Matrícula do usuário: ").strip()
            isbn = input("  ISBN do livro a devolver: ").strip()
            biblioteca.devolver_livro(matricula, isbn)

        elif opcao == "5":
            matricula = input("  Nova matrícula (ex: RM00004): ").strip()
            nome = input("  Nome completo: ").strip()
            email = input("  E-mail: ").strip()
            biblioteca.cadastrar_usuario(matricula, nome, email)

        elif opcao == "6":
            matricula = input("  Matrícula: ").strip()
            usuario = biblioteca.usuarios.get(matricula)
            if not usuario:
                print("  ✗ Usuário não encontrado.")
            elif not usuario.emprestimos_ativos:
                print("  Nenhum empréstimo ativo no momento.")
            else:
                print(f"\n  Empréstimos ativos de {usuario.nome}:")
                for e in usuario.emprestimos_ativos:
                    print(f"  • {e['titulo']} — devolver até {e['data_devolucao']}")
        else:
            print("  ✗ Opção inválida.")


if __name__ == "__main__":
    sistema = BibliotecaDigital()
    menu_biblioteca(sistema)
