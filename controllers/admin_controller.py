import json
import os
from models.morador import Morador
from models.sindico import Sindico

class AdminController:
    def __init__(self):
        self.arquivo_db = 'db_admin.json'
        self.db_moradores = {} 
        self.db_sindico = None
        self.carregar_dados()

    # ==========================
    # PERSISTÊNCIA (JSON)
    # ==========================
    def salvar_dados(self):
        dados = {
            "sindico": {
                "nome": self.db_sindico.nome, 
                "senha": self.db_sindico.credencial_master
            } if self.db_sindico else None,
            "moradores": {apto: m.to_dict() for apto, m in self.db_moradores.items()}
        }
        with open(self.arquivo_db, 'w', encoding='utf-8') as f:
            json.dump(dados, f, ensure_ascii=False, indent=4)

    def carregar_dados(self):
        if os.path.exists(self.arquivo_db):
            with open(self.arquivo_db, 'r', encoding='utf-8') as f:
                dados = json.load(f)
                
                if dados.get("sindico"):
                    self.db_sindico = Sindico(dados["sindico"]["nome"], dados["sindico"]["senha"])
                
                for apto, m in dados.get("moradores", {}).items():
                    self.db_moradores[apto] = Morador(m["apto"], m["nome"], m["telefone"], m["senha"])

    # ==========================
    # CRUD - SÍNDICO
    # ==========================
    def criar_sindico(self, nome, senha):
        if self.db_sindico is not None:
            return False, "Síndico já cadastrado."
        self.db_sindico = Sindico(nome, senha)
        self.salvar_dados()
        return True, "Síndico cadastrado com sucesso."

    def atualizar_senha_sindico(self, senha_atual, nova_senha):
        if self.db_sindico and self.db_sindico.credencial_master == senha_atual:
            self.db_sindico.credencial_master = nova_senha
            self.salvar_dados()
            return True, "Senha atualizada."
        return False, "Credenciais inválidas."

    # ==========================
    # CRUD - MORADORES
    # ==========================
    def criar_morador(self, apto, nome, telefone, senha):
        if apto in self.db_moradores:
            return False, "Apartamento já possui cadastro."
        
        novo_morador = Morador(apto, nome, telefone, senha)
        self.db_moradores[apto] = novo_morador
        self.salvar_dados()
        return True, "Morador cadastrado."

    def ler_morador(self, apto):
        return self.db_moradores.get(apto, None)

    def atualizar_morador(self, apto, nome=None, telefone=None, senha=None):
        morador = self.ler_morador(apto)
        if not morador:
            return False, "Morador não encontrado."
        
        if nome: morador.nome = nome
        if telefone: morador.telefone = telefone
        if senha: morador.senha = senha
        
        self.salvar_dados()
        return True, "Cadastro atualizado."

    def deletar_morador(self, apto):
        if apto in self.db_moradores:
            del self.db_moradores[apto]
            self.salvar_dados()
            return True, "Morador removido do sistema."
        return False, "Morador não encontrado."