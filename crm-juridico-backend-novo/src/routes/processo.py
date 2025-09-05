from flask import Blueprint, request, jsonify
from src.models.all_models import db, Processo, PrazoProcesso, MovimentacaoProcesso, Cliente
from datetime import datetime, date
import json
import requests

processo_bp = Blueprint('processo', __name__)

@processo_bp.route('/processos', methods=['GET'])
def listar_processos():
    """Lista todos os processos"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        status = request.args.get('status')
        cliente_id = request.args.get('cliente_id', type=int)
        search = request.args.get('search', '')
        
        query = Processo.query.join(Cliente)
        
        if status:
            query = query.filter(Processo.status == status)
        
        if cliente_id:
            query = query.filter(Processo.cliente_id == cliente_id)
        
        if search:
            query = query.filter(
                db.or_(
                    Processo.numero_processo.ilike(f'%{search}%'),
                    Processo.tipo_acao.ilike(f'%{search}%'),
                    Cliente.nome.ilike(f'%{search}%')
                )
            )
        
        processos = query.order_by(Processo.data_criacao.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': [processo.to_dict() for processo in processos.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': processos.total,
                'pages': processos.pages
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@processo_bp.route('/processos', methods=['POST'])
def criar_processo():
    """Cria um novo processo"""
    try:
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

@processo_bp.route('/processos/importar-djen', methods=['POST'])
def importar_djen():
    """Importa dados de um processo do DJEN"""
    try:
        data = request.get_json()
        numero_processo = data.get('numero_processo')
        
        if not numero_processo:
            return jsonify({'success': False, 'error': 'Número do processo é obrigatório'}), 400
        
        # Simular importação do DJEN (em produção, seria uma integração real)
        dados_djen = simular_consulta_djen(numero_processo)
        
        if not dados_djen:
            return jsonify({'success': False, 'error': 'Processo não encontrado no DJEN'}), 404
        
        return jsonify({
            'success': True,
            'message': 'Dados importados do DJEN com sucesso',
            'data': dados_djen
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

def simular_consulta_djen(numero_processo):
    """Simula uma consulta ao DJEN (em produção seria uma integração real)"""
    # Dados simulados baseados no número do processo
    dados_simulados = {
        'numero_processo': numero_processo,
        'tipo_acao': 'Ação de Cobrança',
        'vara': '1ª Vara Cível',
        'comarca': 'São Paulo',
        'valor_causa': 50000.00,
        'data_distribuicao': '2024-01-15',
        'status': 'ativo',
        'observacoes': f'Processo importado do DJEN em {datetime.now().strftime("%d/%m/%Y %H:%M")}',
        'movimentacoes': [
            {
                'data': '2024-01-15',
                'tipo': 'Distribuição',
                'descricao': 'Processo distribuído para a 1ª Vara Cível'
            },
            {
                'data': '2024-01-20',
                'tipo': 'Citação',
                'descricao': 'Expedido mandado de citação'
            }
        ]
    }
    
    return dados_simulados

@processo_bp.route('/processos/<int:processo_id>', methods=['GET'])
def obter_processo(processo_id):
    """Obtém um processo específico"""
    try:
        processo = Processo.query.get_or_404(processo_id)
        processo_dict = processo.to_dict()
        
        # Incluir prazos
        prazos = PrazoProcesso.query.filter_by(processo_id=processo_id).order_by(PrazoProcesso.data_vencimento).all()
        processo_dict['prazos'] = [prazo.to_dict() for prazo in prazos]
        
        # Incluir movimentações
        movimentacoes = MovimentacaoProcesso.query.filter_by(processo_id=processo_id).order_by(MovimentacaoProcesso.data_movimentacao.desc()).all()
        processo_dict['movimentacoes'] = [mov.to_dict() for mov in movimentacoes]
        
        return jsonify({
            'success': True,
            'data': processo_dict
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@processo_bp.route('/processos/<int:processo_id>/prazos', methods=['POST'])
def criar_prazo_processo(processo_id):
    """Cria um novo prazo para um processo"""
    try:
        processo = Processo.query.get_or_404(processo_id)
        data = request.get_json()
        
        if not data.get('titulo'):
            return jsonify({'success': False, 'error': 'Título é obrigatório'}), 400
        
        if not data.get('data_vencimento'):
            return jsonify({'success': False, 'error': 'Data de vencimento é obrigatória'}), 400
        
        prazo = PrazoProcesso(
            processo_id=processo_id,
            titulo=data['titulo'],
            descricao=data.get('descricao'),
            data_vencimento=datetime.strptime(data['data_vencimento'], '%Y-%m-%d').date(),
            prioridade=data.get('prioridade', 'media')
        )
        
        db.session.add(prazo)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Prazo criado com sucesso',
            'data': prazo.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@processo_bp.route('/processos/<int:processo_id>/movimentacoes', methods=['POST'])
def criar_movimentacao_processo(processo_id):
    """Cria uma nova movimentação para um processo"""
    try:
        processo = Processo.query.get_or_404(processo_id)
        data = request.get_json()
        
        if not data.get('descricao'):
            return jsonify({'success': False, 'error': 'Descrição é obrigatória'}), 400
        
        movimentacao = MovimentacaoProcesso(
            processo_id=processo_id,
            data_movimentacao=datetime.strptime(data.get('data_movimentacao', datetime.now().strftime('%Y-%m-%d')), '%Y-%m-%d').date(),
            tipo_movimentacao=data.get('tipo_movimentacao'),
            descricao=data['descricao'],
            origem=data.get('origem', 'manual')
        )
        
        db.session.add(movimentacao)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Movimentação criada com sucesso',
            'data': movimentacao.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@processo_bp.route('/processos/prazos-proximos', methods=['GET'])
def prazos_proximos():
    """Lista prazos próximos do vencimento"""
    try:
        dias = request.args.get('dias', 7, type=int)
        
        from datetime import timedelta
        data_limite = date.today() + timedelta(days=dias)
        
        prazos = db.session.query(PrazoProcesso, Processo, Cliente).join(
            Processo, PrazoProcesso.processo_id == Processo.id
        ).join(
            Cliente, Processo.cliente_id == Cliente.id
        ).filter(
            PrazoProcesso.data_vencimento <= data_limite,
            PrazoProcesso.status == 'pendente'
        ).order_by(PrazoProcesso.data_vencimento).all()
        
        prazos_list = []
        for prazo, processo, cliente in prazos:
            prazo_dict = prazo.to_dict()
            prazo_dict['processo_numero'] = processo.numero_processo
            prazo_dict['cliente_nome'] = cliente.nome
            
            # Calcular urgência
            dias_restantes = (prazo.data_vencimento - date.today()).days
            if dias_restantes < 0:
                prazo_dict['urgencia'] = 'vencido'
                prazo_dict['tempo_texto'] = f'{abs(dias_restantes)} dias vencido'
            elif dias_restantes == 0:
                prazo_dict['urgencia'] = 'hoje'
                prazo_dict['tempo_texto'] = 'Vence hoje'
            elif dias_restantes <= 2:
                prazo_dict['urgencia'] = 'critico'
                prazo_dict['tempo_texto'] = f'{dias_restantes} dias'
            else:
                prazo_dict['urgencia'] = 'normal'
                prazo_dict['tempo_texto'] = f'{dias_restantes} dias'
            
            prazos_list.append(prazo_dict)
        
        return jsonify({
            'success': True,
            'data': prazos_list
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@processo_bp.route('/processos/stats', methods=['GET'])
def stats_processos():
    """Estatísticas dos processos"""
    try:
        total_processos = Processo.query.count()
        processos_ativo = Processo.query.filter_by(status='ativo').count()
        processos_suspenso = Processo.query.filter_by(status='suspenso').count()
        processos_arquivado = Processo.query.filter_by(status='arquivado').count()
        
        # Prazos próximos (próximos 7 dias)
        from datetime import timedelta
        data_limite = date.today() + timedelta(days=7)
        prazos_proximos = PrazoProcesso.query.filter(
            PrazoProcesso.data_vencimento <= data_limite,
            PrazoProcesso.status == 'pendente'
        ).count()
        
        # Processos criados este mês
        inicio_mes = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        processos_mes = Processo.query.filter(Processo.data_criacao >= inicio_mes).count()
        
        return jsonify({
            'success': True,
            'data': {
                'total_processos': total_processos,
                'processos_ativo': processos_ativo,
                'processos_suspenso': processos_suspenso,
                'processos_arquivado': processos_arquivado,
                'prazos_proximos': prazos_proximos,
                'novos_processos_mes': processos_mes
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

