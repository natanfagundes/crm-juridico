from flask import Blueprint, request, jsonify
import base64
import qrcode
from io import BytesIO
import time
import random

whatsapp_bp = Blueprint('whatsapp', __name__)

# Simulação do estado da conexão WhatsApp
whatsapp_status = {
    'status': 'disconnected',  # disconnected, connecting, connected
    'qr_code': None,
    'session_id': None,
    'last_activity': None
}

@whatsapp_bp.route('/whatsapp/status', methods=['GET'])
def get_whatsapp_status():
    """Obtém o status atual da conexão WhatsApp"""
    try:
        return jsonify({
            'success': True,
            'status': whatsapp_status['status'],
            'qr_code': whatsapp_status['qr_code'],
            'last_activity': whatsapp_status['last_activity']
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@whatsapp_bp.route('/whatsapp/connect', methods=['POST'])
def connect_whatsapp():
    """Inicia o processo de conexão com WhatsApp Web"""
    try:
        # Simular geração de QR Code
        qr_data = f"whatsapp-session-{int(time.time())}-{random.randint(1000, 9999)}"
        
        # Gerar QR Code
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(qr_data)
        qr.make(fit=True)
        
        # Converter para imagem
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Converter para base64
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        img_str = base64.b64encode(buffer.getvalue()).decode()
        
        # Atualizar status
        whatsapp_status['status'] = 'connecting'
        whatsapp_status['qr_code'] = img_str
        whatsapp_status['session_id'] = qr_data
        whatsapp_status['last_activity'] = time.time()
        
        return jsonify({
            'success': True,
            'message': 'QR Code gerado. Escaneie com seu WhatsApp.',
            'qr_code': img_str,
            'session_id': qr_data
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@whatsapp_bp.route('/whatsapp/disconnect', methods=['POST'])
def disconnect_whatsapp():
    """Desconecta do WhatsApp Web"""
    try:
        # Resetar status
        whatsapp_status['status'] = 'disconnected'
        whatsapp_status['qr_code'] = None
        whatsapp_status['session_id'] = None
        whatsapp_status['last_activity'] = None
        
        return jsonify({
            'success': True,
            'message': 'WhatsApp desconectado com sucesso'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@whatsapp_bp.route('/whatsapp/simulate-connection', methods=['POST'])
def simulate_connection():
    """Simula uma conexão bem-sucedida (para testes)"""
    try:
        whatsapp_status['status'] = 'connected'
        whatsapp_status['qr_code'] = None
        whatsapp_status['last_activity'] = time.time()
        
        return jsonify({
            'success': True,
            'message': 'Conexão simulada com sucesso'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@whatsapp_bp.route('/whatsapp/send-message', methods=['POST'])
def send_whatsapp_message():
    """Envia uma mensagem via WhatsApp (simulado)"""
    try:
        data = request.get_json()
        
        if whatsapp_status['status'] != 'connected':
            return jsonify({'success': False, 'error': 'WhatsApp não está conectado'}), 400
        
        telefone = data.get('telefone')
        mensagem = data.get('mensagem')
        
        if not telefone or not mensagem:
            return jsonify({'success': False, 'error': 'Telefone e mensagem são obrigatórios'}), 400
        
        # Simular envio da mensagem
        # Em uma implementação real, aqui seria feita a integração com a API do WhatsApp
        
        return jsonify({
            'success': True,
            'message': 'Mensagem enviada com sucesso',
            'data': {
                'telefone': telefone,
                'mensagem': mensagem,
                'timestamp': time.time()
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@whatsapp_bp.route('/whatsapp/send-bulk', methods=['POST'])
def send_bulk_whatsapp():
    """Envia mensagens em massa via WhatsApp"""
    try:
        data = request.get_json()
        
        if whatsapp_status['status'] != 'connected':
            return jsonify({'success': False, 'error': 'WhatsApp não está conectado'}), 400
        
        contatos = data.get('contatos', [])  # Lista de {'telefone': '', 'nome': '', 'mensagem': ''}
        
        if not contatos:
            return jsonify({'success': False, 'error': 'Lista de contatos é obrigatória'}), 400
        
        resultados = []
        
        for contato in contatos:
            telefone = contato.get('telefone')
            mensagem = contato.get('mensagem')
            nome = contato.get('nome', 'Cliente')
            
            if telefone and mensagem:
                # Simular envio
                resultado = {
                    'telefone': telefone,
                    'nome': nome,
                    'status': 'enviado',
                    'timestamp': time.time()
                }
            else:
                resultado = {
                    'telefone': telefone,
                    'nome': nome,
                    'status': 'erro',
                    'erro': 'Telefone ou mensagem inválidos'
                }
            
            resultados.append(resultado)
        
        return jsonify({
            'success': True,
            'message': f'{len([r for r in resultados if r["status"] == "enviado"])} mensagens enviadas',
            'data': resultados
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@whatsapp_bp.route('/whatsapp/templates', methods=['GET'])
def get_message_templates():
    """Lista templates de mensagens pré-definidos"""
    try:
        templates = [
            {
                'id': 1,
                'nome': 'Boas-vindas Lead',
                'categoria': 'lead',
                'mensagem': 'Olá {nome}! Obrigado pelo seu interesse em nossos serviços jurídicos. Em breve entraremos em contato para esclarecer suas dúvidas.'
            },
            {
                'id': 2,
                'nome': 'Cobrança Honorário',
                'categoria': 'cobranca',
                'mensagem': 'Olá {nome}! Lembramos que o honorário no valor de R$ {valor} vence em {data_vencimento}. Para sua comodidade, você pode efetuar o pagamento via PIX.'
            },
            {
                'id': 3,
                'nome': 'Lembrete Prazo',
                'categoria': 'prazo',
                'mensagem': 'Olá {nome}! Informamos que há um prazo importante no processo {numero_processo} que vence em {data_prazo}. Título: {titulo_prazo}'
            },
            {
                'id': 4,
                'nome': 'Agendamento Reunião',
                'categoria': 'agendamento',
                'mensagem': 'Olá {nome}! Gostaríamos de agendar uma reunião para discutir seu caso. Você tem disponibilidade na próxima semana?'
            },
            {
                'id': 5,
                'nome': 'Atualização Processo',
                'categoria': 'processo',
                'mensagem': 'Olá {nome}! Há uma nova movimentação no seu processo {numero_processo}: {movimentacao}'
            }
        ]
        
        return jsonify({
            'success': True,
            'data': templates
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@whatsapp_bp.route('/whatsapp/templates', methods=['POST'])
def create_message_template():
    """Cria um novo template de mensagem"""
    try:
        data = request.get_json()
        
        # Validações básicas
        if not data.get('nome'):
            return jsonify({'success': False, 'error': 'Nome é obrigatório'}), 400
        
        if not data.get('mensagem'):
            return jsonify({'success': False, 'error': 'Mensagem é obrigatória'}), 400
        
        # Em uma implementação real, salvaria no banco de dados
        template = {
            'id': int(time.time()),  # ID simulado
            'nome': data['nome'],
            'categoria': data.get('categoria', 'geral'),
            'mensagem': data['mensagem']
        }
        
        return jsonify({
            'success': True,
            'message': 'Template criado com sucesso',
            'data': template
        }), 201
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@whatsapp_bp.route('/whatsapp/webhook', methods=['POST'])
def whatsapp_webhook():
    """Webhook para receber mensagens do WhatsApp"""
    try:
        data = request.get_json()
        
        # Processar mensagem recebida
        # Em uma implementação real, aqui seria processada a mensagem recebida
        
        return jsonify({
            'success': True,
            'message': 'Webhook processado'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@whatsapp_bp.route('/whatsapp/conversations', methods=['GET'])
def get_conversations():
    """Lista conversas recentes do WhatsApp"""
    try:
        # Dados simulados de conversas
        conversas = [
            {
                'id': 1,
                'nome': 'João Silva',
                'telefone': '11999999999',
                'ultima_mensagem': 'Obrigado pelas informações!',
                'timestamp': time.time() - 3600,
                'nao_lida': False
            },
            {
                'id': 2,
                'nome': 'Maria Santos',
                'telefone': '11888888888',
                'ultima_mensagem': 'Quando podemos nos reunir?',
                'timestamp': time.time() - 7200,
                'nao_lida': True
            },
            {
                'id': 3,
                'nome': 'Pedro Costa',
                'telefone': '11777777777',
                'ultima_mensagem': 'Recebi o documento, obrigado.',
                'timestamp': time.time() - 86400,
                'nao_lida': False
            }
        ]
        
        return jsonify({
            'success': True,
            'data': conversas
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@whatsapp_bp.route('/whatsapp/conversation/<telefone>', methods=['GET'])
def get_conversation_messages(telefone):
    """Obtém mensagens de uma conversa específica"""
    try:
        # Dados simulados de mensagens
        mensagens = [
            {
                'id': 1,
                'telefone': telefone,
                'mensagem': 'Olá! Gostaria de informações sobre divórcio.',
                'tipo': 'recebida',
                'timestamp': time.time() - 86400
            },
            {
                'id': 2,
                'telefone': telefone,
                'mensagem': 'Olá! Claro, posso te ajudar. Você gostaria de agendar uma consulta?',
                'tipo': 'enviada',
                'timestamp': time.time() - 86000
            },
            {
                'id': 3,
                'telefone': telefone,
                'mensagem': 'Sim, por favor. Qual a disponibilidade?',
                'tipo': 'recebida',
                'timestamp': time.time() - 85000
            }
        ]
        
        return jsonify({
            'success': True,
            'data': mensagens
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

