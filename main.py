from controllers.admin_controller import AdminController
from controllers.locker_controller import LockerController
from views.cli_view import TerminalView

def main():
    # 1. Instancia os Controllers
    admin_ctrl = AdminController()
    
    # O locker precisa conhecer o admin para validar se o morador existe
    locker_ctrl = LockerController(total_portas=15, admin_controller=admin_ctrl)
    
    # 2. Instancia a View, passando os controllers para ela
    view = TerminalView(locker_ctrl, admin_ctrl)
    
    # 3. Roda o programa
    view.iniciar()

if __name__ == "__main__":
    main()