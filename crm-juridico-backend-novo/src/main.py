import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory
from flask_cors import CORS

# Importar todos os modelos do arquivo centralizado
from src.models.all_models import db, User, Cliente, Lead, InteracaoLead, Processo, PrazoProcesso, MovimentacaoProcesso, Honorario, ParcelaHonorario, Indicacao, LinkIndicacao, AcessoLinkIndicacao, ComissaoIndicacao

# Importar blueprints
from src.routes.auth import auth_bp
from src.routes.cliente import cliente_bp
from src.routes.lead import lead_bp
from src.routes.processo import processo_bp
from src.routes.honorario import honorario_bp
from src.routes.indicacao import indicacao_bp
from src.routes.dashboard import dashboard_bp
from src.routes.whatsapp import whatsapp_bp

def create_app():
    app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
    app.config['SECRET_KEY'] = 'crm-juridico-pro-secret-key-2024'

    # Configurar CORS para permitir requisições do frontend
    CORS(app, origins=['*'])

    # Registrar blueprints
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(cliente_bp, url_prefix='/api')
    app.register_blueprint(lead_bp, url_prefix='/api')
    app.register_blueprint(processo_bp, url_prefix='/api')
    app.register_blueprint(honorario_bp, url_prefix='/api')
    app.register_blueprint(indicacao_bp, url_prefix='/api')
    app.register_blueprint(dashboard_bp, url_prefix='/api')
    app.register_blueprint(whatsapp_bp, url_prefix='/api')

    # Configurar banco de dados
    database_dir = os.path.join(os.path.dirname(__file__), 'database')
    if not os.path.exists(database_dir):
        os.makedirs(database_dir)
    
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(database_dir, 'app.db')}"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)

    return app

def criar_usuario_admin():
    """Cria o usuário administrador padrão"""
    try:
        admin_user = User.query.filter_by(email='admin@crm.com').first()
        if not admin_user:
            admin_user = User(
                email='admin@crm.com',
                nome='Administrador',
                cargo='Administrador',
                oab='SP123456'
            )
            admin_user.set_password('admin123')
            db.session.add(admin_user)
            db.session.commit()
            print("Usuário administrador criado com sucesso!")
        else:
            print("Usuário administrador já existe.")
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao criar usuário administrador: {e}")

