import json
import os
import random
from datetime import datetime, timedelta
from models.locker import Locker

class LockerController:
    def __init__(self, total_portas, admin_controller):
        self.admin = admin_controller
        self.arquivo_db = 'db_lockers.json'
        self.lockers = {i: Locker(i) for i in range(1, total_portas + 1)}
        self.carregar_dados()

    # ==========================
    # PERSISTÊNCIA (JSON)
    # ==========================
    def salvar_dados(self):
        dados = {}
        for id_porta, porta in self.lockers.items():
            dados[str(id_porta)] = {
                "id_porta": porta.id_porta,
                "status": porta.status,
                "apto": porta.apto,
                "codigo_acesso": porta.codigo_acesso,
                "detalhes": porta.detalhes
            }
        with open(self.arquivo_db, 'w', encoding='utf-8') as f:
            json.dump(dados, f, ensure_ascii=False, indent=4)

    def carregar_dados(self):
        if os.path.exists(self.arquivo_db):
            with open(self.arquivo_db, 'r', encoding='utf-8') as f:
                dados = json.load(f)
                for id_str, p_dados in dados.items():
                    id_porta = int(id_str)
                    if id_porta in self.lockers:
                        self.lockers[id_porta].status = p_dados["status"]
                        self.lockers[id_porta].apto = p_dados["apto"]
                        self.lockers[id_porta].codigo_acesso = p_dados["codigo_acesso"]
                        self.lockers[id_porta].detalhes = p_dados["detalhes"]

    # ==========================
    # LÓGICA DO HARDWARE
    # ==========================
    def buscar_porta_livre(self):
        for porta in self.lockers.values():
            if porta.status == "Livre":
                return porta
        return None

    def registrar_entrega(self, apto, loja, tamanho, peso, delicado):
        if not self.admin.ler_morador(apto):
            return False, "Morador não encontrado no sistema.", None, None

        porta = self.buscar_porta_livre()
        if not porta:
            return False, "Todos os lockers estão ocupados.", None, None

        codigo_gerado = str(random.randint(1000, 9999))
        
        data_atual = datetime.now()
        prazo_limite = data_atual + timedelta(hours=48) # Prazo automático de 48 horas
        
        porta.status = "Entrega"
        porta.apto = apto
        porta.codigo_acesso = codigo_gerado
        porta.detalhes = {
            "loja": loja, 
            "tamanho": tamanho, 
            "peso": peso, 
            "delicado": delicado,
            "data": data_atual.strftime("%d/%m/%Y %H:%M"),
            "prazo": prazo_limite.strftime("%d/%m/%Y %H:%M") # Novo campo salvo no JSON
        }
        
        self.salvar_dados()
        return True, "Sucesso", porta.id_porta, codigo_gerado

    def buscar_pacotes_apto(self, apto):
        return [porta for porta in self.lockers.values() if porta.apto == apto and porta.status == "Entrega"]

    def registrar_devolucao(self, apto, detalhes_item):
        porta = self.buscar_porta_livre()
        if not porta:
            return False, "Lockers lotados. Impossível alocar espaço.", None, None
            
        codigo_coleta = str(random.randint(10000, 99999))
        
        porta.status = "Devolucao"
        porta.apto = apto
        porta.codigo_acesso = codigo_coleta
        porta.detalhes = {
            "item": detalhes_item,
            "data": datetime.now().strftime("%d/%m/%Y %H:%M")
        }
        
        self.salvar_dados()
        return True, "Devolução registrada.", porta.id_porta, codigo_coleta

    def coletar_devolucao(self, codigo):
        for porta in self.lockers.values():
            if porta.status == "Devolucao" and porta.codigo_acesso == codigo:
                return True, porta
        return False, None

    def obter_status_lockers(self):
        return self.lockers

    def liberar_porta(self, id_porta):
        if id_porta in self.lockers:
            self.lockers[id_porta].limpar()
            self.salvar_dados()
            return True
        return False