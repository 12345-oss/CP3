# =============================================================
# SRS do FIAP Marketplace — Simulação do Sistema
# Aula 04 — Documento SRS (Software Requirements Specification)
# Engenharia de Software | FIAP 2026
# =============================================================
# Baseado no documento SRS do FIAP Marketplace, este código
# implementa as principais funcionalidades especificadas,
# demonstrando como requisitos se traduzem em código.
#
# Funcionalidades do SRS implementadas:
#   UC01 - Visualizar catálogo de produtos
#   UC02 - Adicionar produto ao carrinho
#   UC03 - Remover produto do carrinho
#   UC04 - Finalizar compra com cálculo de total
#   UC05 - Aplicar cupom de desconto
# =============================================================

# ── PARTE 1: Modelagem do Catálogo e Carrinho ────────────────

# Catálogo de produtos do FIAP Marketplace (base de dados simulada)
CATALOGO = [
    {"id": 1, "nome": "Notebook Dell Inspiron 15",  "preco": 3299.99, "categoria": "Informática",  "estoque": 10},
    {"id": 2, "nome": "Monitor LG 24\" Full HD",      "preco":  899.90, "categoria": "Informática",  "estoque": 15},
    {"id": 3, "nome": "Teclado Mecânico Redragon",   "preco":  249.90, "categoria": "Periféricos",  "estoque": 30},
    {"id": 4, "nome": "Mouse Logitech MX Master 3",  "preco":  479.00, "categoria": "Periféricos",  "estoque": 20},
    {"id": 5, "nome": "Headset HyperX Cloud II",     "preco":  349.90, "categoria": "Áudio",        "estoque": 12},
    {"id": 6, "nome": "Webcam Logitech C920",        "preco":  399.00, "categoria": "Periféricos",  "estoque": 8},
    {"id": 7, "nome": "SSD Kingston 480GB",          "preco":  219.90, "categoria": "Armazenamento","estoque": 25},
    {"id": 8, "nome": "Cadeira Gamer ThunderX3",     "preco": 1199.00, "categoria": "Mobiliário",   "estoque": 5},
]

# Cupons de desconto válidos (SRS: RF-Desconto)
CUPONS = {
    "FIAP10": 0.10,   # 10% de desconto
    "BEMVINDO": 0.15, # 15% de desconto
    "TECH20": 0.20,   # 20% de desconto
}

carrinho: list[dict] = []


def exibir_catalogo() -> None:
    """UC01 - Exibe todos os produtos disponíveis no catálogo."""
    print("\n" + "=" * 62)
    print("   FIAP MARKETPLACE — Catálogo de Produtos")
    print("=" * 62)
    print(f"  {'ID':<4} {'Produto':<35} {'Preço':>10}  {'Estoque':>7}")
    print("  " + "─" * 58)
    for p in CATALOGO:
        disponivel = "✔" if p["estoque"] > 0 else "✗"
        print(f"  [{p['id']:<2}] {p['nome']:<35} R$ {p['preco']:>8.2f}  {disponivel} {p['estoque']} un.")
    print("=" * 62)


def adicionar_ao_carrinho(produto_id: int, quantidade: int = 1) -> bool:
    """UC02 - Adiciona produto ao carrinho com validação de estoque."""
    produto = next((p for p in CATALOGO if p["id"] == produto_id), None)

    if not produto:
        print(f"  ✗ Produto ID {produto_id} não encontrado.")
        return False

    if produto["estoque"] < quantidade:
        print(f"  ✗ Estoque insuficiente. Disponível: {produto['estoque']} unidades.")
        return False

    # Verifica se já está no carrinho
    item_existente = next((i for i in carrinho if i["id"] == produto_id), None)
    if item_existente:
        item_existente["quantidade"] += quantidade
    else:
        carrinho.append({
            "id": produto["id"],
            "nome": produto["nome"],
            "preco": produto["preco"],
            "quantidade": quantidade
        })

    produto["estoque"] -= quantidade
    print(f"  ✔ '{produto['nome']}' adicionado ao carrinho!")
    return True


def remover_do_carrinho(produto_id: int) -> bool:
    """UC03 - Remove produto do carrinho e restaura estoque."""
    global carrinho
    item = next((i for i in carrinho if i["id"] == produto_id), None)

    if not item:
        print("  ✗ Produto não encontrado no carrinho.")
        return False

    # Restaura o estoque
    produto = next(p for p in CATALOGO if p["id"] == produto_id)
    produto["estoque"] += item["quantidade"]

    carrinho = [i for i in carrinho if i["id"] != produto_id]
    print(f"  ✔ '{item['nome']}' removido do carrinho.")
    return True