def criar_dados_exemplo():
    """Cria dados de exemplo para demonstração"""
    try:
        # Clientes de exemplo
        clientes = [
            Cliente(
                nome='João Silva Santos',
                email='joao.silva@email.com',
                telefone='(11) 99999-1111',
                cpf_cnpj='123.456.789-00',
                tipo_pessoa='fisica',
                endereco='Rua das Flores, 123',
                cidade='São Paulo',
                estado='SP',
                cep='01234-567'
            ),
            Cliente(
                nome='Empresa ABC Ltda',
                email='contato@empresaabc.com',
                telefone='(11) 99999-2222',
                cpf_cnpj='12.345.678/0001-90',
                tipo_pessoa='juridica',
                endereco='Av. Paulista, 1000',
                cidade='São Paulo',
                estado='SP',
                cep='01310-100'
            ),
            Cliente(
                nome='Maria Oliveira Costa',
                email='maria.oliveira@email.com',
                telefone='(11) 99999-3333',
                cpf_cnpj='987.654.321-00',
                tipo_pessoa='fisica',
                endereco='Rua dos Jardins, 456',
                cidade='São Paulo',
                estado='SP',
                cep='04567-890'
            )
        ]
        
        for cliente in clientes:
            db.session.add(cliente)
        
        db.session.flush()  # Para obter os IDs
        
        # Leads de exemplo
        leads = [
            Lead(
                nome='Pedro Santos',
                email='pedro.santos@email.com',
                telefone='(11) 99999-4444',
                assunto='Consultoria trabalhista',
                origem='site',
                status='novo',
                valor_estimado=5000.00
            ),
            Lead(
                nome='Ana Costa',
                email='ana.costa@email.com',
                telefone='(11) 99999-5555',
                assunto='Ação de cobrança',
                origem='indicacao',
                status='em_negociacao',
                valor_estimado=15000.00
            ),
            Lead(
                nome='Carlos Ferreira',
                email='carlos.ferreira@email.com',
                telefone='(11) 99999-6666',
                assunto='Divórcio consensual',
                origem='whatsapp',
                status='convertido',
                valor_estimado=8000.00,
                cliente_id=clientes[0].id
            )
        ]
        
        for lead in leads:
            db.session.add(lead)
        
        # Processos de exemplo
        processos = [
            Processo(
                numero_processo='1234567-89.2024.8.26.0001',
                cliente_id=clientes[0].id,
                tipo_acao='Ação de Cobrança',
                vara='1ª Vara Cível',
                comarca='São Paulo',
                status='ativo',
                valor_causa=50000.00,
                data_distribuicao='2024-01-15'
            ),
            Processo(
                numero_processo='9876543-21.2024.8.26.0002',
                cliente_id=clientes[1].id,
                tipo_acao='Ação Trabalhista',
                vara='2ª Vara do Trabalho',
                comarca='São Paulo',
                status='ativo',
                valor_causa=25000.00,
                data_distribuicao='2024-02-10'
            )
        ]
        
        for processo in processos:
            db.session.add(processo)
        
        db.session.flush()
        
        # Honorários de exemplo
        from datetime import date, timedelta
        
        honorarios = [
            Honorario(
                cliente_id=clientes[0].id,
                processo_id=processos[0].id,
                tipo_honorario='inicial',
                valor=10000.00,
                forma_pagamento='a_vista',
                data_vencimento=date.today() + timedelta(days=30),
                status='pendente'
            ),
            Honorario(
                cliente_id=clientes[1].id,
                processo_id=processos[1].id,
                tipo_honorario='mensal',
                valor=3000.00,
                forma_pagamento='parcelado',
                parcelas=3,
                data_vencimento=date.today() + timedelta(days=15),
                status='pendente'
            ),
            Honorario(
                cliente_id=clientes[2].id,
                tipo_honorario='avulso',
                valor=2500.00,
                forma_pagamento='pix',
                data_vencimento=date.today() - timedelta(days=5),
                status='pago',
                valor_pago=2500.00
            )
        ]
        
        for honorario in honorarios:
            db.session.add(honorario)
        
        # Indicações de exemplo
        indicacoes = [
            Indicacao(
                nome_indicado='Roberto Silva',
                email_indicado='roberto.silva@email.com',
                telefone_indicado='(11) 99999-7777',
                comissao_percentual=10.0,
                status='pendente'
            ),
            Indicacao(
                nome_indicado='Fernanda Lima',
                email_indicado='fernanda.lima@email.com',
                telefone_indicado='(11) 99999-8888',
                comissao_percentual=15.0,
                status='convertido',
                cliente_id=clientes[2].id
            )
        ]
        
        for indicacao in indicacoes:
            db.session.add(indicacao)
        
        db.session.commit()
        print("Dados de exemplo criados com sucesso!")
        
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao criar dados de exemplo: {e}")

# Criar a aplicação
app = create_app()

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    static_folder_path = app.static_folder
    if static_folder_path is None:
        return "Static folder not configured", 404

    if path != "" and os.path.exists(os.path.join(static_folder_path, path)):
        return send_from_directory(static_folder_path, path)
    else:
        index_path = os.path.join(static_folder_path, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(static_folder_path, 'index.html')
        else:
            return "index.html not found", 404

@app.route('/api/health', methods=['GET'])
def health_check():
    """Endpoint de verificação de saúde da API"""
    return {
        'status': 'ok',
        'message': 'CRM Jurídico Pro API está funcionando',
        'version': '1.0.0'
    }

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Criar usuário administrador
        criar_usuario_admin()
        
        # Criar dados de exemplo se não existirem
        if Cliente.query.count() == 0:
            criar_dados_exemplo()
    
    app.run(host='0.0.0.0', port=5000, debug=True)

