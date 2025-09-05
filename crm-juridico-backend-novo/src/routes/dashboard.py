from flask import Blueprint, jsonify
from src.models.all_models import db, Cliente, Lead, Processo, PrazoProcesso, Honorario, Indicacao
from datetime import datetime, date, timedelta

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard/stats', methods=['GET'])
def dashboard_stats():
    """Estatísticas gerais do dashboard"""
    try:
        # Estatísticas de clientes
        total_clientes = Cliente.query.filter(Cliente.ativo == True).count()
        
        # Estatísticas de leads
        total_leads = Lead.query.count()
        leads_em_andamento = Lead.query.filter(Lead.status.in_(['novo', 'em_negociacao'])).count()
        leads_convertidos = Lead.query.filter_by(status='convertido').count()
        
        # Taxa de conversão de leads
        taxa_conversao_leads = (leads_convertidos / total_leads * 100) if total_leads > 0 else 0
        
        # Estatísticas de processos
        processos_ativos = Processo.query.filter_by(status='ativo').count()
        total_processos = Processo.query.count()
        
        # Prazos próximos (próximos 7 dias)
        data_limite = date.today() + timedelta(days=7)
        prazos_proximos = PrazoProcesso.query.filter(
            PrazoProcesso.data_vencimento <= data_limite,
            PrazoProcesso.status == 'pendente'
        ).count()
        
        # Estatísticas financeiras
        total_honorarios_pendentes = db.session.query(db.func.sum(Honorario.valor - Honorario.valor_pago)).filter(
            Honorario.status.in_(['pendente', 'parcial'])
        ).scalar() or 0
        
        total_honorarios_pagos = db.session.query(db.func.sum(Honorario.valor_pago)).scalar() or 0
        
        # Honorários em atraso
        honorarios_atrasados = Honorario.query.filter(
            Honorario.status.in_(['pendente', 'parcial']),
            Honorario.data_vencimento < date.today()
        ).count()
        
        # Crescimento mensal (comparar com mês anterior)
        inicio_mes_atual = date.today().replace(day=1)
        inicio_mes_anterior = (inicio_mes_atual - timedelta(days=1)).replace(day=1)
        
        clientes_mes_atual = Cliente.query.filter(
            Cliente.data_criacao >= inicio_mes_atual,
            Cliente.ativo == True
        ).count()
        
        clientes_mes_anterior = Cliente.query.filter(
            Cliente.data_criacao >= inicio_mes_anterior,
            Cliente.data_criacao < inicio_mes_atual,
            Cliente.ativo == True
        ).count()
        
        crescimento_clientes = ((clientes_mes_atual - clientes_mes_anterior) / clientes_mes_anterior * 100) if clientes_mes_anterior > 0 else 0
        
        # Leads por origem
        leads_por_origem = db.session.query(
            Lead.origem,
            db.func.count(Lead.id).label('total')
        ).group_by(Lead.origem).all()
        
        # Indicações
        total_indicacoes = Indicacao.query.count()
        indicacoes_convertidas = Indicacao.query.filter_by(status='convertido').count()
        
        return jsonify({
            'success': True,
            'data': {
                'clientes': {
                    'total': total_clientes,
                    'crescimento_mensal': round(crescimento_clientes, 1)
                },
                'leads': {
                    'total': total_leads,
                    'em_andamento': leads_em_andamento,
                    'convertidos': leads_convertidos,
                    'taxa_conversao': round(taxa_conversao_leads, 1),
                    'por_origem': [{'origem': origem, 'total': total} for origem, total in leads_por_origem]
                },
                'processos': {
                    'ativos': processos_ativos,
                    'total': total_processos,
                    'prazos_proximos': prazos_proximos
                },
                'financeiro': {
                    'honorarios_pendentes': float(total_honorarios_pendentes),
                    'honorarios_pagos': float(total_honorarios_pagos),
                    'honorarios_atrasados': honorarios_atrasados
                },
                'indicacoes': {
                    'total': total_indicacoes,
                    'convertidas': indicacoes_convertidas
                }
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar estatísticas: {str(e)}'
        }), 500

@dashboard_bp.route('/dashboard/recent-activities', methods=['GET'])
def recent_activities():
    """Atividades recentes do sistema"""
    try:
        activities = []
        
        # Clientes recentes (últimos 5)
        clientes_recentes = Cliente.query.filter(Cliente.ativo == True).order_by(Cliente.data_criacao.desc()).limit(5).all()
        for cliente in clientes_recentes:
            activities.append({
                'tipo': 'cliente',
                'titulo': f'Novo cliente: {cliente.nome}',
                'data': cliente.data_criacao.isoformat(),
                'icone': 'user-plus'
            })
        
        # Leads recentes (últimos 5)
        leads_recentes = Lead.query.order_by(Lead.data_criacao.desc()).limit(5).all()
        for lead in leads_recentes:
            activities.append({
                'tipo': 'lead',
                'titulo': f'Novo lead: {lead.nome}',
                'data': lead.data_criacao.isoformat(),
                'icone': 'user-check'
            })
        
        # Processos recentes (últimos 5)
        processos_recentes = Processo.query.order_by(Processo.data_criacao.desc()).limit(5).all()
        for processo in processos_recentes:
            activities.append({
                'tipo': 'processo',
                'titulo': f'Novo processo: {processo.numero_processo}',
                'data': processo.data_criacao.isoformat(),
                'icone': 'file-text'
            })
        
        # Honorários recentes (últimos 5)
        honorarios_recentes = Honorario.query.order_by(Honorario.data_criacao.desc()).limit(5).all()
        for honorario in honorarios_recentes:
            activities.append({
                'tipo': 'honorario',
                'titulo': f'Novo honorário: R$ {honorario.valor:,.2f}',
                'data': honorario.data_criacao.isoformat(),
                'icone': 'dollar-sign'
            })
        
        # Ordenar por data (mais recente primeiro)
        activities.sort(key=lambda x: x['data'], reverse=True)
        
        return jsonify({
            'success': True,
            'data': activities[:10]  # Retornar apenas os 10 mais recentes
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar atividades recentes: {str(e)}'
        }), 500

@dashboard_bp.route('/dashboard/alerts', methods=['GET'])
def dashboard_alerts():
    """Alertas importantes do sistema"""
    try:
        alerts = []
        
        # Prazos vencendo (próximos 3 dias)
        data_limite = date.today() + timedelta(days=3)
        prazos_vencendo = PrazoProcesso.query.filter(
            PrazoProcesso.data_vencimento <= data_limite,
            PrazoProcesso.data_vencimento >= date.today(),
            PrazoProcesso.status == 'pendente'
        ).all()
        
        for prazo in prazos_vencendo:
            dias_restantes = (prazo.data_vencimento - date.today()).days
            alerts.append({
                'tipo': 'prazo',
                'nivel': 'warning' if dias_restantes > 1 else 'danger',
                'titulo': f'Prazo vencendo: {prazo.titulo}',
                'descricao': f'Vence em {dias_restantes} dia(s) - Processo: {prazo.processo.numero_processo}',
                'data': prazo.data_vencimento.isoformat()
            })
        
        # Honorários em atraso
        honorarios_atrasados = Honorario.query.filter(
            Honorario.status.in_(['pendente', 'parcial']),
            Honorario.data_vencimento < date.today()
        ).all()
        
        for honorario in honorarios_atrasados:
            dias_atraso = (date.today() - honorario.data_vencimento).days
            alerts.append({
                'tipo': 'honorario',
                'nivel': 'danger',
                'titulo': f'Honorário em atraso: {honorario.cliente.nome}',
                'descricao': f'R$ {honorario.valor - honorario.valor_pago:,.2f} - {dias_atraso} dia(s) de atraso',
                'data': honorario.data_vencimento.isoformat()
            })
        
        # Leads sem interação há mais de 7 dias
        data_limite_leads = datetime.now() - timedelta(days=7)
        leads_sem_interacao = Lead.query.filter(
            Lead.status.in_(['novo', 'em_negociacao']),
            Lead.data_atualizacao < data_limite_leads
        ).all()
        
        for lead in leads_sem_interacao:
            dias_sem_interacao = (datetime.now() - lead.data_atualizacao).days
            alerts.append({
                'tipo': 'lead',
                'nivel': 'warning',
                'titulo': f'Lead sem interação: {lead.nome}',
                'descricao': f'{dias_sem_interacao} dias sem atualização',
                'data': lead.data_atualizacao.isoformat()
            })
        
        # Ordenar por nível de prioridade e data
        priority_order = {'danger': 0, 'warning': 1, 'info': 2}
        alerts.sort(key=lambda x: (priority_order.get(x['nivel'], 3), x['data']))
        
        return jsonify({
            'success': True,
            'data': alerts[:15]  # Retornar apenas os 15 mais importantes
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar alertas: {str(e)}'
        }), 500

@dashboard_bp.route('/dashboard/financial-summary', methods=['GET'])
def financial_summary():
    """Resumo financeiro detalhado"""
    try:
        # Honorários por status
        honorarios_por_status = db.session.query(
            Honorario.status,
            db.func.count(Honorario.id).label('quantidade'),
            db.func.sum(Honorario.valor).label('valor_total'),
            db.func.sum(Honorario.valor_pago).label('valor_pago')
        ).group_by(Honorario.status).all()
        
        # Receita mensal (últimos 6 meses)
        receita_mensal = []
        for i in range(6):
            data_inicio = (date.today().replace(day=1) - timedelta(days=i*30)).replace(day=1)
            data_fim = (data_inicio + timedelta(days=32)).replace(day=1) - timedelta(days=1)
            
            receita = db.session.query(db.func.sum(Honorario.valor_pago)).filter(
                Honorario.data_pagamento >= data_inicio,
                Honorario.data_pagamento <= data_fim
            ).scalar() or 0
            
            receita_mensal.append({
                'mes': data_inicio.strftime('%Y-%m'),
                'receita': float(receita)
            })
        
        receita_mensal.reverse()  # Ordem cronológica
        
        # Honorários por tipo
        honorarios_por_tipo = db.session.query(
            Honorario.tipo_honorario,
            db.func.count(Honorario.id).label('quantidade'),
            db.func.sum(Honorario.valor).label('valor_total')
        ).group_by(Honorario.tipo_honorario).all()
        
        return jsonify({
            'success': True,
            'data': {
                'por_status': [
                    {
                        'status': status,
                        'quantidade': quantidade,
                        'valor_total': float(valor_total or 0),
                        'valor_pago': float(valor_pago or 0)
                    }
                    for status, quantidade, valor_total, valor_pago in honorarios_por_status
                ],
                'receita_mensal': receita_mensal,
                'por_tipo': [
                    {
                        'tipo': tipo,
                        'quantidade': quantidade,
                        'valor_total': float(valor_total or 0)
                    }
                    for tipo, quantidade, valor_total in honorarios_por_tipo
                ]
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar resumo financeiro: {str(e)}'
        }), 500

