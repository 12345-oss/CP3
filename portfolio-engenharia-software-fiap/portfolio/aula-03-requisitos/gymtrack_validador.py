# =============================================================
# GymTrack — Validador de Treino
# Aula 03 — Requisitos Funcionais vs. Não-Funcionais
# Engenharia de Software | FIAP 2026
# =============================================================
# Requisitos Funcionais implementados:
#   RF01 - Cadastrar exercício com nome, séries, repetições e descanso
#   RF02 - Validar os dados inseridos pelo usuário
#   RF03 - Exibir resumo do treino ao final
#   RF04 - Permitir múltiplos exercícios por treino
#
# Requisitos Não-Funcionais considerados:
#   RNF01 - Mensagens de erro claras (usabilidade)
#   RNF02 - Validação imediata de cada campo (desempenho/UX)
#   RNF03 - Código modular e comentado (manutenibilidade)
# =============================================================

# ── PARTE 1: Definição de exercícios válidos e validações ────

EXERCICIOS_VALIDOS = [
    "supino reto", "supino inclinado", "crucifixo",
    "agachamento", "leg press", "cadeira extensora",
    "puxada frontal", "remada curvada", "rosca direta",
    "triceps pulley", "desenvolvimento", "elevação lateral",
    "stiff", "mesa flexora", "panturrilha", "abdominal"
]

def validar_nome_exercicio(nome: str) -> bool:
    """RF01/RF02 - Verifica se o exercício está na lista permitida."""
    return nome.strip().lower() in EXERCICIOS_VALIDOS

def validar_series(series: int) -> bool:
    """RF02 - Séries devem estar entre 1 e 10."""
    return 1 <= series <= 10

def validar_repeticoes(reps: int) -> bool:
    """RF02 - Repetições devem estar entre 1 e 50."""
    return 1 <= reps <= 50

def validar_descanso(descanso: int) -> bool:
    """RF02 - Descanso em segundos deve ser entre 15 e 300."""
    return 15 <= descanso <= 300


# ── PARTE 2: Cadastro de exercício com tratamento de erros ──

def cadastrar_exercicio() -> dict | None:
    """
    RF01 - Coleta e valida os dados de um exercício.
    Retorna um dicionário com os dados ou None se cancelado.
    """
    print("\n" + "─" * 40)
    print("  Cadastro de Exercício")
    print("─" * 40)

    # Validação do nome
    while True:
        nome = input("  Nome do exercício (ou 'sair'): ").strip().lower()
        if nome == "sair":
            return None
        if validar_nome_exercicio(nome):
            break
        print(f"  ✗ Exercício inválido. Exemplos válidos: {', '.join(EXERCICIOS_VALIDOS[:4])}...")

    # Validação das séries
    while True:
        try:
            series = int(input("  Número de séries (1–10): "))
            if validar_series(series):
                break
            print("  ✗ Séries devem ser entre 1 e 10.")
        except ValueError:
            print("  ✗ Digite um número inteiro.")

    # Validação das repetições
    while True:
        try:
            reps = int(input("  Repetições por série (1–50): "))
            if validar_repeticoes(reps):
                break
            print("  ✗ Repetições devem ser entre 1 e 50.")
        except ValueError:
            print("  ✗ Digite um número inteiro.")

    # Validação do descanso
    while True:
        try:
            descanso = int(input("  Descanso entre séries em segundos (15–300): "))
            if validar_descanso(descanso):
                break
            print("  ✗ Descanso deve ser entre 15 e 300 segundos.")
        except ValueError:
            print("  ✗ Digite um número inteiro.")

    return {
        "nome": nome.title(),
        "series": series,
        "repeticoes": reps,
        "descanso": descanso
    }


# ── PARTE 3: Resumo do treino e execução principal ──────────

def exibir_resumo(treino: list[dict]) -> None:
    """RF03 - Exibe o resumo completo do treino cadastrado."""
    print("\n" + "=" * 50)
    print("         RESUMO DO TREINO — GymTrack")
    print("=" * 50)

    if not treino:
        print("  Nenhum exercício cadastrado.")
        return

    total_series = 0
    for i, ex in enumerate(treino, start=1):
        print(f"\n  [{i}] {ex['nome']}")
        print(f"       Séries      : {ex['series']}")
        print(f"       Repetições  : {ex['repeticoes']} por série")
        print(f"       Descanso    : {ex['descanso']}s entre séries")
        total_series += ex["series"]

    volume_total = sum(e["series"] * e["repeticoes"] for e in treino)
    print("\n" + "─" * 50)
    print(f"  Total de exercícios : {len(treino)}")
    print(f"  Total de séries     : {total_series}")
    print(f"  Volume total        : {volume_total} repetições")
    print("=" * 50)
    print("  Treino validado com sucesso! ✔")
    print("=" * 50)


def main():
    print("=" * 50)
    print("   GymTrack — Validador de Treino v1.0")
    print("   Aula 03 | Engenharia de Software | FIAP")
    print("=" * 50)
    print("\n  Cadastre seus exercícios.")
    print("  Digite 'sair' no nome para finalizar.\n")

    treino = []  # RF04 - lista de múltiplos exercícios

    while True:
        exercicio = cadastrar_exercicio()
        if exercicio is None:
            break
        treino.append(exercicio)
        print(f"\n  ✔ '{exercicio['nome']}' adicionado ao treino!")

        continuar = input("\n  Adicionar outro exercício? (s/n): ").strip().lower()
        if continuar != "s":
            break

    exibir_resumo(treino)


if __name__ == "__main__":
    main()
