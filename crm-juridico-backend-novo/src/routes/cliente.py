from flask import Blueprint, request, jsonify
from src.models.all_models import db, Cliente
from datetime import datetime

cliente_bp = Blueprint('cliente', __name__)

@cliente_bp.route('/clientes', methods=['GET'])
def listar_clientes():
    """Lista todos os clientes"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        search = request.args.get('search', '')
        
        query = Cliente.query.filter(Cliente.ativo == True)
        
        if search:
            query = query.filter(
                db.or_(
                    Cliente.nome.ilike(f'%{search}%'),
                    Cliente.email.ilike(f'%{search}%'),
                    Cliente.cpf_cnpj.ilike(f'%{search}%')
                )
            )
        
        clientes = query.order_by(Cliente.data_criacao.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': {
                'clientes': [cliente.to_dict() for cliente in clientes.items],
                'pagination': {
                    'page': clientes.page,
                    'pages': clientes.pages,
                    'per_page': clientes.per_page,
                    'total': clientes.total,
                    'has_next': clientes.has_next,
                    'has_prev': clientes.has_prev
                }
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao listar clientes: {str(e)}'
        }), 500

@cliente_bp.route('/clientes/<int:cliente_id>', methods=['GET'])
def obter_cliente(cliente_id):
    """Obtém um cliente específico"""
    try:
        cliente = Cliente.query.get_or_404(cliente_id)
        
        if not cliente.ativo:
            return jsonify({
                'success': False,
                'message': 'Cliente não encontrado'
            }), 404
        
        return jsonify({
            'success': True,
            'data': cliente.to_dict()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao obter cliente: {str(e)}'
        }), 500

@cliente_bp.route('/clientes', methods=['POST'])
def criar_cliente():
    """Cria um novo cliente"""
    try:
        data = request.get_json()
        
        # Validações obrigatórias
        required_fields = ['nome', 'email', 'cpf_cnpj', 'tipo_pessoa']
        for field in required_fields:
            if not data or not data.get(field):
                return jsonify({
                    'success': False,
                    'message': f'Campo {field} é obrigatório'
                }), 400
        
        # Verificar se CPF/CNPJ já existe
        cpf_cnpj_existente = Cliente.query.filter_by(cpf_cnpj=data['cpf_cnpj']).first()
        if cpf_cnpj_existente:
            return jsonify({
                'success': False,
                'message': 'CPF/CNPJ já cadastrado'
            }), 409
        
        # Criar novo cliente
        cliente = Cliente(
            nome=data['nome'],
            email=data['email'],
            telefone=data.get('telefone'),
            cpf_cnpj=data['cpf_cnpj'],
            tipo_pessoa=data['tipo_pessoa'],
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
        return jsonify({
            'success': False,
            'message': f'Erro ao criar cliente: {str(e)}'
        }), 500

@cliente_bp.route('/clientes/<int:cliente_id>', methods=['PUT'])
def atualizar_cliente(cliente_id):
    """Atualiza um cliente existente"""
    try:
        cliente = Cliente.query.get_or_404(cliente_id)
        data = request.get_json()
        
        if not cliente.ativo:
            return jsonify({
                'success': False,
                'message': 'Cliente não encontrado'
            }), 404
        
        # Verificar se CPF/CNPJ já existe (exceto o próprio cliente)
        if 'cpf_cnpj' in data:
            cpf_cnpj_existente = Cliente.query.filter(
                Cliente.cpf_cnpj == data['cpf_cnpj'],
                Cliente.id != cliente_id
            ).first()
            if cpf_cnpj_existente:
                return jsonify({
                    'success': False,
                    'message': 'CPF/CNPJ já cadastrado'
                }), 409
        
        # Atualizar campos
        campos_atualizaveis = [
            'nome', 'email', 'telefone', 'cpf_cnpj', 'tipo_pessoa',
            'endereco', 'cidade', 'estado', 'cep', 'observacoes'
        ]
        
        for campo in campos_atualizaveis:
            if campo in data:
                setattr(cliente, campo, data[campo])
        
        cliente.data_atualizacao = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Cliente atualizado com sucesso',
            'data': cliente.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erro ao atualizar cliente: {str(e)}'
        }), 500

@cliente_bp.route('/clientes/<int:cliente_id>', methods=['DELETE'])
def excluir_cliente(cliente_id):
    """Exclui (desativa) um cliente"""
    try:
        cliente = Cliente.query.get_or_404(cliente_id)
        
        if not cliente.ativo:
            return jsonify({
                'success': False,
                'message': 'Cliente não encontrado'
            }), 404
        
        # Soft delete - apenas desativa o cliente
        cliente.ativo = False
        cliente.data_atualizacao = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Cliente excluído com sucesso'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erro ao excluir cliente: {str(e)}'
        }), 500

@cliente_bp.route('/clientes/search', methods=['GET'])
def buscar_clientes():
    """Busca clientes por termo"""
    try:
        termo = request.args.get('q', '').strip()
        
        if not termo:
            return jsonify({
                'success': True,
                'data': []
            })
        
        clientes = Cliente.query.filter(
            Cliente.ativo == True,
            db.or_(
                Cliente.nome.ilike(f'%{termo}%'),
                Cliente.email.ilike(f'%{termo}%'),
                Cliente.cpf_cnpj.ilike(f'%{termo}%')
            )
        ).limit(10).all()
        
        return jsonify({
            'success': True,
            'data': [cliente.to_dict() for cliente in clientes]
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar clientes: {str(e)}'
        }), 500

