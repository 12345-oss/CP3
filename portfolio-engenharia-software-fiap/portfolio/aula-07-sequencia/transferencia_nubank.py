# =============================================================
# Transferência Nubank — Simulação em Python
# Aula 07 — Diagramas de Sequência
# Engenharia de Software | FIAP 2026
# =============================================================
# Implementa o fluxo do Diagrama de Sequência:
#
#  Usuário ──► App ──► Servidor ──► Banco de Dados
#
#  1. Usuário inicia transferência no App
#  2. App autentica o usuário (PIN/biometria)
#  3. App envia requisição ao Servidor
#  4. Servidor valida saldo no Banco de Dados
#  5. Servidor processa a transferência
#  6. Banco de Dados registra a transação
#  7. Servidor retorna confirmação ao App
#  8. App exibe resultado ao Usuário
# =============================================================

import uuid
from datetime import datetime
from typing import Optional


# ── Entidade Conta ────────────────────────────────────────────

class Conta:
    """Representa uma conta no sistema Nubank (Banco de Dados)."""

    def __init__(self, cpf: str, nome: str, saldo: float, pin: str):
        self.cpf = cpf
        self.nome = nome
        self.saldo = saldo
        self._pin = pin  # PIN criptografado (simulado)
        self.transacoes: list[dict] = []
        self.tentativas_pin = 0
        self.bloqueada = False

    def verificar_pin(self, pin: str) -> bool:
        return self._pin == pin

    def debitar(self, valor: float) -> bool:
        if self.saldo >= valor:
            self.saldo -= valor
            return True
        return False

    def creditar(self, valor: float) -> None:
        self.saldo += valor

    def registrar_transacao(self, tipo: str, valor: float, contraparte: str, tx_id: str) -> None:
        self.transacoes.append({
            "id": tx_id,
            "tipo": tipo,
            "valor": valor,
            "contraparte": contraparte,
            "data": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "saldo_apos": self.saldo,
        })

    def extrato(self) -> None:
        print(f"\n  📋 Extrato de {self.nome}")
        print("  " + "─" * 50)
        if not self.transacoes:
            print("  Nenhuma transação registrada.")
            return
        for tx in self.transacoes[-5:]:  # últimas 5
            sinal = "+" if tx["tipo"] == "credito" else "-"
            print(f"  {tx['data']}  {sinal}R$ {tx['valor']:>10.2f}  {tx['contraparte']}")
        print(f"\n  Saldo atual: R$ {self.saldo:.2f}")


# ── Banco de Dados simulado ───────────────────────────────────

class BancoDados:
    """
    Camada de persistência (último participante no diagrama de sequência).
    Armazena contas e registra transações.
    """

    def __init__(self):
        self._contas: dict[str, Conta] = {}
        self._seed()

    def _seed(self):
        contas = [
            Conta("111.222.333-44", "Ana Lima",       5000.00, "1234"),
            Conta("555.666.777-88", "Bruno Santos",   2500.00, "5678"),
            Conta("999.888.777-66", "Carla Mendes",   8750.00, "9999"),
            Conta("444.333.222-11", "Diego Pereira",   350.00, "4321"),
        ]
        for c in contas:
            self._contas[c.cpf] = c

    def buscar_conta(self, cpf: str) -> Optional[Conta]:
        return self._contas.get(cpf)

    def salvar_transacao(self, conta_origem: Conta, conta_destino: Conta,
                          valor: float, tx_id: str) -> None:
        conta_origem.registrar_transacao("debito",  valor, conta_destino.nome, tx_id)
        conta_destino.registrar_transacao("credito", valor, conta_origem.nome,  tx_id)


# ── Servidor ─────────────────────────────────────────────────

class Servidor:
    """
    Camada de negócio (participante central no diagrama de sequência).
    Orquestra validações e chama o Banco de Dados.
    """

    LIMITE_TRANSFERENCIA_PIX  = 20_000.00
    LIMITE_TRANSFERENCIA_TED  = 50_000.00

    def __init__(self, banco: BancoDados):
        self.banco = banco

    def processar_transferencia(
        self,
        cpf_origem: str,
        cpf_destino: str,
        valor: float,
        modalidade: str = "pix"
    ) -> dict:
        """
        Sequência do servidor:
        1. Busca contas no BD
        2. Valida saldo
        3. Verifica limites
        4. Executa débito/crédito
        5. Registra transação
        6. Retorna resultado
        """
        print(f"\n  ── [SERVIDOR] Processando transferência...")

        # Passo 1: buscar contas
        origem  = self.banco.buscar_conta(cpf_origem)
        destino = self.banco.buscar_conta(cpf_destino)

        if not origem:
            return {"sucesso": False, "erro": "Conta de origem não encontrada."}
        if not destino:
            return {"sucesso": False, "erro": "Conta de destino não encontrada."}
        if cpf_origem == cpf_destino:
            return {"sucesso": False, "erro": "Não é possível transferir para a própria conta."}

        # Passo 2: validar valor
        if valor <= 0:
            return {"sucesso": False, "erro": "Valor deve ser maior que zero."}

        # Passo 3: verificar limite da modalidade
        limite = self.LIMITE_TRANSFERENCIA_PIX if modalidade == "pix" else self.LIMITE_TRANSFERENCIA_TED
        if valor > limite:
            return {"sucesso": False, "erro": f"Valor acima do limite {modalidade.upper()} (R$ {limite:,.2f})."}

        # Passo 4: verificar saldo
        if origem.saldo < valor:
            return {"sucesso": False, "erro": f"Saldo insuficiente. Disponível: R$ {origem.saldo:.2f}"}

        # Passo 5: executar transferência
        tx_id = str(uuid.uuid4())[:8].upper()
        origem.debitar(valor)
        destino.creditar(valor)

        # Passo 6: registrar no BD
        self.banco.salvar_transacao(origem, destino, valor, tx_id)

        return {
            "sucesso": True,
            "tx_id": tx_id,
            "valor": valor,
            "origem": origem.nome,
            "destino": destino.nome,
            "modalidade": modalidade.upper(),
            "timestamp": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "saldo_restante": origem.saldo,
        }


