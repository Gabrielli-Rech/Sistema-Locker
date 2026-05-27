from datetime import datetime

class Entrega:
    def __init__(self, apto_destino, loja, tamanho, peso, delicado, codigo_acesso):
        self.apto_destino = apto_destino
        self.loja = loja
        self.tamanho = tamanho
        self.peso = peso
        self.delicado = delicado
        self.codigo_acesso = codigo_acesso
        self.data_entrada = datetime.now()