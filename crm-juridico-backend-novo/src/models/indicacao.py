from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid

db = SQLAlchemy()

class Indicacao(db.Model):
    __tablename__ = 'indicacoes'
    
    id = db.Column(db.Integer, primary_key=True)
    nome_indicado = db.Column(db.String(200), nullable=False)
    email_indicado = db.Column(db.String(120), nullable=False)
    telefone_indicado = db.Column(db.String(20))
    observacoes = db.Column(db.Text)
    comissao_percentual = db.Column(db.Float, default=10.0)
    status = db.Column(db.String(20), default='pendente')  # pendente, convertido, perdido
    data_conversao = db.Column(db.DateTime)
    cliente_id = db.Column(db.Integer, db.ForeignKey('clientes.id'))  # Quando convertido
    valor_comissao_gerada = db.Column(db.Float, default=0.0)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    comissoes = db.relationship('ComissaoIndicacao', backref='indicacao', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'nome_indicado': self.nome_indicado,
            'email_indicado': self.email_indicado,
            'telefone_indicado': self.telefone_indicado,
            'observacoes': self.observacoes,
            'comissao_percentual': self.comissao_percentual,
            'status': self.status,
            'data_conversao': self.data_conversao.isoformat() if self.data_conversao else None,
            'cliente_id': self.cliente_id,
            'cliente_nome': self.cliente.nome if self.cliente else None,
            'valor_comissao_gerada': self.valor_comissao_gerada,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None
        }
    
    def __repr__(self):
        return f'<Indicacao {self.nome_indicado} - {self.status}>'


class LinkIndicacao(db.Model):
    __tablename__ = 'links_indicacao'
    
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(50), nullable=False, unique=True, default=lambda: str(uuid.uuid4())[:8])
    titulo = db.Column(db.String(200), nullable=False)
    descricao = db.Column(db.Text)
    comissao_percentual = db.Column(db.Float, default=10.0)
    ativo = db.Column(db.Boolean, default=True)
    data_expiracao = db.Column(db.DateTime)
    total_cliques = db.Column(db.Integer, default=0)
    total_conversoes = db.Column(db.Integer, default=0)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    acessos = db.relationship('AcessoLinkIndicacao', backref='link', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'codigo': self.codigo,
            'titulo': self.titulo,
            'descricao': self.descricao,
            'comissao_percentual': self.comissao_percentual,
            'ativo': self.ativo,
            'data_expiracao': self.data_expiracao.isoformat() if self.data_expiracao else None,
            'total_cliques': self.total_cliques,
            'total_conversoes': self.total_conversoes,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'url_completa': f'/indicacao/{self.codigo}'
        }
    
    def __repr__(self):
        return f'<LinkIndicacao {self.codigo} - {self.titulo}>'


class AcessoLinkIndicacao(db.Model):
    __tablename__ = 'acessos_link_indicacao'
    
    id = db.Column(db.Integer, primary_key=True)
    link_id = db.Column(db.Integer, db.ForeignKey('links_indicacao.id'), nullable=False)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    converteu = db.Column(db.Boolean, default=False)
    cliente_id = db.Column(db.Integer, db.ForeignKey('clientes.id'))  # Se converteu
    data_acesso = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'link_id': self.link_id,
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'converteu': self.converteu,
            'cliente_id': self.cliente_id,
            'data_acesso': self.data_acesso.isoformat() if self.data_acesso else None
        }
    
    def __repr__(self):
        return f'<AcessoLinkIndicacao {self.link_id} - {self.data_acesso}>'


class ComissaoIndicacao(db.Model):
    __tablename__ = 'comissoes_indicacao'
    
    id = db.Column(db.Integer, primary_key=True)
    indicacao_id = db.Column(db.Integer, db.ForeignKey('indicacoes.id'), nullable=False)
    honorario_id = db.Column(db.Integer, db.ForeignKey('honorarios.id'), nullable=False)
    valor_comissao = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='pendente')  # pendente, pago
    data_pagamento = db.Column(db.DateTime)
    observacoes = db.Column(db.Text)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'indicacao_id': self.indicacao_id,
            'honorario_id': self.honorario_id,
            'valor_comissao': self.valor_comissao,
            'status': self.status,
            'data_pagamento': self.data_pagamento.isoformat() if self.data_pagamento else None,
            'observacoes': self.observacoes,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None
        }
    
    def __repr__(self):
        return f'<ComissaoIndicacao R$ {self.valor_comissao}>'

