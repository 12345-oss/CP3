# =============================================================
# Cadastro e Aprovação de Usuário
# Aula 06 — Diagramas de Atividades (com Swimlanes)
# Engenharia de Software | FIAP 2026
# =============================================================
# Implementa o fluxo modelado no Diagrama de Atividades:
#
# Swimlane USUÁRIO:
#   → Preenche formulário de cadastro
#   → Recebe confirmação ou rejeição
#
# Swimlane SISTEMA:
#   → Valida os campos do formulário
#   → Verifica duplicidade de e-mail/CPF
#   → Envia notificação ao administrador
#   → Notifica usuário do resultado
#
# Swimlane ADMINISTRADOR:
#   → Analisa solicitação
#   → Aprova ou rejeita o cadastro
# =============================================================

import re
from datetime import datetime
from enum import Enum


# ── Enumeração de estados (baseada no diagrama de atividades) ─

class StatusCadastro(Enum):
    PENDENTE   = "🟡 Pendente"
    APROVADO   = "🟢 Aprovado"
    REJEITADO  = "🔴 Rejeitado"
    CANCELADO  = "⚪ Cancelado"


# ── Entidade SolicitacaoCadastro ─────────────────────────────

class SolicitacaoCadastro:
    """Representa uma solicitação de cadastro no sistema."""

    _contador = 1000  # ID sequencial simulado

    def __init__(self, nome: str, email: str, cpf: str, perfil: str, senha: str):
        SolicitacaoCadastro._contador += 1
        self.id = SolicitacaoCadastro._contador
        self.nome = nome
        self.email = email
        self.cpf = cpf
        self.perfil = perfil  # "aluno", "professor", "funcionario"
        self.senha = senha
        self.status = StatusCadastro.PENDENTE
        self.data_solicitacao = datetime.now().strftime("%d/%m/%Y %H:%M")
        self.motivo_rejeicao: str | None = None

    def __str__(self) -> str:
        return (
            f"\n  ┌─ Solicitação #{self.id} ────────────────────\n"
            f"  │  Nome    : {self.nome}\n"
            f"  │  E-mail  : {self.email}\n"
            f"  │  CPF     : {self.cpf}\n"
            f"  │  Perfil  : {self.perfil.capitalize()}\n"
            f"  │  Status  : {self.status.value}\n"
            f"  │  Data    : {self.data_solicitacao}\n"
            f"  └──────────────────────────────────────"
        )


# ── Swimlane SISTEMA: Validações ─────────────────────────────

class ValidadorCadastro:
    """Lógica de validação — responsabilidade do SISTEMA."""

    CPF_CADASTRADOS = {"111.222.333-44", "555.666.777-88"}  # Base simulada
    EMAILS_CADASTRADOS = {"admin@fiap.com.br", "prof@fiap.com.br"}

    @staticmethod
    def validar_nome(nome: str) -> tuple[bool, str]:
        if len(nome.strip()) < 3:
            return False, "Nome deve ter ao menos 3 caracteres."
        if not all(c.isalpha() or c.isspace() for c in nome):
            return False, "Nome deve conter apenas letras."
        return True, ""

    @staticmethod
    def validar_email(email: str) -> tuple[bool, str]:
        padrao = r"^[\w\.-]+@[\w\.-]+\.\w{2,4}$"
        if not re.match(padrao, email):
            return False, "Formato de e-mail inválido."
        if email in ValidadorCadastro.EMAILS_CADASTRADOS:
            return False, "E-mail já cadastrado no sistema."
        return True, ""

    @staticmethod
    def validar_cpf(cpf: str) -> tuple[bool, str]:
        # Aceita formato XXX.XXX.XXX-XX
        padrao = r"^\d{3}\.\d{3}\.\d{3}-\d{2}$"
        if not re.match(padrao, cpf):
            return False, "CPF deve estar no formato XXX.XXX.XXX-XX."
        if cpf in ValidadorCadastro.CPF_CADASTRADOS:
            return False, "CPF já cadastrado no sistema."
        return True, ""

    @staticmethod
    def validar_senha(senha: str) -> tuple[bool, str]:
        if len(senha) < 8:
            return False, "Senha deve ter ao menos 8 caracteres."
        if not any(c.isdigit() for c in senha):
            return False, "Senha deve conter ao menos um número."
        if not any(c.isupper() for c in senha):
            return False, "Senha deve conter ao menos uma letra maiúscula."
        return True, ""

    @staticmethod
    def validar_perfil(perfil: str) -> tuple[bool, str]:
        perfis_validos = ["aluno", "professor", "funcionario"]
        if perfil.lower() not in perfis_validos:
            return False, f"Perfil inválido. Opções: {', '.join(perfis_validos)}"
        return True, ""

    @classmethod
    def validar_formulario(cls, dados: dict) -> list[str]:
        """Executa todas as validações e retorna lista de erros."""
        erros = []
        validacoes = [
            cls.validar_nome(dados.get("nome", "")),
            cls.validar_email(dados.get("email", "")),
            cls.validar_cpf(dados.get("cpf", "")),
            cls.validar_senha(dados.get("senha", "")),
            cls.validar_perfil(dados.get("perfil", "")),
        ]
        for ok, msg in validacoes:
            if not ok:
                erros.append(msg)
        return erros


# ── Swimlane SISTEMA: Gerenciador de Cadastros ───────────────