def exibir_carrinho() -> float:
    """Exibe o carrinho atual e retorna o subtotal."""
    print("\n" + "─" * 55)
    print("   🛒  Seu Carrinho")
    print("─" * 55)

    if not carrinho:
        print("  Carrinho vazio.")
        return 0.0

    subtotal = 0.0
    for item in carrinho:
        total_item = item["preco"] * item["quantidade"]
        subtotal += total_item
        print(f"  • {item['nome']}")
        print(f"    {item['quantidade']}x R$ {item['preco']:.2f} = R$ {total_item:.2f}")

    print("─" * 55)
    print(f"  Subtotal: R$ {subtotal:.2f}")
    return subtotal


# ── PARTE 2: Finalização da compra e cupons de desconto ─────

def aplicar_cupom(subtotal: float) -> tuple[float, float]:
    """UC05 - Aplica cupom de desconto e retorna (desconto, total)."""
    cupom = input("\n  Possui cupom de desconto? (deixe vazio para pular): ").strip().upper()

    if not cupom:
        return 0.0, subtotal

    if cupom in CUPONS:
        percentual = CUPONS[cupom]
        desconto = subtotal * percentual
        total = subtotal - desconto
        print(f"  ✔ Cupom '{cupom}' aplicado! Desconto: {percentual*100:.0f}% (-R$ {desconto:.2f})")
        return desconto, total
    else:
        print("  ✗ Cupom inválido ou expirado.")
        return 0.0, subtotal


def finalizar_compra() -> None:
    """UC04 - Finaliza a compra com resumo completo."""
    if not carrinho:
        print("\n  ✗ Carrinho vazio. Adicione produtos antes de finalizar.")
        return

    subtotal = exibir_carrinho()
    desconto, total = aplicar_cupom(subtotal)

    # Seleção de forma de pagamento (SRS: RF-Pagamento)
    print("\n  Forma de pagamento:")
    print("  [1] Cartão de Crédito (em até 12x)")
    print("  [2] Pix (5% adicional de desconto)")
    print("  [3] Boleto (vence em 3 dias úteis)")

    opcao = input("\n  Escolha (1/2/3): ").strip()
    if opcao == "2":
        desconto_pix = total * 0.05
        total -= desconto_pix
        print(f"  ✔ Desconto Pix aplicado: -R$ {desconto_pix:.2f}")

    print("\n" + "=" * 55)
    print("   ✅  PEDIDO CONFIRMADO!")
    print("=" * 55)
    print(f"  Subtotal  : R$ {subtotal:.2f}")
    if desconto > 0:
        print(f"  Desconto  : -R$ {desconto:.2f}")
    print(f"  TOTAL     : R$ {total:.2f}")
    print("  Prazo de entrega: 3 a 7 dias úteis")
    print("  Um e-mail de confirmação foi enviado.")
    print("=" * 55)

    carrinho.clear()


def menu_marketplace() -> None:
    """Menu principal do FIAP Marketplace."""
    print("=" * 55)
    print("   FIAP MARKETPLACE — Sistema de Compras")
    print("   Aula 04 | Engenharia de Software | FIAP 2026")
    print("=" * 55)

    opcoes = {
        "1": ("Ver catálogo",         exibir_catalogo),
        "2": ("Adicionar ao carrinho", None),
        "3": ("Ver carrinho",          lambda: exibir_carrinho()),
        "4": ("Remover do carrinho",   None),
        "5": ("Finalizar compra",      finalizar_compra),
        "0": ("Sair",                  None),
    }

    while True:
        print("\n  ── Menu Principal ──")
        for k, (desc, _) in opcoes.items():
            print(f"  [{k}] {desc}")

        escolha = input("\n  Opção: ").strip()

        if escolha == "0":
            print("\n  Obrigado por usar o FIAP Marketplace! Até logo. 👋")
            break
        elif escolha == "1":
            exibir_catalogo()
        elif escolha == "2":
            exibir_catalogo()
            try:
                pid = int(input("\n  ID do produto: "))
                qtd = int(input("  Quantidade: "))
                adicionar_ao_carrinho(pid, qtd)
            except ValueError:
                print("  ✗ Entrada inválida.")
        elif escolha == "3":
            exibir_carrinho()
        elif escolha == "4":
            exibir_carrinho()
            try:
                pid = int(input("\n  ID do produto para remover: "))
                remover_do_carrinho(pid)
            except ValueError:
                print("  ✗ Entrada inválida.")
        elif escolha == "5":
            finalizar_compra()
        else:
            print("  ✗ Opção inválida.")


if __name__ == "__main__":
    menu_marketplace()
