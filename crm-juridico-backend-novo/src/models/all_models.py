from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    public_id = db.Column(db.String(50), unique=True, default=lambda: str(uuid.uuid4()))
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    nome = db.Column(db.String(100), nullable=False)
    cargo = db.Column(db.String(50), default='Advogado')
    oab = db.Column(db.String(20), unique=True, nullable=True)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    ativo = db.Column(db.Boolean, default=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'public_id': self.public_id,
            'email': self.email,
            'nome': self.nome,
            'cargo': self.cargo,
            'oab': self.oab,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'ativo': self.ativo
        }

    def __repr__(self):
        return f'<User {self.email}>'


class Cliente(db.Model):
    __tablename__ = 'clientes'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    telefone = db.Column(db.String(20))
    cpf_cnpj = db.Column(db.String(20), nullable=False, unique=True)
    tipo_pessoa = db.Column(db.String(10), nullable=False, default='fisica')  # fisica ou juridica
    endereco = db.Column(db.Text)
    cidade = db.Column(db.String(100))
    estado = db.Column(db.String(2))
    cep = db.Column(db.String(10))
    observacoes = db.Column(db.Text)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    ativo = db.Column(db.Boolean, default=True)
    
    # Relacionamentos definidos explicitamente
    processos = db.relationship('Processo', foreign_keys='Processo.cliente_id', back_populates='cliente', lazy=True)
    honorarios = db.relationship('Honorario', foreign_keys='Honorario.cliente_id', back_populates='cliente', lazy=True)
    indicacoes = db.relationship('Indicacao', foreign_keys='Indicacao.cliente_id', back_populates='cliente', lazy=True)
    leads = db.relationship("Lead", foreign_keys="Lead.cliente_id", back_populates="cliente", lazy=True)
    acessos_link_indicacao = db.relationship("AcessoLinkIndicacao", foreign_keys="AcessoLinkIndicacao.cliente_id", back_populates="cliente", lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'email': self.email,
            'telefone': self.telefone,
            'cpf_cnpj': self.cpf_cnpj,
            'tipo_pessoa': self.tipo_pessoa,
            'endereco': self.endereco,
            'cidade': self.cidade,
            'estado': self.estado,
            'cep': self.cep,
            'observacoes': self.observacoes,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None,
            'ativo': self.ativo
        }
    
    def __repr__(self):
        return f'<Cliente {self.nome}>'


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
    
    # Relacionamento
    cliente = db.relationship('Cliente', foreign_keys='Lead.cliente_id', back_populates='leads')
    interacoes = db.relationship('InteracaoLead', back_populates='lead', lazy=True, cascade='all, delete-orphan')
    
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
    
    # Relacionamento
    lead = db.relationship('Lead', back_populates='interacoes')
    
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
    
    # Relacionamento
    cliente = db.relationship('Cliente', foreign_keys='Processo.cliente_id', back_populates='processos')
    prazos = db.relationship('PrazoProcesso', back_populates='processo', lazy=True, cascade='all, delete-orphan')
    movimentacoes = db.relationship('MovimentacaoProcesso', back_populates='processo', lazy=True, cascade='all, delete-orphan')
    honorarios = db.relationship('Honorario', foreign_keys='Honorario.processo_id', back_populates='processo', lazy=True)
    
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
    
    # Relacionamento
    processo = db.relationship('Processo', back_populates='prazos')
    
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
    
    # Relacionamento
    processo = db.relationship('Processo', back_populates='movimentacoes')
    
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
    cliente = db.relationship('Cliente', foreign_keys='Honorario.cliente_id', back_populates='honorarios')
    processo = db.relationship('Processo', foreign_keys='Honorario.processo_id', back_populates='honorarios')
    parcelas_honorario = db.relationship('ParcelaHonorario', back_populates='honorario', lazy=True, cascade='all, delete-orphan')
    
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
    
    # Relacionamento
    honorario = db.relationship('Honorario', back_populates='parcelas_honorario')
    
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
    
    # Relacionamento
    cliente = db.relationship('Cliente', foreign_keys='Indicacao.cliente_id', back_populates='indicacoes')
    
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
    
    # Relacionamento
    acessos = db.relationship('AcessoLinkIndicacao', back_populates='link', lazy=True, cascade='all, delete-orphan')
    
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
    cliente_id = db.Column(db.Integer, db.ForeignKey('clientes.id'))
    data_acesso = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamento
    link = db.relationship('LinkIndicacao', back_populates='acessos')
    cliente = db.relationship('Cliente', foreign_keys='AcessoLinkIndicacao.cliente_id', back_populates='acessos_link_indicacao')
    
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
        return f'<AcessoLinkIndicacao {self.id}>'


class ComissaoIndicacao(db.Model):
    __tablename__ = 'comissoes_indicacao'
    
    id = db.Column(db.Integer, primary_key=True)
    indicacao_id = db.Column(db.Integer, db.ForeignKey('indicacoes.id'), nullable=False)
    honorario_id = db.Column(db.Integer, db.ForeignKey('honorarios.id'), nullable=False)
    percentual_comissao = db.Column(db.Float, nullable=False)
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
            'percentual_comissao': self.percentual_comissao,
            'valor_comissao': self.valor_comissao,
            'status': self.status,
            'data_pagamento': self.data_pagamento.isoformat() if self.data_pagamento else None,
            'observacoes': self.observacoes,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None
        }
    
    def __repr__(self):
        return f'<ComissaoIndicacao R$ {self.valor_comissao}>'

