from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Processo(db.Model):
    __tablename__ = 'processos'
    
    id = db.Column(db.Integer, primary_key=True)
    numero_processo = db.Column(db.String(50), nullable=False, unique=True)
    cliente_id = db.Column(db.Integer, db.ForeignKey('clientes.id'), nullable=False)
    tipo_acao = db.Column(db.String(200))
    vara = db.Column(db.String(200))
    comarca = db.Column(db.String(100))
    status = db.Column(db.String(20), default='ativo')  # ativo, suspenso, arquivado, baixado
    valor_causa = db.Column(db.Float)
    data_distribuicao = db.Column(db.Date)
    observacoes = db.Column(db.Text)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Dados importados do DJEN
    djen_importado = db.Column(db.Boolean, default=False)
    djen_data_importacao = db.Column(db.DateTime)
    djen_dados_originais = db.Column(db.Text)  # JSON com dados originais do DJEN
    
    def to_dict(self):
        return {
            'id': self.id,
            'numero_processo': self.numero_processo,
            'cliente_id': self.cliente_id,
            'cliente_nome': self.cliente.nome if self.cliente else None,
            'tipo_acao': self.tipo_acao,
            'vara': self.vara,
            'comarca': self.comarca,
            'status': self.status,
            'valor_causa': self.valor_causa,
            'data_distribuicao': self.data_distribuicao.isoformat() if self.data_distribuicao else None,
            'observacoes': self.observacoes,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None,
            'djen_importado': self.djen_importado,
            'djen_data_importacao': self.djen_data_importacao.isoformat() if self.djen_data_importacao else None
        }
    
    def __repr__(self):
        return f'<Processo {self.numero_processo}>'


class PrazoProcesso(db.Model):
    __tablename__ = 'prazos_processo'
    
    id = db.Column(db.Integer, primary_key=True)
    processo_id = db.Column(db.Integer, db.ForeignKey('processos.id'), nullable=False)
    titulo = db.Column(db.String(200), nullable=False)
    descricao = db.Column(db.Text)
    data_vencimento = db.Column(db.Date, nullable=False)
    prioridade = db.Column(db.String(10), default='media')  # baixa, media, alta, critica
    status = db.Column(db.String(20), default='pendente')  # pendente, cumprido, vencido
    data_cumprimento = db.Column(db.DateTime)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'processo_id': self.processo_id,
            'titulo': self.titulo,
            'descricao': self.descricao,
            'data_vencimento': self.data_vencimento.isoformat() if self.data_vencimento else None,
            'prioridade': self.prioridade,
            'status': self.status,
            'data_cumprimento': self.data_cumprimento.isoformat() if self.data_cumprimento else None,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None
        }
    
    def __repr__(self):
        return f'<PrazoProcesso {self.titulo}>'


class MovimentacaoProcesso(db.Model):
    __tablename__ = 'movimentacoes_processo'
    
    id = db.Column(db.Integer, primary_key=True)
    processo_id = db.Column(db.Integer, db.ForeignKey('processos.id'), nullable=False)
    data_movimentacao = db.Column(db.Date, nullable=False)
    tipo_movimentacao = db.Column(db.String(100))
    descricao = db.Column(db.Text, nullable=False)
    origem = db.Column(db.String(20), default='manual')  # manual, djen
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'processo_id': self.processo_id,
            'data_movimentacao': self.data_movimentacao.isoformat() if self.data_movimentacao else None,
            'tipo_movimentacao': self.tipo_movimentacao,
            'descricao': self.descricao,
            'origem': self.origem,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None
        }
    
    def __repr__(self):
        return f'<MovimentacaoProcesso {self.tipo_movimentacao}>'


