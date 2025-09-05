from flask import Blueprint, request, jsonify
from src.models.all_models import db, Honorario, ParcelaHonorario, Cliente, Processo
from datetime import datetime, date
from dateutil.relativedelta import relativedelta

honorario_bp = Blueprint('honorario', __name__)

@honorario_bp.route('/honorarios', methods=['GET'])
def listar_honorarios():
    """Lista todos os honorários"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        status = request.args.get('status')
        cliente_id = request.args.get('cliente_id', type=int)
        tipo = request.args.get('tipo')
        
        query = Honorario.query.join(Cliente)
        
        if status:
            query = query.filter(Honorario.status == status)
        
        if cliente_id:
            query = query.filter(Honorario.cliente_id == cliente_id)
        
        if tipo:
            query = query.filter(Honorario.tipo_honorario == tipo)
        
        honorarios = query.order_by(Honorario.data_vencimento).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': [honorario.to_dict() for honorario in honorarios.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': honorarios.total,
                'pages': honorarios.pages
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@honorario_bp.route('/honorarios', methods=['POST'])
def criar_honorario():
    """Cria um novo honorário"""
    try:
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
        
        # Verificar se processo existe (se informado)
        if data.get('processo_id'):
            processo = Processo.query.get(data['processo_id'])
            if not processo:
                return jsonify({'success': False, 'error': 'Processo não encontrado'}), 404
        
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
        db.session.flush()  # Para obter o ID do honorário
        
        # Se for parcelado, criar as parcelas
        if honorario.forma_pagamento == 'parcelado' and honorario.parcelas > 1:
            criar_parcelas_honorario(honorario)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Honorário criado com sucesso',
            'data': honorario.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

def criar_parcelas_honorario(honorario):
    """Cria as parcelas de um honorário parcelado"""
    valor_parcela = honorario.valor / honorario.parcelas
    data_vencimento = honorario.data_vencimento
    
    for i in range(honorario.parcelas):
        parcela = ParcelaHonorario(
            honorario_id=honorario.id,
            numero_parcela=i + 1,
            valor_parcela=valor_parcela,
            data_vencimento=data_vencimento + relativedelta(months=i)
        )
        db.session.add(parcela)

@honorario_bp.route('/honorarios/<int:honorario_id>', methods=['GET'])
def obter_honorario(honorario_id):
    """Obtém um honorário específico"""
    try:
        honorario = Honorario.query.get_or_404(honorario_id)
        honorario_dict = honorario.to_dict()
        
        # Incluir parcelas se existirem
        if honorario.forma_pagamento == 'parcelado':
            parcelas = ParcelaHonorario.query.filter_by(honorario_id=honorario_id).order_by(ParcelaHonorario.numero_parcela).all()
            honorario_dict['parcelas'] = [parcela.to_dict() for parcela in parcelas]
        
        return jsonify({
            'success': True,
            'data': honorario_dict
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@honorario_bp.route('/honorarios/<int:honorario_id>/pagar', methods=['POST'])
def pagar_honorario(honorario_id):
    """Marca um honorário como pago"""
    try:
        honorario = Honorario.query.get_or_404(honorario_id)
        data = request.get_json()
        
        valor_pago = float(data.get('valor_pago', honorario.valor))
        data_pagamento = datetime.strptime(data.get('data_pagamento', datetime.now().strftime('%Y-%m-%d')), '%Y-%m-%d')
        
        honorario.valor_pago += valor_pago
        honorario.data_pagamento = data_pagamento
        
        # Atualizar status baseado no valor pago
        if honorario.valor_pago >= honorario.valor:
            honorario.status = 'pago'
        elif honorario.valor_pago > 0:
            honorario.status = 'parcial'
        
        honorario.data_atualizacao = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Pagamento registrado com sucesso',
            'data': honorario.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@honorario_bp.route('/honorarios/dashboard', methods=['GET'])
def dashboard_honorarios():
    """Dashboard financeiro com resumo dos honorários"""
    try:
        # Resumo financeiro
        total_pendente = db.session.query(db.func.sum(Honorario.valor - Honorario.valor_pago)).filter(
            Honorario.status.in_(['pendente', 'parcial'])
        ).scalar() or 0
        
        total_pago = db.session.query(db.func.sum(Honorario.valor_pago)).scalar() or 0
        
        total_atrasado = db.session.query(db.func.sum(Honorario.valor - Honorario.valor_pago)).filter(
            Honorario.status.in_(['pendente', 'parcial']),
            Honorario.data_vencimento < date.today()
        ).scalar() or 0
        
        # Honorários por tipo
        honorarios_por_tipo = db.session.query(
            Honorario.tipo_honorario,
            db.func.count(Honorario.id).label('quantidade'),
            db.func.sum(Honorario.valor).label('valor_total')
        ).group_by(Honorario.tipo_honorario).all()
        
        # Honorários por status
        honorarios_por_status = db.session.query(
            Honorario.status,
            db.func.count(Honorario.id).label('quantidade'),
            db.func.sum(Honorario.valor).label('valor_total')
        ).group_by(Honorario.status).all()
        
        # Vencimentos próximos (próximos 30 dias)
        from datetime import timedelta
        data_limite = date.today() + timedelta(days=30)
        
        vencimentos_proximos = db.session.query(Honorario, Cliente).join(
            Cliente, Honorario.cliente_id == Cliente.id
        ).filter(
            Honorario.data_vencimento <= data_limite,
            Honorario.status.in_(['pendente', 'parcial'])
        ).order_by(Honorario.data_vencimento).limit(10).all()
        
        vencimentos_list = []
        for honorario, cliente in vencimentos_proximos:
            honorario_dict = honorario.to_dict()
            honorario_dict['cliente_nome'] = cliente.nome
            
            # Calcular dias para vencimento
            dias_vencimento = (honorario.data_vencimento - date.today()).days
            if dias_vencimento < 0:
                honorario_dict['status_vencimento'] = 'vencido'
                honorario_dict['dias_texto'] = f'{abs(dias_vencimento)} dias vencido'
            elif dias_vencimento == 0:
                honorario_dict['status_vencimento'] = 'hoje'
                honorario_dict['dias_texto'] = 'Vence hoje'
            else:
                honorario_dict['status_vencimento'] = 'proximo'
                honorario_dict['dias_texto'] = f'{dias_vencimento} dias'
            
            vencimentos_list.append(honorario_dict)
        
        return jsonify({
            'success': True,
            'data': {
                'resumo_financeiro': {
                    'total_pendente': total_pendente,
                    'total_pago': total_pago,
                    'total_atrasado': total_atrasado,
                    'carteira_total': total_pendente + total_pago
                },
                'honorarios_por_tipo': [
                    {
                        'tipo': item.tipo_honorario,
                        'quantidade': item.quantidade,
                        'valor_total': float(item.valor_total or 0)
                    }
                    for item in honorarios_por_tipo
                ],
                'honorarios_por_status': [
                    {
                        'status': item.status,
                        'quantidade': item.quantidade,
                        'valor_total': float(item.valor_total or 0)
                    }
                    for item in honorarios_por_status
                ],
                'vencimentos_proximos': vencimentos_list
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@honorario_bp.route('/honorarios/relatorio', methods=['GET'])
def relatorio_honorarios():
    """Relatório detalhado de honorários"""
    try:
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        cliente_id = request.args.get('cliente_id', type=int)
        tipo = request.args.get('tipo')
        status = request.args.get('status')
        
        query = db.session.query(Honorario, Cliente).join(
            Cliente, Honorario.cliente_id == Cliente.id
        )
        
        if data_inicio:
            query = query.filter(Honorario.data_vencimento >= datetime.strptime(data_inicio, '%Y-%m-%d').date())
        
        if data_fim:
            query = query.filter(Honorario.data_vencimento <= datetime.strptime(data_fim, '%Y-%m-%d').date())
        
        if cliente_id:
            query = query.filter(Honorario.cliente_id == cliente_id)
        
        if tipo:
            query = query.filter(Honorario.tipo_honorario == tipo)
        
        if status:
            query = query.filter(Honorario.status == status)
        
        honorarios = query.order_by(Honorario.data_vencimento).all()
        
        relatorio = []
        total_valor = 0
        total_pago = 0
        
        for honorario, cliente in honorarios:
            honorario_dict = honorario.to_dict()
            honorario_dict['cliente_nome'] = cliente.nome
            relatorio.append(honorario_dict)
            
            total_valor += honorario.valor
            total_pago += honorario.valor_pago
        
        return jsonify({
            'success': True,
            'data': {
                'honorarios': relatorio,
                'resumo': {
                    'total_honorarios': len(relatorio),
                    'valor_total': total_valor,
                    'valor_pago': total_pago,
                    'valor_pendente': total_valor - total_pago
                }
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@honorario_bp.route('/honorarios/stats', methods=['GET'])
def stats_honorarios():
    """Estatísticas dos honorários"""
    try:
        total_honorarios = Honorario.query.count()
        honorarios_pendente = Honorario.query.filter_by(status='pendente').count()
        honorarios_pago = Honorario.query.filter_by(status='pago').count()
        honorarios_atrasado = Honorario.query.filter(
            Honorario.status.in_(['pendente', 'parcial']),
            Honorario.data_vencimento < date.today()
        ).count()
        
        # Valor total da carteira
        valor_total = db.session.query(db.func.sum(Honorario.valor)).scalar() or 0
        valor_recebido = db.session.query(db.func.sum(Honorario.valor_pago)).scalar() or 0
        
        # Honorários criados este mês
        inicio_mes = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        honorarios_mes = Honorario.query.filter(Honorario.data_criacao >= inicio_mes).count()
        
        return jsonify({
            'success': True,
            'data': {
                'total_honorarios': total_honorarios,
                'honorarios_pendente': honorarios_pendente,
                'honorarios_pago': honorarios_pago,
                'honorarios_atrasado': honorarios_atrasado,
                'valor_total_carteira': valor_total,
                'valor_recebido': valor_recebido,
                'valor_a_receber': valor_total - valor_recebido,
                'novos_honorarios_mes': honorarios_mes
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

