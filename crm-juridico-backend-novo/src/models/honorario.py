from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Honorario(db.Model):
    __tablename__ = 'honorarios'
    
    id = db.Column(db.Integer, primary_key=True)
    cliente_id = db.Column(db.Integer, db.ForeignKey('clientes.id'), nullable=False)
    processo_id = db.Column(db.Integer, db.ForeignKey('processos.id'))  # Opcional
    tipo_honorario = db.Column(db.String(20), nullable=False)  # inicial, exito, mensal, avulso
    valor = db.Column(db.Float, nullable=False)
    forma_pagamento = db.Column(db.String(20), default='a_vista')  # a_vista, cartao, pix, boleto, parcelado
    parcelas = db.Column(db.Integer, default=1)
    data_vencimento = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='pendente')  # pendente, pago, atrasado, parcial
    valor_pago = db.Column(db.Float, default=0.0)
    data_pagamento = db.Column(db.DateTime)
    descricao = db.Column(db.Text)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    parcelas_honorario = db.relationship('ParcelaHonorario', backref='honorario', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'cliente_id': self.cliente_id,
            'cliente_nome': self.cliente.nome if self.cliente else None,
            'processo_id': self.processo_id,
            'processo_numero': self.processo.numero_processo if self.processo else None,
            'tipo_honorario': self.tipo_honorario,
            'valor': self.valor,
            'forma_pagamento': self.forma_pagamento,
            'parcelas': self.parcelas,
            'data_vencimento': self.data_vencimento.isoformat() if self.data_vencimento else None,
            'status': self.status,
            'valor_pago': self.valor_pago,
            'data_pagamento': self.data_pagamento.isoformat() if self.data_pagamento else None,
            'descricao': self.descricao,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None
        }
    
    def __repr__(self):
        return f'<Honorario {self.tipo_honorario} - R$ {self.valor}>'


class ParcelaHonorario(db.Model):
    __tablename__ = 'parcelas_honorario'
    
    id = db.Column(db.Integer, primary_key=True)
    honorario_id = db.Column(db.Integer, db.ForeignKey('honorarios.id'), nullable=False)
    numero_parcela = db.Column(db.Integer, nullable=False)
    valor_parcela = db.Column(db.Float, nullable=False)
    data_vencimento = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='pendente')  # pendente, pago, atrasado
    valor_pago = db.Column(db.Float, default=0.0)
    data_pagamento = db.Column(db.DateTime)
    observacoes = db.Column(db.Text)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'honorario_id': self.honorario_id,
            'numero_parcela': self.numero_parcela,
            'valor_parcela': self.valor_parcela,
            'data_vencimento': self.data_vencimento.isoformat() if self.data_vencimento else None,
            'status': self.status,
            'valor_pago': self.valor_pago,
            'data_pagamento': self.data_pagamento.isoformat() if self.data_pagamento else None,
            'observacoes': self.observacoes,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None
        }
    
    def __repr__(self):
        return f'<ParcelaHonorario {self.numero_parcela}/{self.honorario.parcelas}>'

