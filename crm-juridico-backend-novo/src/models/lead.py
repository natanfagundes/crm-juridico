from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Lead(db.Model):
    __tablename__ = 'leads'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(120))
    telefone = db.Column(db.String(20), nullable=False)
    assunto = db.Column(db.String(500))
    origem = db.Column(db.String(50), default='manual')  # manual, site, whatsapp, indicacao
    status = db.Column(db.String(20), default='novo')  # novo, em_negociacao, convertido, perdido
    valor_estimado = db.Column(db.Float)
    observacoes = db.Column(db.Text)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    data_conversao = db.Column(db.DateTime)
    cliente_id = db.Column(db.Integer, db.ForeignKey('clientes.id'))  # Quando convertido
    
    # Relacionamentos
    interacoes = db.relationship('InteracaoLead', backref='lead', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'email': self.email,
            'telefone': self.telefone,
            'assunto': self.assunto,
            'origem': self.origem,
            'status': self.status,
            'valor_estimado': self.valor_estimado,
            'observacoes': self.observacoes,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None,
            'data_conversao': self.data_conversao.isoformat() if self.data_conversao else None,
            'cliente_id': self.cliente_id
        }
    
    def __repr__(self):
        return f'<Lead {self.nome} - {self.status}>'


class InteracaoLead(db.Model):
    __tablename__ = 'interacoes_lead'
    
    id = db.Column(db.Integer, primary_key=True)
    lead_id = db.Column(db.Integer, db.ForeignKey('leads.id'), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)  # whatsapp, telefone, email, reuniao
    descricao = db.Column(db.Text, nullable=False)
    data_interacao = db.Column(db.DateTime, default=datetime.utcnow)
    usuario_id = db.Column(db.Integer)  # ID do usuário que fez a interação
    
    def to_dict(self):
        return {
            'id': self.id,
            'lead_id': self.lead_id,
            'tipo': self.tipo,
            'descricao': self.descricao,
            'data_interacao': self.data_interacao.isoformat() if self.data_interacao else None,
            'usuario_id': self.usuario_id
        }
    
    def __repr__(self):
        return f'<InteracaoLead {self.tipo} - Lead {self.lead_id}>'

