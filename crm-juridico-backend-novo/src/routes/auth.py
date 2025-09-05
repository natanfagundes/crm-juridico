from flask import Blueprint, request, jsonify, current_app
import jwt
import datetime
from functools import wraps
from src.models.all_models import db, User

auth_bp = Blueprint('auth', __name__)

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]  # Bearer TOKEN
            except IndexError:
                return jsonify({'message': 'Token inválido!'}), 401
        
        if not token:
            return jsonify({'message': 'Token é necessário!'}), 401
        
        try:
            data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=["HS256"])
            current_user_id = data['user_id']
            
            user = User.query.get(current_user_id)
            if not user:
                return jsonify({'message': 'Token inválido!'}), 401
                
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token expirado!'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Token inválido!'}), 401
        
        return f(current_user_id, *args, **kwargs)
    
    return decorated

@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        
        if not data or not data.get('email') or not data.get('password'):
            return jsonify({
                'success': False,
                'message': 'Email e senha são obrigatórios'
            }), 400
        
        email = data.get('email').lower().strip()
        password = data.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'Email ou senha incorretos'
            }), 401
        
        if not user.check_password(password):
            return jsonify({
                'success': False,
                'message': 'Email ou senha incorretos'
            }), 401
        
        # Gerar token JWT
        token = jwt.encode({
            'user_id': user.id,
            'email': user.email,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        }, current_app.config['SECRET_KEY'], algorithm='HS256')
        
        return jsonify({
            'success': True,
            'message': 'Login realizado com sucesso',
            'data': {
                'token': token,
                'user': {
                    'id': user.id,
                    'nome': user.nome,
                    'email': user.email,
                    'oab': user.oab,
                    'cargo': user.cargo
                }
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro interno do servidor: {str(e)}'
        }), 500

@auth_bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        required_fields = ['nome', 'email', 'password', 'oab']
        for field in required_fields:
            if not data or not data.get(field):
                return jsonify({
                    'success': False,
                    'message': f'Campo {field} é obrigatório'
                }), 400
        
        nome = data.get('nome').strip()
        email = data.get('email').lower().strip()
        password = data.get('password')
        oab = data.get('oab').strip()
        cargo = data.get('cargo', 'Advogado').strip()
        
        # Validações básicas
        if len(password) < 6:
            return jsonify({
                'success': False,
                'message': 'A senha deve ter pelo menos 6 caracteres'
            }), 400
        
        if '@' not in email:
            return jsonify({
                'success': False,
                'message': 'Email inválido'
            }), 400
        
        # Verificar se email já existe
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return jsonify({
                'success': False,
                'message': 'Este email já está cadastrado'
            }), 409
        
        # Verificar se OAB já existe
        existing_oab = User.query.filter_by(oab=oab).first()
        if existing_oab:
            return jsonify({
                'success': False,
                'message': 'Esta OAB já está cadastrada'
            }), 409
        
        # Criar novo usuário
        new_user = User(
            nome=nome,
            email=email,
            oab=oab,
            cargo=cargo
        )
        new_user.set_password(password)
        
        db.session.add(new_user)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Usuário cadastrado com sucesso',
            'data': {
                'id': new_user.id,
                'nome': new_user.nome,
                'email': new_user.email,
                'oab': new_user.oab,
                'cargo': new_user.cargo
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erro interno do servidor: {str(e)}'
        }), 500

@auth_bp.route('/me', methods=['GET'])
@token_required
def get_current_user(current_user_id):
    try:
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'Usuário não encontrado'
            }), 404
        
        return jsonify({
            'success': True,
            'data': {
                'id': user.id,
                'nome': user.nome,
                'email': user.email,
                'oab': user.oab,
                'cargo': user.cargo,
                'ativo': user.ativo
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro interno do servidor: {str(e)}'
        }), 500

@auth_bp.route('/logout', methods=['POST'])
@token_required
def logout(current_user_id):
    # Em uma implementação mais robusta, você poderia adicionar o token a uma blacklist
    return jsonify({
        'success': True,
        'message': 'Logout realizado com sucesso'
    })

@auth_bp.route('/change-password', methods=['POST'])
@token_required
def change_password(current_user_id):
    try:
        data = request.get_json()
        
        if not data or not data.get('current_password') or not data.get('new_password'):
            return jsonify({
                'success': False,
                'message': 'Senha atual e nova senha são obrigatórias'
            }), 400
        
        current_password = data.get('current_password')
        new_password = data.get('new_password')
        
        if len(new_password) < 6:
            return jsonify({
                'success': False,
                'message': 'A nova senha deve ter pelo menos 6 caracteres'
            }), 400
        
        user = User.query.get(current_user_id)
        
        if not user or not user.check_password(current_password):
            return jsonify({
                'success': False,
                'message': 'Senha atual incorreta'
            }), 401
        
        # Atualizar senha
        user.set_password(new_password)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Senha alterada com sucesso'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erro interno do servidor: {str(e)}'
        }), 500

