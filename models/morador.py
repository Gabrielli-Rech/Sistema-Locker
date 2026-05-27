class Morador:
    def __init__(self, apto, nome, telefone, senha):
        self.apto = apto
        self.nome = nome
        self.telefone = telefone
        self.senha = senha

    def to_dict(self):
        return {
            "apto": self.apto,
            "nome": self.nome,
            "telefone": self.telefone,
            "senha": self.senha
        }