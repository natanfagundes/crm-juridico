import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
from datetime import datetime, date, timedelta

# Importar modelos unificados
from src.models.all_models import (
    db, Cliente, Lead, InteracaoLead, Processo, PrazoProcesso, MovimentacaoProcesso,
    Honorario, ParcelaHonorario, Indicacao, LinkIndicacao, AcessoLinkIndicacao
)
# Importar blueprints
from src.routes.user import user_bp
from src.routes.auth import auth_bp

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
app.config['SECRET_KEY'] = 'crm-juridico-pro-secret-key-2024'

# Configurar CORS para permitir requisições do frontend
CORS(app, origins=['*'])

# Registrar blueprints básicos
app.register_blueprint(user_bp, url_prefix='/api')
app.register_blueprint(auth_bp, url_prefix='/api/auth')

# Configurar banco de dados
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Criar tabelas
with app.app_context():
    db.create_all()
    print("Tabelas criadas com sucesso!")
    
    # Criar usuário admin padrão se não existir
    from src.models.all_models import User
    from werkzeug.security import generate_password_hash
    
    admin_user = User.query.filter_by(email='admin@crm.com').first()
    if not admin_user:
        admin_user = User(
            nome='Administrador',
            email='admin@crm.com',
            password_hash=generate_password_hash('admin123'),
            oab='SP123456',
            cargo='Administrador',
            ativo=True
        )
        db.session.add(admin_user)
        db.session.commit()
        print("Usuário admin criado: admin@crm.com / admin123")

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
                data_distribuicao=date(2024, 1, 15)
            ),
            Processo(
                numero_processo='9876543-21.2024.8.26.0002',
                cliente_id=clientes[1].id,
                tipo_acao='Ação Trabalhista',
                vara='2ª Vara do Trabalho',
                comarca='São Paulo',
                status='ativo',
                valor_causa=25000.00,
                data_distribuicao=date(2024, 2, 10)
            )
        ]
        
        for processo in processos:
            db.session.add(processo)
        
        db.session.flush()
        
        # Honorários de exemplo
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

# Rotas básicas da API

@app.route('/api/health', methods=['GET'])
def health_check():
    """Endpoint de verificação de saúde da API"""
    return {
        'status': 'ok',
        'message': 'CRM Jurídico Pro API está funcionando',
        'version': '1.0.0'
    }