class SistemaCadastro:
    """Gerencia o ciclo de vida das solicitações."""

    def __init__(self):
        self.fila_pendentes: list[SolicitacaoCadastro] = []
        self.todos_cadastros: list[SolicitacaoCadastro] = []

    def receber_solicitacao(self, dados: dict) -> SolicitacaoCadastro | None:
        """Swimlane SISTEMA: recebe e valida o formulário do usuário."""
        print("\n  ── [SISTEMA] Validando formulário...")
        erros = ValidadorCadastro.validar_formulario(dados)

        if erros:
            print("  ✗ Formulário inválido. Corrija os erros abaixo:")
            for erro in erros:
                print(f"    • {erro}")
            return None

        solicitacao = SolicitacaoCadastro(
            nome=dados["nome"],
            email=dados["email"],
            cpf=dados["cpf"],
            perfil=dados["perfil"],
            senha=dados["senha"],
        )
        self.fila_pendentes.append(solicitacao)
        self.todos_cadastros.append(solicitacao)

        print(f"  ✔ Formulário válido. Solicitação #{solicitacao.id} criada.")
        print(f"  ✉  Notificação enviada ao administrador.")
        return solicitacao

    def aprovar(self, solicitacao_id: int) -> bool:
        """Swimlane ADMINISTRADOR: aprova a solicitação."""
        sol = self._buscar_pendente(solicitacao_id)
        if not sol:
            return False
        sol.status = StatusCadastro.APROVADO
        self.fila_pendentes.remove(sol)
        print(f"\n  ✔ Solicitação #{sol.id} APROVADA.")
        print(f"  ✉  {sol.nome} foi notificado(a) por e-mail.")
        return True

    def rejeitar(self, solicitacao_id: int, motivo: str) -> bool:
        """Swimlane ADMINISTRADOR: rejeita a solicitação."""
        sol = self._buscar_pendente(solicitacao_id)
        if not sol:
            return False
        sol.status = StatusCadastro.REJEITADO
        sol.motivo_rejeicao = motivo
        self.fila_pendentes.remove(sol)
        print(f"\n  ✗ Solicitação #{sol.id} REJEITADA.")
        print(f"  Motivo: {motivo}")
        print(f"  ✉  {sol.nome} foi notificado(a) por e-mail.")
        return True

    def _buscar_pendente(self, solicitacao_id: int) -> SolicitacaoCadastro | None:
        sol = next((s for s in self.fila_pendentes if s.id == solicitacao_id), None)
        if not sol:
            print(f"  ✗ Solicitação #{solicitacao_id} não encontrada na fila.")
        return sol


# ── Interface CLI ─────────────────────────────────────────────

def coletar_dados_usuario() -> dict:
    """Swimlane USUÁRIO: preenche o formulário de cadastro."""
    print("\n  ── Formulário de Cadastro ──")
    return {
        "nome":   input("  Nome completo   : ").strip(),
        "email":  input("  E-mail          : ").strip(),
        "cpf":    input("  CPF (XXX.XXX.XXX-XX): ").strip(),
        "perfil": input("  Perfil (aluno/professor/funcionario): ").strip(),
        "senha":  input("  Senha           : ").strip(),
    }


def painel_admin(sistema: SistemaCadastro) -> None:
    """Painel do Administrador para aprovar/rejeitar cadastros."""
    print("\n" + "=" * 50)
    print("  🔐  Painel do Administrador")
    print("=" * 50)

    if not sistema.fila_pendentes:
        print("  Nenhuma solicitação pendente.")
        return

    print(f"  {len(sistema.fila_pendentes)} solicitação(ões) aguardando análise:\n")
    for sol in sistema.fila_pendentes:
        print(sol)

    try:
        sol_id = int(input("\n  ID da solicitação a analisar: "))
        acao = input("  Ação [A]provar / [R]ejeitar: ").strip().upper()

        if acao == "A":
            sistema.aprovar(sol_id)
        elif acao == "R":
            motivo = input("  Motivo da rejeição: ").strip()
            sistema.rejeitar(sol_id, motivo)
        else:
            print("  ✗ Ação inválida.")
    except ValueError:
        print("  ✗ Entrada inválida.")


def main():
    print("=" * 55)
    print("   Sistema de Cadastro e Aprovação de Usuários")
    print("   Aula 06 | Diagramas de Atividades | FIAP 2026")
    print("=" * 55)

    sistema = SistemaCadastro()

    while True:
        print("\n  ── Menu Principal ──")
        print("  [1] Novo cadastro (Swimlane: Usuário)")
        print("  [2] Painel do admin (Swimlane: Administrador)")
        print("  [3] Ver todos os cadastros")
        print("  [0] Sair")

        opcao = input("\n  Opção: ").strip()

        if opcao == "0":
            print("\n  Sistema encerrado.")
            break
        elif opcao == "1":
            dados = coletar_dados_usuario()
            sol = sistema.receber_solicitacao(dados)
            if sol:
                print(sol)
        elif opcao == "2":
            painel_admin(sistema)
        elif opcao == "3":
            if not sistema.todos_cadastros:
                print("  Nenhum cadastro registrado.")
            for s in sistema.todos_cadastros:
                print(s)
        else:
            print("  ✗ Opção inválida.")


if __name__ == "__main__":
    main()