# ── App (camada de apresentação / interação com usuário) ─────

class AppNubank:
    """
    Simula o App Nubank (segundo participante no diagrama de sequência).
    Gerencia autenticação e interface com o usuário.
    """

    MAX_TENTATIVAS_PIN = 3

    def __init__(self, banco: BancoDados, servidor: Servidor):
        self.banco = banco
        self.servidor = servidor
        self.conta_logada: Optional[Conta] = None

    def autenticar(self) -> bool:
        """Passo de autenticação — mensagem 2 no diagrama de sequência."""
        print("\n  ── [APP] Autenticação ──")
        cpf = input("  CPF (XXX.XXX.XXX-XX): ").strip()
        conta = self.banco.buscar_conta(cpf)

        if not conta:
            print("  ✗ Conta não encontrada.")
            return False

        if conta.bloqueada:
            print("  ✗ Conta bloqueada por excesso de tentativas.")
            return False

        for tentativa in range(self.MAX_TENTATIVAS_PIN):
            pin = input(f"  PIN (tentativa {tentativa+1}/{self.MAX_TENTATIVAS_PIN}): ").strip()
            if conta.verificar_pin(pin):
                self.conta_logada = conta
                conta.tentativas_pin = 0
                print(f"\n  ✔ Olá, {conta.nome}! Bem-vindo(a) ao Nubank.")
                print(f"  Saldo disponível: R$ {conta.saldo:.2f}")
                return True
            else:
                print("  ✗ PIN incorreto.")
                conta.tentativas_pin += 1

        conta.bloqueada = True
        print("  ✗ Conta bloqueada por segurança. Contate o suporte.")
        return False

    def iniciar_transferencia(self) -> None:
        """Fluxo completo de transferência — mensagens 1 a 8 do diagrama."""
        if not self.conta_logada:
            print("  ✗ Faça login primeiro.")
            return

        print("\n  ── Transferir Dinheiro ──")
        print("  Modalidade: [1] Pix   [2] TED")
        mod_op = input("  Escolha: ").strip()
        modalidade = "pix" if mod_op == "1" else "ted"

        cpf_dest = input("  CPF do destinatário: ").strip()
        try:
            valor = float(input("  Valor a transferir: R$ ").replace(",", "."))
        except ValueError:
            print("  ✗ Valor inválido.")
            return

        # Confirmação
        dest = self.banco.buscar_conta(cpf_dest)
        nome_dest = dest.nome if dest else cpf_dest
        print(f"\n  ┌─ Confirmação de Transferência ────────")
        print(f"  │  Para       : {nome_dest}")
        print(f"  │  Valor      : R$ {valor:.2f}")
        print(f"  │  Modalidade : {modalidade.upper()}")
        print(f"  └──────────────────────────────────────")
        confirm = input("  Confirmar? (s/n): ").strip().lower()

        if confirm != "s":
            print("  Transferência cancelada.")
            return

        # Envia ao servidor
        resultado = self.servidor.processar_transferencia(
            self.conta_logada.cpf, cpf_dest, valor, modalidade
        )

        # Exibe resultado
        if resultado["sucesso"]:
            print(f"\n  ✅  TRANSFERÊNCIA REALIZADA COM SUCESSO!")
            print(f"  ID da transação : {resultado['tx_id']}")
            print(f"  Para            : {resultado['destino']}")
            print(f"  Valor           : R$ {resultado['valor']:.2f}")
            print(f"  Data/Hora       : {resultado['timestamp']}")
            print(f"  Saldo restante  : R$ {resultado['saldo_restante']:.2f}")
        else:
            print(f"\n  ✗ Transferência não realizada: {resultado['erro']}")

    def menu_app(self) -> None:
        print("=" * 50)
        print("   💜  Nubank — Simulador de Transferências")
        print("   Aula 07 | Diagramas de Sequência | FIAP 2026")
        print("=" * 50)

        if not self.autenticar():
            return

        while True:
            print("\n  ── Menu ──")
            print("  [1] Transferir (Pix / TED)")
            print("  [2] Ver extrato")
            print("  [0] Sair")

            op = input("\n  Opção: ").strip()

            if op == "0":
                print("\n  Até logo! 💜")
                break
            elif op == "1":
                self.iniciar_transferencia()
            elif op == "2":
                self.conta_logada.extrato()
            else:
                print("  ✗ Opção inválida.")


# ── Execução principal ────────────────────────────────────────

if __name__ == "__main__":
    banco   = BancoDados()
    servidor = Servidor(banco)
    app     = AppNubank(banco, servidor)
    app.menu_app()
