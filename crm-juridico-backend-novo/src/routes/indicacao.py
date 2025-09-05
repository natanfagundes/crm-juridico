from flask import Blueprint, request, jsonify
from src.models.all_models import db, Indicacao, LinkIndicacao, AcessoLinkIndicacao, ComissaoIndicacao, Cliente
from datetime import datetime
import uuid

indicacao_bp = Blueprint('indicacao', __name__)

@indicacao_bp.route('/indicacoes', methods=['GET'])
def listar_indicacoes():
    """Lista todas as indicações"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        status = request.args.get('status')
        search = request.args.get('search', '')
        
        query = Indicacao.query
        
        if status:
            query = query.filter(Indicacao.status == status)
        
        if search:
            query = query.filter(
                db.or_(
                    Indicacao.nome_indicado.ilike(f'%{search}%'),
                    Indicacao.email_indicado.ilike(f'%{search}%'),
                    Indicacao.telefone_indicado.ilike(f'%{search}%')
                )
            )
        
        indicacoes = query.order_by(Indicacao.data_criacao.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': [indicacao.to_dict() for indicacao in indicacoes.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': indicacoes.total,
                'pages': indicacoes.pages
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@indicacao_bp.route('/indicacoes', methods=['POST'])
def criar_indicacao():
    """Cria uma nova indicação"""
    try:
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

@indicacao_bp.route('/indicacoes/<int:indicacao_id>/converter', methods=['POST'])
def converter_indicacao(indicacao_id):
    """Converte uma indicação em cliente"""
    try:
        indicacao = Indicacao.query.get_or_404(indicacao_id)
        data = request.get_json()
        
        if indicacao.status == 'convertido':
            return jsonify({'success': False, 'error': 'Indicação já foi convertida'}), 400
        
        # Criar cliente a partir da indicação
        cliente = Cliente(
            nome=indicacao.nome_indicado,
            email=indicacao.email_indicado,
            telefone=indicacao.telefone_indicado or '',
            cpf_cnpj=data.get('cpf_cnpj', ''),
            tipo_pessoa=data.get('tipo_pessoa', 'fisica'),
            endereco=data.get('endereco'),
            cidade=data.get('cidade'),
            estado=data.get('estado'),
            cep=data.get('cep'),
            observacoes=f"Cliente convertido da indicação\n{indicacao.observacoes or ''}"
        )
        
        db.session.add(cliente)
        db.session.flush()  # Para obter o ID do cliente
        
        # Atualizar indicação
        indicacao.status = 'convertido'
        indicacao.data_conversao = datetime.utcnow()
        indicacao.cliente_id = cliente.id
        indicacao.data_atualizacao = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Indicação convertida em cliente com sucesso',
            'data': {
                'indicacao': indicacao.to_dict(),
                'cliente': cliente.to_dict()
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@indicacao_bp.route('/indicacoes/dashboard', methods=['GET'])
def dashboard_indicacoes():
    """Dashboard de indicações"""
    try:
        # Estatísticas gerais
        total_indicacoes = Indicacao.query.count()
        indicacoes_convertidas = Indicacao.query.filter_by(status='convertido').count()
        indicacoes_pendentes = Indicacao.query.filter_by(status='pendente').count()
        indicacoes_perdidas = Indicacao.query.filter_by(status='perdido').count()
        
        # Taxa de conversão
        taxa_conversao = (indicacoes_convertidas / total_indicacoes * 100) if total_indicacoes > 0 else 0
        
        # Comissões
        total_comissoes_geradas = db.session.query(db.func.sum(Indicacao.valor_comissao_gerada)).scalar() or 0
        comissoes_pendentes = db.session.query(db.func.sum(ComissaoIndicacao.valor_comissao)).filter(
            ComissaoIndicacao.status == 'pendente'
        ).scalar() or 0
        comissoes_pagas = db.session.query(db.func.sum(ComissaoIndicacao.valor_comissao)).filter(
            ComissaoIndicacao.status == 'pago'
        ).scalar() or 0
        
        # Indicações recentes
        indicacoes_recentes = Indicacao.query.order_by(Indicacao.data_criacao.desc()).limit(5).all()
        
        return jsonify({
            'success': True,
            'data': {
                'indicacoes': {
                    'total': total_indicacoes,
                    'convertidas': indicacoes_convertidas,
                    'pendentes': indicacoes_pendentes,
                    'perdidas': indicacoes_perdidas,
                    'taxa_conversao': round(taxa_conversao, 2)
                },
                'comissoes': {
                    'total_gerado': total_comissoes_geradas,
                    'pendentes': comissoes_pendentes,
                    'pagas': comissoes_pagas
                },
                'indicacoes_recentes': [indicacao.to_dict() for indicacao in indicacoes_recentes]
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Rotas para Links de Indicação

@indicacao_bp.route('/links-indicacao', methods=['GET'])
def listar_links_indicacao():
    """Lista todos os links de indicação"""
    try:
        links = LinkIndicacao.query.order_by(LinkIndicacao.data_criacao.desc()).all()
        return jsonify({
            'success': True,
            'data': [link.to_dict() for link in links]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@indicacao_bp.route('/links-indicacao', methods=['POST'])
def criar_link_indicacao():
    """Cria um novo link de indicação"""
    try:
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

@indicacao_bp.route('/links-indicacao/<codigo>', methods=['GET'])
def acessar_link_indicacao(codigo):
    """Acessa um link de indicação (página pública)"""
    try:
        link = LinkIndicacao.query.filter_by(codigo=codigo).first_or_404()
        
        # Verificar se link está ativo
        if not link.ativo:
            return jsonify({'success': False, 'error': 'Link inativo'}), 404
        
        # Verificar se não expirou
        if link.data_expiracao and link.data_expiracao < datetime.now():
            return jsonify({'success': False, 'error': 'Link expirado'}), 404
        
        # Registrar acesso
        ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.environ.get('REMOTE_ADDR'))
        user_agent = request.headers.get('User-Agent')
        
        acesso = AcessoLinkIndicacao(
            link_id=link.id,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        db.session.add(acesso)
        
        # Incrementar contador de cliques
        link.total_cliques += 1
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': {
                'titulo': link.titulo,
                'descricao': link.descricao,
                'codigo': link.codigo
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@indicacao_bp.route('/links-indicacao/<codigo>/converter', methods=['POST'])
def converter_link_indicacao(codigo):
    """Converte um acesso de link em cliente"""
    try:
        link = LinkIndicacao.query.filter_by(codigo=codigo).first_or_404()
        data = request.get_json()
        
        # Criar cliente
        cliente = Cliente(
            nome=data['nome'],
            email=data['email'],
            telefone=data.get('telefone', ''),
            cpf_cnpj=data.get('cpf_cnpj', ''),
            tipo_pessoa=data.get('tipo_pessoa', 'fisica'),
            observacoes=f"Cliente convertido via link de indicação: {link.titulo}"
        )
        
        db.session.add(cliente)
        db.session.flush()
        
        # Atualizar contador de conversões do link
        link.total_conversoes += 1
        
        # Marcar último acesso como convertido
        ultimo_acesso = AcessoLinkIndicacao.query.filter_by(link_id=link.id).order_by(AcessoLinkIndicacao.data_acesso.desc()).first()
        if ultimo_acesso:
            ultimo_acesso.converteu = True
            ultimo_acesso.cliente_id = cliente.id
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Conversão registrada com sucesso',
            'data': cliente.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@indicacao_bp.route('/indicacoes/stats', methods=['GET'])
def stats_indicacoes():
    """Estatísticas das indicações"""
    try:
        total_indicacoes = Indicacao.query.count()
        indicacoes_convertidas = Indicacao.query.filter_by(status='convertido').count()
        indicacoes_pendentes = Indicacao.query.filter_by(status='pendente').count()
        
        # Taxa de conversão
        taxa_conversao = (indicacoes_convertidas / total_indicacoes * 100) if total_indicacoes > 0 else 0
        
        # Comissões
        total_comissoes = db.session.query(db.func.sum(Indicacao.valor_comissao_gerada)).scalar() or 0
        
        # Links ativos
        links_ativos = LinkIndicacao.query.filter_by(ativo=True).count()
        
        # Indicações criadas este mês
        inicio_mes = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        indicacoes_mes = Indicacao.query.filter(Indicacao.data_criacao >= inicio_mes).count()
        
        return jsonify({
            'success': True,
            'data': {
                'total_indicacoes': total_indicacoes,
                'indicacoes_convertidas': indicacoes_convertidas,
                'indicacoes_pendentes': indicacoes_pendentes,
                'taxa_conversao': round(taxa_conversao, 2),
                'total_comissoes_geradas': total_comissoes,
                'links_ativos': links_ativos,
                'novas_indicacoes_mes': indicacoes_mes
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

