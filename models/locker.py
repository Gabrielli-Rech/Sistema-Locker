class Locker:
    def __init__(self, id_porta):
        self.id_porta = id_porta
        self.status = "Livre"       # Livre, Entrega, Devolucao
        self.apto = None
        self.codigo_acesso = None
        self.detalhes = {}

    def limpar(self):
        self.status = "Livre"
        self.apto = None
        self.codigo_acesso = None
        self.detalhes = {}