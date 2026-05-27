from flask import Flask, render_template, request, flash, redirect, url_for, session
from controllers.admin_controller import AdminController
from controllers.locker_controller import LockerController

app = Flask(__name__, template_folder='views/templates', static_folder='views/static')
app.secret_key = "chave_super_secreta_para_alertas"

admin_ctrl = AdminController()
locker_ctrl = LockerController(total_portas=15, admin_controller=admin_ctrl)

@app.route('/')
def menu_principal():
    return render_template('index.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("Sessão encerrada com segurança.", "info")
    return redirect(url_for('menu_principal'))

# ==========================================
# 1. TELA PÚBLICA DE CADASTRO
# ==========================================
@app.route('/cadastro', methods=['GET', 'POST'])
def tela_cadastro():
    if request.method == 'POST':
        tipo = request.form.get('tipo_cadastro')
        if tipo == 'morador':
            apto = request.form.get('apto')
            nome = request.form.get('nome')
            telefone = request.form.get('telefone')
            senha = request.form.get('senha')
            sucesso, msg = admin_ctrl.criar_morador(apto, nome, telefone, senha)
            flash(msg, "success" if sucesso else "danger")
        elif tipo == 'sindico':
            nome = request.form.get('nome_sindico')
            senha = request.form.get('senha_sindico')
            sucesso, msg = admin_ctrl.criar_sindico(nome, senha)
            flash(msg, "success" if sucesso else "danger")
        return redirect(url_for('tela_cadastro'))

    tem_sindico = admin_ctrl.db_sindico is not None
    return render_template('cadastro.html', tem_sindico=tem_sindico)

# ==========================================
# 2. DASHBOARD DO SÍNDICO (Requer Login)
# ==========================================
@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard_sindico():
    # Processa o formulário de Login
    if request.method == 'POST' and 'login_master' in request.form:
        senha = request.form.get('senha_master')
        sindico = admin_ctrl.db_sindico
        if sindico and sindico.credencial_master == senha:
            session['is_sindico'] = True
            flash("Acesso Master autorizado.", "success")
        else:
            flash("Senha Master incorreta ou Síndico não cadastrado.", "danger")
        return redirect(url_for('dashboard_sindico'))

    # Processa o formulário de Forçar Porta (Apenas se logado)
    if request.method == 'POST' and 'forcar_porta' in request.form and session.get('is_sindico'):
        porta_id = request.form.get('porta_id')
        if porta_id and porta_id.isdigit() and locker_ctrl.liberar_porta(int(porta_id)):
            flash(f"Abertura de Emergência: Porta {porta_id} resetada!", "success")
        else:
            flash("ID de porta inválido.", "danger")
        return redirect(url_for('dashboard_sindico'))

    status_portas = locker_ctrl.obter_status_lockers()
    return render_template('dashboard.html', portas=status_portas)

# ==========================================
# 3. CONFIGURAÇÕES / CRUD (Requer Login)
# ==========================================
@app.route('/configuracoes', methods=['GET', 'POST'])
def tela_configuracoes():
    if request.method == 'POST':
        # --- LÓGICA DE LOGIN ---
        if 'fazer_login' in request.form:
            tipo = request.form.get('tipo_login')
            if tipo == 'sindico':
                senha = request.form.get('senha_master')
                sindico = admin_ctrl.db_sindico
                if sindico and sindico.credencial_master == senha:
                    session['is_sindico'] = True
                    session['logged_in'] = True
                else:
                    flash("Senha Master incorreta.", "danger")
            elif tipo == 'morador':
                apto = request.form.get('apto')
                senha = request.form.get('senha')
                morador = admin_ctrl.ler_morador(apto)
                if morador and morador.senha == senha:
                    session['apto'] = apto
                    session['logged_in'] = True
                else:
                    flash("Apto ou Senha incorretos.", "danger")
            return redirect(url_for('tela_configuracoes'))

        # --- LÓGICA DE CRUD (Atualizar / Deletar) ---
        elif 'acao_crud' in request.form:
            acao = request.form.get('acao_crud')
            
            if acao == 'atualizar_morador':
                apto = request.form.get('apto')
                nome = request.form.get('nome')
                telefone = request.form.get('telefone')
                senha = request.form.get('senha')
                if session.get('is_sindico') or session.get('apto') == apto:
                    sucesso, msg = admin_ctrl.atualizar_morador(apto, nome, telefone, senha)
                    flash(msg, "success" if sucesso else "danger")
                    
            elif acao == 'deletar_morador':
                apto = request.form.get('apto')
                if session.get('is_sindico') or session.get('apto') == apto:
                    sucesso, msg = admin_ctrl.deletar_morador(apto)
                    flash(msg, "success" if sucesso else "danger")
                    if session.get('apto') == apto:
                        return redirect(url_for('logout'))

            elif acao == 'atualizar_sindico' and session.get('is_sindico'):
                senha_atual = request.form.get('senha_atual')
                nova_senha = request.form.get('nova_senha')
                sucesso, msg = admin_ctrl.atualizar_senha_sindico(senha_atual, nova_senha)
                flash(msg, "success" if sucesso else "danger")
                
            return redirect(url_for('tela_configuracoes'))

    # Prepara os dados para mandar para o HTML
    moradores_db = admin_ctrl.db_moradores if session.get('is_sindico') else {}
    meu_cadastro = admin_ctrl.ler_morador(session.get('apto')) if session.get('apto') else None
    
    # Busca os pacotes pendentes do morador logado para exibir a tabela
    pacotes_pendentes = []
    if not session.get('is_sindico') and session.get('apto'):
        pacotes_pendentes = locker_ctrl.buscar_pacotes_apto(session.get('apto'))
    
    return render_template('configuracoes.html', 
                           moradores=moradores_db, 
                           meu_cadastro=meu_cadastro, 
                           pacotes_pendentes=pacotes_pendentes)

# ==========================================
# ROTAS NORMAIS (Entrega, Retirada, Devolucoes)
# ==========================================
@app.route('/entrega', methods=['GET', 'POST'])
def tela_entrega():
    if request.method == 'POST':
        apto = request.form.get('apto')
        loja = request.form.get('loja')
        tamanho = request.form.get('tamanho')
        peso = request.form.get('peso')
        delicado = request.form.get('delicado') == 'S'

        sucesso, msg, id_porta, codigo = locker_ctrl.registrar_entrega(apto, loja, tamanho, peso, delicado)

        if sucesso:
            flash(f"Sucesso! Guarde o pacote na Porta {id_porta}. Código gerado: {codigo}", "success")
        else:
            flash(f"Erro: {msg}", "danger")
        return redirect(url_for('tela_entrega'))

    return render_template('entrega.html')

@app.route('/retirada', methods=['GET', 'POST'])
def tela_retirada():
    if request.method == 'POST':
        apto = request.form.get('apto')
        senha = request.form.get('senha')
        codigo = request.form.get('codigo')

        morador = admin_ctrl.ler_morador(apto)
        sindico = admin_ctrl.db_sindico
        
        is_sindico = (sindico and sindico.credencial_master == senha)
        is_morador = (morador and morador.senha == senha)

        if not (is_sindico or is_morador):
            flash("Senha ou apartamento inválidos.", "danger")
            return redirect(url_for('tela_retirada'))

        pacotes = locker_ctrl.buscar_pacotes_apto(apto)
        if not pacotes:
            flash("Nenhum pacote pendente para este apartamento.", "warning")
            return redirect(url_for('tela_retirada'))

        for porta in pacotes:
            if porta.codigo_acesso == codigo or is_sindico:
                aviso = " CUIDADO: Item Frágil!" if porta.detalhes.get("delicado") else ""
                locker_ctrl.liberar_porta(porta.id_porta)
                flash(f"Porta {porta.id_porta} destrancada! Pode retirar o pacote. {aviso}", "success")
                return redirect(url_for('tela_retirada'))
        
        flash("Código do pacote não confere.", "danger")
        return redirect(url_for('tela_retirada'))

    return render_template('retirada.html')

@app.route('/devolucoes', methods=['GET', 'POST'])
def tela_devolucoes():
    if request.method == 'POST':
        acao = request.form.get('acao')
        
        if acao == 'depositar':
            apto = request.form.get('apto')
            senha = request.form.get('senha')
            detalhes = request.form.get('detalhes')

            morador = admin_ctrl.ler_morador(apto)
            if not morador or morador.senha != senha:
                flash("Autenticação rejeitada. Verifique o apartamento e a senha.", "danger")
            else:
                sucesso, msg, id_porta, codigo = locker_ctrl.registrar_devolucao(apto, detalhes)
                if sucesso:
                    flash(f"Coloque o item na Porta {id_porta}. Informe o código {codigo} à transportadora.", "success")
                else:
                    flash(f"Erro: {msg}", "danger")
                    
        elif acao == 'coletar':
            codigo = request.form.get('codigo_coleta')
            sucesso, porta = locker_ctrl.coletar_devolucao(codigo)
            if sucesso:
                locker_ctrl.liberar_porta(porta.id_porta)
                flash(f"Porta {porta.id_porta} destrancada. Pode retirar a devolução do Apto {porta.apto}.", "success")
            else:
                flash("Código de coleta inválido ou não encontrado.", "danger")

        return redirect(url_for('tela_devolucoes'))

    return render_template('devolucoes.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)