@app.route('/api/clientes', methods=['GET'])
def listar_clientes():
    """Lista todos os clientes"""
    try:
        clientes = Cliente.query.filter(Cliente.ativo == True).order_by(Cliente.nome).all()
        return jsonify({
            'success': True,
            'data': [cliente.to_dict() for cliente in clientes]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/clientes', methods=['POST'])
def criar_cliente():
    """Cria um novo cliente"""
    try:
        from flask import request
        data = request.get_json()
        
        # Validações básicas
        if not data.get('nome'):
            return jsonify({'success': False, 'error': 'Nome é obrigatório'}), 400
        
        if not data.get('email'):
            return jsonify({'success': False, 'error': 'Email é obrigatório'}), 400
        
        if not data.get('cpf_cnpj'):
            return jsonify({'success': False, 'error': 'CPF/CNPJ é obrigatório'}), 400
        
        # Verificar se CPF/CNPJ já existe
        cliente_existente = Cliente.query.filter_by(cpf_cnpj=data['cpf_cnpj']).first()
        if cliente_existente:
            return jsonify({'success': False, 'error': 'CPF/CNPJ já cadastrado'}), 400
        
        # Criar novo cliente
        cliente = Cliente(
            nome=data['nome'],
            email=data['email'],
            telefone=data.get('telefone'),
            cpf_cnpj=data['cpf_cnpj'],
            tipo_pessoa=data.get('tipo_pessoa', 'fisica'),
            endereco=data.get('endereco'),
            cidade=data.get('cidade'),
            estado=data.get('estado'),
            cep=data.get('cep'),
            observacoes=data.get('observacoes')
        )
        
        db.session.add(cliente)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Cliente criado com sucesso',
            'data': cliente.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/leads', methods=['GET'])
def listar_leads():
    """Lista todos os leads"""
    try:
        leads = Lead.query.order_by(Lead.data_criacao.desc()).all()
        return jsonify({
            'success': True,
            'data': [lead.to_dict() for lead in leads]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/leads/kanban', methods=['GET'])
def leads_kanban():
    """Retorna leads organizados por status para o kanban"""
    try:
        leads_por_status = {}
        status_list = ['novo', 'em_negociacao', 'convertido', 'perdido']
        
        for status in status_list:
            leads = Lead.query.filter_by(status=status).order_by(Lead.data_criacao.desc()).all()
            leads_por_status[status] = [lead.to_dict() for lead in leads]
        
        return jsonify({
            'success': True,
            'data': leads_por_status
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/leads', methods=['POST'])
def criar_lead():
    """Cria um novo lead"""
    try:
        from flask import request
        data = request.get_json()
        
        # Validações básicas
        if not data.get('nome'):
            return jsonify({'success': False, 'error': 'Nome é obrigatório'}), 400
        
        if not data.get('telefone'):
            return jsonify({'success': False, 'error': 'Telefone é obrigatório'}), 400
        
        # Criar novo lead
        lead = Lead(
            nome=data['nome'],
            email=data.get('email'),
            telefone=data['telefone'],
            assunto=data.get('assunto'),
            origem=data.get('origem', 'manual'),
            valor_estimado=data.get('valor_estimado'),
            observacoes=data.get('observacoes')
        )
        
        db.session.add(lead)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Lead criado com sucesso',
            'data': lead.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/processos', methods=['GET'])
def listar_processos():
    """Lista todos os processos"""
    try:
        processos = Processo.query.order_by(Processo.data_criacao.desc()).all()
        return jsonify({
            'success': True,
            'data': [processo.to_dict() for processo in processos]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/processos', methods=['POST'])
def criar_processo():
    """Cria um novo processo"""
    try:
        from flask import request
        data = request.get_json()
        
        # Validações básicas
        if not data.get('numero_processo'):
            return jsonify({'success': False, 'error': 'Número do processo é obrigatório'}), 400
        
        if not data.get('cliente_id'):
            return jsonify({'success': False, 'error': 'Cliente é obrigatório'}), 400
        
        # Verificar se cliente existe
        cliente = Cliente.query.get(data['cliente_id'])
        if not cliente:
            return jsonify({'success': False, 'error': 'Cliente não encontrado'}), 404
        
        # Verificar se processo já existe
        processo_existente = Processo.query.filter_by(numero_processo=data['numero_processo']).first()
        if processo_existente:
            return jsonify({'success': False, 'error': 'Processo já cadastrado'}), 400
        
        # Criar novo processo
        processo = Processo(
            numero_processo=data['numero_processo'],
            cliente_id=data['cliente_id'],
            tipo_acao=data.get('tipo_acao'),
            vara=data.get('vara'),
            comarca=data.get('comarca'),
            status=data.get('status', 'ativo'),
            valor_causa=data.get('valor_causa'),
            data_distribuicao=datetime.strptime(data['data_distribuicao'], '%Y-%m-%d').date() if data.get('data_distribuicao') else None,
            observacoes=data.get('observacoes')
        )
        
        db.session.add(processo)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Processo criado com sucesso',
            'data': processo.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/processos/importar-djen', methods=['POST'])
def importar_djen():
    """Importa dados de um processo do DJEN"""
    try:
        from flask import request
        data = request.get_json()
        numero_processo = data.get('numero_processo')
        
        if not numero_processo:
            return jsonify({'success': False, 'error': 'Número do processo é obrigatório'}), 400
        
        # Simular importação do DJEN
        dados_djen = {
            'numero_processo': numero_processo,
            'tipo_acao': 'Ação de Cobrança',
            'vara': '1ª Vara Cível',
            'comarca': 'São Paulo',
            'valor_causa': 50000.00,
            'data_distribuicao': '2024-01-15',
            'status': 'ativo',
            'observacoes': f'Processo importado do DJEN em {datetime.now().strftime("%d/%m/%Y %H:%M")}'
        }
        
        return jsonify({
            'success': True,
            'message': 'Dados importados do DJEN com sucesso',
            'data': dados_djen
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/honorarios', methods=['GET'])
def listar_honorarios():
    """Lista todos os honorários"""
    try:
        honorarios = Honorario.query.order_by(Honorario.data_vencimento).all()
        return jsonify({
            'success': True,
            'data': [honorario.to_dict() for honorario in honorarios]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/honorarios', methods=['POST'])
def criar_honorario():
    """Cria um novo honorário"""
    try:
        from flask import request
        data = request.get_json()
        
        # Validações básicas
        if not data.get('cliente_id'):
            return jsonify({'success': False, 'error': 'Cliente é obrigatório'}), 400
        
        if not data.get('valor'):
            return jsonify({'success': False, 'error': 'Valor é obrigatório'}), 400
        
        if not data.get('data_vencimento'):
            return jsonify({'success': False, 'error': 'Data de vencimento é obrigatória'}), 400
        
        # Verificar se cliente existe
        cliente = Cliente.query.get(data['cliente_id'])
        if not cliente:
            return jsonify({'success': False, 'error': 'Cliente não encontrado'}), 404
        
        # Criar novo honorário
        honorario = Honorario(
            cliente_id=data['cliente_id'],
            processo_id=data.get('processo_id'),
            tipo_honorario=data.get('tipo_honorario', 'inicial'),
            valor=float(data['valor']),
            forma_pagamento=data.get('forma_pagamento', 'a_vista'),
            parcelas=int(data.get('parcelas', 1)),
            data_vencimento=datetime.strptime(data['data_vencimento'], '%Y-%m-%d').date(),
            descricao=data.get('descricao')
        )
        
        db.session.add(honorario)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Honorário criado com sucesso',
            'data': honorario.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/indicacoes', methods=['GET'])
def listar_indicacoes():
    """Lista todas as indicações"""
    try:
        indicacoes = Indicacao.query.order_by(Indicacao.data_criacao.desc()).all()
        return jsonify({
            'success': True,
            'data': [indicacao.to_dict() for indicacao in indicacoes]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/indicacoes', methods=['POST'])
def criar_indicacao():
    """Cria uma nova indicação"""
    try:
        from flask import request
        data = request.get_json()
        
        # Validações básicas
        if not data.get('nome_indicado'):
            return jsonify({'success': False, 'error': 'Nome do indicado é obrigatório'}), 400
        
        if not data.get('email_indicado'):
            return jsonify({'success': False, 'error': 'Email do indicado é obrigatório'}), 400
        
        # Criar nova indicação
        indicacao = Indicacao(
            nome_indicado=data['nome_indicado'],
            email_indicado=data['email_indicado'],
            telefone_indicado=data.get('telefone_indicado'),
            observacoes=data.get('observacoes'),
            comissao_percentual=float(data.get('comissao_percentual', 10.0))
        )
        
        db.session.add(indicacao)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Indicação criada com sucesso',
            'data': indicacao.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/links-indicacao', methods=['POST'])
def criar_link_indicacao():
    """Cria um novo link de indicação"""
    try:
        from flask import request
        import uuid
        data = request.get_json()
        
        # Validações básicas
        if not data.get('titulo'):
            return jsonify({'success': False, 'error': 'Título é obrigatório'}), 400
        
        # Gerar código único
        codigo = data.get('codigo') or str(uuid.uuid4())[:8]
        
        # Verificar se código já existe
        link_existente = LinkIndicacao.query.filter_by(codigo=codigo).first()
        if link_existente:
            codigo = str(uuid.uuid4())[:8]  # Gerar novo código
        
        # Criar novo link
        link = LinkIndicacao(
            codigo=codigo,
            titulo=data['titulo'],
            descricao=data.get('descricao'),
            comissao_percentual=float(data.get('comissao_percentual', 10.0)),
            data_expiracao=datetime.strptime(data['data_expiracao'], '%Y-%m-%d') if data.get('data_expiracao') else None
        )
        
        db.session.add(link)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Link de indicação criado com sucesso',
            'data': link.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/dashboard/stats', methods=['GET'])
def dashboard_stats():
    """Estatísticas gerais do dashboard"""
    try:
        # Estatísticas básicas
        total_clientes = Cliente.query.filter(Cliente.ativo == True).count()
        total_leads = Lead.query.count()
        leads_em_andamento = Lead.query.filter(Lead.status.in_(['novo', 'em_negociacao'])).count()
        processos_ativos = Processo.query.filter_by(status='ativo').count()
        
        # Prazos próximos (simulado)
        prazos_proximos = 3
        
        # Honorários
        total_honorarios_pendentes = db.session.query(db.func.sum(Honorario.valor - Honorario.valor_pago)).filter(
            Honorario.status.in_(['pendente', 'parcial'])
        ).scalar() or 0
        
        total_honorarios_pagos = db.session.query(db.func.sum(Honorario.valor_pago)).scalar() or 0
        
        return jsonify({
            'success': True,
            'data': {
                'total_clientes': total_clientes,
                'total_leads': total_leads,
                'leads_em_andamento': leads_em_andamento,
                'processos_ativos': processos_ativos,
                'prazos_proximos': prazos_proximos,
                'total_honorarios_pendentes': total_honorarios_pendentes,
                'total_honorarios_pagos': total_honorarios_pagos,
                'crescimento_clientes': '+12%',
                'crescimento_leads': '+15%',
                'crescimento_processos': '+8%'
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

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

if __name__ == '__main__':
    # Criar dados de exemplo se não existirem
    with app.app_context():
        if Cliente.query.count() == 0:
            criar_dados_exemplo()
    
    app.run(host='0.0.0.0', port=5000, debug=True)

