import re

class TerminalView:
    def __init__(self, locker_ctrl, admin_ctrl):
        self.locker_ctrl = locker_ctrl
        self.admin_ctrl = admin_ctrl

    def iniciar(self):
        while True:
            print("\n" + "═"*50)
            print(" TERMINAL MVC - LOCKER INTELIGENTE")
            print("═"*50)
            print(" [1] Receber Entrega (Entregador)")
            print(" [2] Retirar Pacote (Morador / Síndico)")
            print(" [3] Central de Devoluções")
            print(" [4] Dashboard do Síndico")
            print(" [5] Configurações e Cadastros")
            print(" [6] Sair do Sistema")
            print("═"*50)
            
            opcao = input("Selecione: ").strip()

            if opcao == "1":
                self.tela_entrega()
            elif opcao == "2":
                self.tela_retirada()
            elif opcao == "3":
                self.tela_devolucoes()
            elif opcao == "4":
                self.tela_sindico()
            elif opcao == "5":
                self.tela_configuracoes()
            elif opcao == "6":
                print("Encerrando sistema...")
                break
            else:
                print("[!] Opção inválida. Digite um número de 1 a 6.")

    # ==========================================
    # UTILITÁRIO DE INPUT SEGURO
    # ==========================================
    def input_obrigatorio(self, mensagem):
        """Garante que o usuário não deixe o campo vazio."""
        while True:
            valor = input(mensagem).strip()
            if valor.upper() == 'V':
                return None # Sinal para voltar
            if valor:
                return valor
            print("[ERRO] Este campo não pode ficar vazio. (Digite 'V' para voltar)")

    # ==========================================
    # TELAS
    # ==========================================
    def tela_configuracoes(self):
        while True:
            print("\n--- CADASTROS ---")
            print("1. Cadastrar Morador")
            print("2. Cadastrar Síndico")
            print("3. Voltar")
            escolha = input("Opção: ").strip()

            if escolha == "1":
                print("\n- NOVO MORADOR (Digite 'V' a qualquer momento para voltar) -")
                apto = self.input_obrigatorio("Apto (Apenas números): ")
                if not apto: break
                if not apto.isdigit():
                    print("[ERRO] O apartamento deve conter apenas números.")
                    continue
                
                nome = self.input_obrigatorio("Nome: ")
                if not nome: break
                if not re.match(r"^[A-Za-zÀ-ÿ\s]+$", nome):
                    print("[ERRO] O nome deve conter apenas letras.")
                    continue

                telefone = self.input_obrigatorio("Telefone (Apenas números): ")
                if not telefone: break
                if not telefone.isdigit():
                    print("[ERRO] O telefone deve conter apenas números.")
                    continue

                senha = self.input_obrigatorio("Senha Fixa do Apto: ")
                if not senha: break
                
                sucesso, msg = self.admin_ctrl.criar_morador(apto, nome, telefone, senha)
                print(f"\n=> {msg}")

            elif escolha == "2":
                print("\n- CREDENCIAL MASTER (SÍNDICO) -")
                if self.admin_ctrl.db_sindico:
                    atual = self.input_obrigatorio("Digite a senha master atual para alterar ('V' para voltar): ")
                    if not atual: break
                    if atual != self.admin_ctrl.db_sindico.credencial_master:
                        print("[ERRO] Senha atual incorreta.")
                        continue
                
                nome = self.input_obrigatorio("Nome do Síndico ('V' para voltar): ")
                if not nome: break
                senha = self.input_obrigatorio("Criar Senha Master: ")
                if not senha: break
                
                # Se já existe, atualiza. Se não, cria.
                if self.admin_ctrl.db_sindico:
                    self.admin_ctrl.atualizar_senha_sindico(self.admin_ctrl.db_sindico.credencial_master, senha)
                    print("\n=> Senha atualizada com sucesso.")
                else:
                    sucesso, msg = self.admin_ctrl.criar_sindico(nome, senha)
                    print(f"\n=> {msg}")

            elif escolha == "3":
                break
            else:
                print("[!] Opção inválida.")

    def tela_entrega(self):
        print("\n--- NOVA ENTREGA (Digite 'V' no Apto para voltar) ---")
        apto = self.input_obrigatorio("Apto Destino: ")
        if not apto: return
        
        loja = input("Loja (Opcional - Enter p/ pular): ").strip() or "N/D"
        
        # Trava de opções fixas
        tamanhos_validos = ['P', 'M', 'G']
        while True:
            tamanho = input("Tamanho [P, M, G]: ").strip().upper()
            if tamanho in tamanhos_validos: break
            print("[ERRO] Digite apenas P, M ou G.")

        pesos_validos = ['1', '2', '3']
        while True:
            peso_op = input("Peso [1] Leve, [2] Médio, [3] Pesado: ").strip()
            if peso_op in pesos_validos: break
            print("[ERRO] Escolha 1, 2 ou 3.")
        mapa_peso = {"1": "Leve", "2": "Médio", "3": "Pesado"}
        
        while True:
            delicado_op = input("Frágil? [S/N]: ").strip().upper()
            if delicado_op in ['S', 'N']: break
            print("[ERRO] Responda apenas com S ou N.")

        sucesso, msg, id_porta, codigo = self.locker_ctrl.registrar_entrega(apto, loja, tamanho, mapa_peso[peso_op], delicado_op == 'S')
        
        if sucesso:
            print("\n" + "-"*40)
            if delicado_op == 'S': print(" ⚠️ ATENÇÃO: ITEM FRÁGIL!")
            print(f" [AÇÃO] Coloque o pacote na PORTA {id_porta}")
            print(f" Código gerado para o morador: {codigo}")
            print("-"*40)
        else:
            print(f"\n[ERRO] {msg}")

    def tela_retirada(self):
        print("\n--- RETIRADA DE PACOTE ---")
        apto = self.input_obrigatorio("Seu Apto (ou 'V' para voltar): ")
        if not apto: return
        
        senha = self.input_obrigatorio("Sua Senha (ou Master): ")
        if not senha: return

        morador = self.admin_ctrl.ler_morador(apto)
        sindico = self.admin_ctrl.db_sindico
        
        is_sindico = (sindico and sindico.credencial_master == senha)
        is_morador = (morador and morador.senha == senha)

        if not (is_sindico or is_morador):
            print("[ERRO] Senha ou apartamento inválidos.")
            return

        pacotes = self.locker_ctrl.buscar_pacotes_apto(apto)
        if not pacotes:
            print("[!] Nenhum pacote pendente para este apartamento.")
            return

        if is_sindico:
            print("\n[ACESSO MASTER LIBERADO]")
            for porta in pacotes:
                print(f" - Porta {porta.id_porta} (Loja: {porta.detalhes.get('loja')})")
                if input("Retirar este pacote? (S/N): ").strip().upper() == 'S':
                    self.locker_ctrl.liberar_porta(porta.id_porta)
                    print(f"[OK] Porta {porta.id_porta} liberada.")
            return

        print(f"\nVocê tem {len(pacotes)} pacote(s).")
        cod = self.input_obrigatorio("Código do pacote (4 dígitos): ")
        
        for porta in pacotes:
            if porta.codigo_acesso == cod:
                print(f"\n[ DESTRANCANDO PORTA {porta.id_porta} ]")
                if porta.detalhes.get("delicado"):
                    print(" ⚠️ Cuidado ao retirar: Item Frágil!")
                self.locker_ctrl.liberar_porta(porta.id_porta)
                print("Pacote retirado com sucesso.")
                return
        
        print("[ERRO] Código de pacote não encontrado para este apartamento.")

    def tela_devolucoes(self):
        while True:
            print("\n--- CENTRAL DE DEVOLUÇÕES ---")
            print("1. Depositar Devolução no Locker (Morador)")
            print("2. Coletar Devolução do Locker (Entregador)")
            print("3. Voltar")
            op = input("Opção: ").strip()

            if op == "1":
                apto = self.input_obrigatorio("Apto ('V' para voltar): ")
                if not apto: continue
                senha = self.input_obrigatorio("Senha fixa do Apto: ")
                if not senha: continue

                morador = self.admin_ctrl.ler_morador(apto)
                if not morador or morador.senha != senha:
                    print("[ERRO] Autenticação rejeitada.")
                    continue
                
                detalhes = self.input_obrigatorio("Informe o item a ser devolvido: ")
                if not detalhes: continue

                sucesso, msg, id_porta, codigo = self.locker_ctrl.registrar_devolucao(apto, detalhes)
                if sucesso:
                    print(f"\n[ DESTRANCANDO PORTA {id_porta} ]")
                    print("Insira o item e feche a porta.")
                    print(f"=> CÓDIGO PARA A TRANSPORTADORA: {codigo}")
                else:
                    print(f"[ERRO] {msg}")

            elif op == "2":
                codigo = self.input_obrigatorio("Código de coleta (5 dígitos) ou 'V' para voltar: ")
                if not codigo: continue

                sucesso, porta = self.locker_ctrl.coletar_devolucao(codigo)
                if sucesso:
                    print(f"\n[ DESTRANCANDO PORTA {porta.id_porta} ]")
                    print(f"Retire o item do Apto {porta.apto}.")
                    self.locker_ctrl.liberar_porta(porta.id_porta)
                    print("[OK] Coleta finalizada.")
                else:
                    print("[ERRO] Código inválido ou não encontrado.")
            elif op == "3":
                break
            else:
                print("[!] Opção inválida.")

    def tela_sindico(self):
        sindico = self.admin_ctrl.db_sindico
        if not sindico:
            print("[!] Nenhuma Credencial Master cadastrada. Vá em Configurações.")
            return

        senha = self.input_obrigatorio("Digite a Senha Master ('V' para voltar): ")
        if not senha: return
        
        if senha != sindico.credencial_master:
            print("[ERRO] Acesso negado.")
            return

        while True:
            print("\n--- DASHBOARD DO SÍNDICO ---")
            print("1. Mapa de Ocupação dos Lockers")
            print("2. Abertura de Emergência (Forçar Porta)")
            print("3. Voltar")
            op = input("Opção: ").strip()

            if op == "1":
                status = self.locker_ctrl.obter_status_lockers()
                print("\nSTATUS DO HARDWARE:")
                for id_porta, dados in status.items():
                    if dados.status == "Livre":
                        print(f" [ Porta {id_porta:02d} ] 🟩 LIVRE")
                    elif dados.status == "Entrega":
                        print(f" [ Porta {id_porta:02d} ] 🟥 OCUPADA (Entrega Apto {dados.apto})")
                    elif dados.status == "Devolucao":
                        print(f" [ Porta {id_porta:02d} ] 🟨 AGUARDANDO COLETA (Devolução Apto {dados.apto})")
            
            elif op == "2":
                porta_id = self.input_obrigatorio("Nº da Porta para forçar ('V' para voltar): ")
                if not porta_id: continue
                if not porta_id.isdigit() or int(porta_id) not in self.locker_ctrl.lockers:
                    print("[ERRO] ID de porta inválido.")
                    continue
                
                print(f"\n[ ABRINDO PORTA {porta_id} FORÇADAMENTE ]")
                if input("Resetar esta porta no sistema? (S/N): ").strip().upper() == 'S':
                    self.locker_ctrl.liberar_porta(int(porta_id))
                    print(f"=> Porta {porta_id} limpa com sucesso.")
            
            elif op == "3":
                break
            else:
                print("[!] Opção inválida.")