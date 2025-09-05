from flask import Blueprint, request, jsonify
from src.models.all_models import db, Lead, InteracaoLead, Cliente
from datetime import datetime

lead_bp = Blueprint('lead', __name__)

@lead_bp.route('/leads', methods=['GET'])
def listar_leads():
    """Lista todos os leads"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        status = request.args.get('status')
        search = request.args.get('search', '')
        
        query = Lead.query
        
        if status:
            query = query.filter(Lead.status == status)
        
        if search:
            query = query.filter(
                db.or_(
                    Lead.nome.ilike(f'%{search}%'),
                    Lead.email.ilike(f'%{search}%'),
                    Lead.telefone.ilike(f'%{search}%'),
                    Lead.assunto.ilike(f'%{search}%')
                )
            )
        
        leads = query.order_by(Lead.data_criacao.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': [lead.to_dict() for lead in leads.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': leads.total,
                'pages': leads.pages
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@lead_bp.route('/leads/kanban', methods=['GET'])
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

@lead_bp.route('/leads', methods=['POST'])
def criar_lead():
    """Cria um novo lead"""
    try:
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

@lead_bp.route('/leads/<int:lead_id>', methods=['GET'])
def obter_lead(lead_id):
    """Obtém um lead específico"""
    try:
        lead = Lead.query.get_or_404(lead_id)
        lead_dict = lead.to_dict()
        
        # Incluir interações
        interacoes = InteracaoLead.query.filter_by(lead_id=lead_id).order_by(InteracaoLead.data_interacao.desc()).all()
        lead_dict['interacoes'] = [interacao.to_dict() for interacao in interacoes]
        
        return jsonify({
            'success': True,
            'data': lead_dict
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@lead_bp.route('/leads/<int:lead_id>/status', methods=['PUT'])
def atualizar_status_lead(lead_id):
    """Atualiza o status de um lead"""
    try:
        lead = Lead.query.get_or_404(lead_id)
        data = request.get_json()
        
        novo_status = data.get('status')
        if novo_status not in ['novo', 'em_negociacao', 'convertido', 'perdido']:
            return jsonify({'success': False, 'error': 'Status inválido'}), 400
        
        lead.status = novo_status
        lead.data_atualizacao = datetime.utcnow()
        
        # Se convertido, marcar data de conversão
        if novo_status == 'convertido':
            lead.data_conversao = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Status do lead atualizado com sucesso',
            'data': lead.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@lead_bp.route('/leads/<int:lead_id>/converter', methods=['POST'])
def converter_lead_cliente(lead_id):
    """Converte um lead em cliente"""
    try:
        lead = Lead.query.get_or_404(lead_id)
        data = request.get_json()
        
        if lead.status == 'convertido':
            return jsonify({'success': False, 'error': 'Lead já foi convertido'}), 400
        
        # Criar cliente a partir do lead
        cliente = Cliente(
            nome=lead.nome,
            email=lead.email or '',
            telefone=lead.telefone,
            cpf_cnpj=data.get('cpf_cnpj', ''),
            tipo_pessoa=data.get('tipo_pessoa', 'fisica'),
            endereco=data.get('endereco'),
            cidade=data.get('cidade'),
            estado=data.get('estado'),
            cep=data.get('cep'),
            observacoes=f"Convertido do lead: {lead.assunto}\n{lead.observacoes or ''}"
        )
        
        db.session.add(cliente)
        db.session.flush()  # Para obter o ID do cliente
        
        # Atualizar lead
        lead.status = 'convertido'
        lead.data_conversao = datetime.utcnow()
        lead.cliente_id = cliente.id
        lead.data_atualizacao = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Lead convertido em cliente com sucesso',
            'data': {
                'lead': lead.to_dict(),
                'cliente': cliente.to_dict()
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@lead_bp.route('/leads/<int:lead_id>/interacoes', methods=['POST'])
def criar_interacao_lead(lead_id):
    """Cria uma nova interação para um lead"""
    try:
        lead = Lead.query.get_or_404(lead_id)
        data = request.get_json()
        
        if not data.get('tipo'):
            return jsonify({'success': False, 'error': 'Tipo de interação é obrigatório'}), 400
        
        if not data.get('descricao'):
            return jsonify({'success': False, 'error': 'Descrição é obrigatória'}), 400
        
        interacao = InteracaoLead(
            lead_id=lead_id,
            tipo=data['tipo'],
            descricao=data['descricao'],
            usuario_id=data.get('usuario_id')
        )
        
        db.session.add(interacao)
        
        # Atualizar data de atualização do lead
        lead.data_atualizacao = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Interação criada com sucesso',
            'data': interacao.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@lead_bp.route('/leads/stats', methods=['GET'])
def stats_leads():
    """Estatísticas dos leads"""
    try:
        total_leads = Lead.query.count()
        leads_novo = Lead.query.filter_by(status='novo').count()
        leads_negociacao = Lead.query.filter_by(status='em_negociacao').count()
        leads_convertido = Lead.query.filter_by(status='convertido').count()
        leads_perdido = Lead.query.filter_by(status='perdido').count()
        
        # Taxa de conversão
        taxa_conversao = (leads_convertido / total_leads * 100) if total_leads > 0 else 0
        
        # Leads criados este mês
        from datetime import datetime, timedelta
        inicio_mes = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        leads_mes = Lead.query.filter(Lead.data_criacao >= inicio_mes).count()
        
        # Valor estimado total
        valor_estimado_total = db.session.query(db.func.sum(Lead.valor_estimado)).filter(
            Lead.valor_estimado.isnot(None)
        ).scalar() or 0
        
        return jsonify({
            'success': True,
            'data': {
                'total_leads': total_leads,
                'leads_novo': leads_novo,
                'leads_em_negociacao': leads_negociacao,
                'leads_convertido': leads_convertido,
                'leads_perdido': leads_perdido,
                'taxa_conversao': round(taxa_conversao, 2),
                'novos_leads_mes': leads_mes,
                'valor_estimado_total': valor_estimado_total
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

