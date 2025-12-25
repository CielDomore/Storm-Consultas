"""
Storm Consultas - Aplicação Web
Sistema profissional de consultas CPF/CNPJ/Telefone
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
from functools import wraps
import json
import logging
import os
import secrets
import uuid
from datetime import datetime, timedelta
from threading import Lock

import requests

# Importar módulos existentes
from src.utils.validators import validate_cpf, validate_cnpj, validate_phone, mask_cpf, mask_cnpj, mask_phone
from src.utils.formatters import format_date_br, calculate_age, safe_str, safe_int
from src.utils.logger import setup_logger

# Configuração
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', secrets.token_hex(32))
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)
app.config['JSON_AS_ASCII'] = False
app.config['JSON_SORT_KEYS'] = False

# CORS
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Logger
logger = setup_logger("storm_web")

# Configuração da API (pré-configurada)
API_BASE_URL = "https://owndata.zip/OwnData/api.php"
API_TOKEN = "ZrUtmdUlkXcHUkMTPEirlymM"

# Cliente API global
api_client = None

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
HISTORY_FILE = os.path.join(DATA_DIR, 'history.json')
MAX_HISTORY_ITEMS = int(os.environ.get('STORM_HISTORY_LIMIT', '200'))


class HistoryManager:
    """Gerencia o armazenamento persistente do histórico de consultas."""

    def __init__(self, file_path, max_items=200):
        self.file_path = file_path
        self.max_items = max_items
        self.lock = Lock()
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        if not os.path.exists(self.file_path):
            self._write_file([])

    def _read_file(self):
        if not os.path.exists(self.file_path):
            return []
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
                return []
        except json.JSONDecodeError:
            logger.warning("Arquivo de histórico corrompido. Recriando...")
            self._write_file([])
            return []
        except Exception as exc:
            logger.error(f"Erro ao ler histórico: {exc}")
            return []

    def _write_file(self, data):
        tmp_path = f"{self.file_path}.tmp"
        with open(tmp_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, self.file_path)

    def list_entries(self, limit=None):
        entries = self._read_file()
        entries.sort(key=lambda item: item.get('timestamp', ''), reverse=True)
        if limit:
            return entries[:limit]
        return entries

    def add_entry(self, entry):
        if not entry:
            return None
        with self.lock:
            entries = self._read_file()
            entries.append(entry)
            entries.sort(key=lambda item: item.get('timestamp', ''), reverse=True)
            if self.max_items and len(entries) > self.max_items:
                entries = entries[:self.max_items]
            self._write_file(entries)
        return entry

    def delete_entry(self, entry_id):
        with self.lock:
            entries = self._read_file()
            new_entries = [item for item in entries if item.get('id') != entry_id]
            if len(new_entries) == len(entries):
                return False
            self._write_file(new_entries)
        return True

    def clear(self):
        with self.lock:
            self._write_file([])


history_manager = HistoryManager(HISTORY_FILE, max_items=MAX_HISTORY_ITEMS)


def _get_primary_record(api_data):
    """Extrai o registro principal retornado pela API externa."""
    if not api_data:
        return {}
    if isinstance(api_data, list):
        return api_data[0] if api_data else {}
    if isinstance(api_data, dict):
        for key in ('msg', 'data', 'resultado'):
            value = api_data.get(key)
            if isinstance(value, list) and value:
                return value[0]
        return api_data
    return {}


def _mask_query_value(query_type, value):
    if query_type == 'cpf':
        return mask_cpf(value)
    if query_type == 'cnpj':
        return mask_cnpj(value)
    if query_type == 'telefone':
        return mask_phone(value)
    return value


def _build_summary(query_type, raw_value, api_result):
    record = _get_primary_record(api_result)
    summary = {
        'title': 'Consulta realizada',
        'subtitle': _mask_query_value(query_type, raw_value) or safe_str(raw_value, 'Valor consultado'),
        'icon': 'fas fa-database',
        'status': None,
        'details': []
    }

    if query_type == 'cpf':
        basic = record.get('DadosBasicos') or record.get('dadosBasicos') or record
        economic = record.get('DadosEconomicos') or record.get('dadosEconomicos') or {}
        nome = basic.get('nome') or record.get('nome')
        situacao = basic.get('situacaoCadastral') or {}
        situacao_desc = situacao.get('descricaoSituacaoCadastral') or record.get('situacao')
        situacao_cod = safe_str(situacao.get('codigoSituacaoCadastral'), '').lower()
        obito = safe_str(basic.get('obito') or record.get('obito'), '').lower() == 'sim'
        nascimento = basic.get('dataNascimento') or record.get('dataNascimento')
        mae = basic.get('nomeMae') or record.get('nomeMae')
        score = economic.get('score', {}) or {}

        summary.update({
            'title': nome or 'Consulta CPF',
            'icon': 'fas fa-id-card'
        })

        if situacao_desc:
            tone = 'success' if situacao_cod in ('2', 'regular') else 'warning'
            summary['status'] = {
                'label': 'Situação cadastral',
                'value': situacao_desc,
                'tone': tone
            }

        if nascimento:
            summary['details'].append({
                'label': 'Nascimento',
                'value': format_date_br(nascimento)
            })
        if mae:
            summary['details'].append({
                'label': 'Mãe',
                'value': mae
            })
        if score.get('scoreCSB'):
            faixa = score.get('scoreCSBFaixaRisco') or ''
            csb_value = f"{score['scoreCSB']} ({faixa})".strip()
            summary['details'].append({
                'label': 'Score CSB',
                'value': csb_value
            })
        if obito:
            summary['details'].append({
                'label': 'Óbito',
                'value': 'SIM'
            })

    elif query_type == 'cnpj':
        razao = record.get('razaoSocial') or record.get('nomeEmpresarial') or record.get('NomeEmpresarial')
        fantasia = record.get('nomeFantasia') or record.get('NomeFantasia')
        situacao = record.get('situacao') or record.get('situacaoCadastral') or {}
        if isinstance(situacao, dict):
            situacao_desc = situacao.get('descricao') or situacao.get('descricaoSituacaoCadastral')
        else:
            situacao_desc = situacao
        abertura = record.get('dataAbertura') or record.get('DataAbertura')
        porte = record.get('porte') or record.get('Porte')
        capital = record.get('capitalSocial') or record.get('capital_social')

        summary.update({
            'title': safe_str(razao, 'Consulta CNPJ'),
            'subtitle': fantasia or summary['subtitle'],
            'icon': 'fas fa-building'
        })

        if situacao_desc:
            tone = 'success' if safe_str(situacao_desc).lower() in ('ativa', 'ativo') else 'warning'
            summary['status'] = {
                'label': 'Situação',
                'value': situacao_desc,
                'tone': tone
            }

        if abertura:
            summary['details'].append({
                'label': 'Abertura',
                'value': format_date_br(abertura)
            })
        if porte:
            summary['details'].append({
                'label': 'Porte',
                'value': porte
            })
        if capital:
            summary['details'].append({
                'label': 'Capital social',
                'value': f"R$ {capital}"
            })

    elif query_type == 'telefone':
        assinante = record.get('assinante') or record.get('nome')
        operadora = record.get('operadora') or record.get('operadoraNome')
        estado = record.get('estado') or record.get('uf')
        tipo = record.get('tipoTelefone') or record.get('tipo')

        summary.update({
            'title': assinante or 'Consulta Telefone',
            'icon': 'fas fa-phone'
        })

        if operadora:
            summary['status'] = {
                'label': 'Operadora',
                'value': operadora,
                'tone': 'info'
            }

        if estado:
            summary['details'].append({
                'label': 'Estado',
                'value': estado
            })
        if tipo:
            summary['details'].append({
                'label': 'Tipo',
                'value': tipo
            })

    return summary


def create_history_entry(query_type, raw_value, api_result, username):
    try:
        timestamp = datetime.utcnow().isoformat()
        entry = {
            'id': uuid.uuid4().hex,
            'type': query_type,
            'query': raw_value,
            'masked_query': _mask_query_value(query_type, raw_value),
            'user': username or 'Usuário',
            'timestamp': timestamp,
            'summary': _build_summary(query_type, raw_value, api_result),
            'data': api_result
        }
        return entry
    except Exception as exc:
        logger.error(f"Erro ao criar entrada de histórico: {exc}")
        return None

def get_api_url(modulo, consulta):
    """Gera URL completa da API"""
    return f"{API_BASE_URL}?token={API_TOKEN}&modulo={modulo}&consulta={consulta}"


# Decorador de autenticação
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login_page'))
        return f(*args, **kwargs)
    return decorated_function


# ========== ROTAS DE PÁGINAS ==========

@app.route('/')
def index():
    """Página inicial - redireciona para login ou dashboard"""
    if 'logged_in' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login_page'))


@app.route('/login')
def login_page():
    """Página de login"""
    return render_template('login.html')


@app.route('/dashboard')
@login_required
def dashboard():
    """Dashboard principal"""
    return render_template('dashboard.html', username=session.get('username', 'Usuário'))


@app.route('/config')
@login_required
def config_page():
    """Página de configurações"""
    return render_template('config.html')


# ========== API ENDPOINTS ==========

@app.route('/api/login', methods=['POST'])
def api_login():
    """Login do usuário"""
    try:
        data = request.get_json()
        username = data.get('username', '').strip()
        password = data.get('password', '')
        
        # Validação simples (em produção, usar banco de dados e hash)
        # Por padrão: admin/admin
        if username == 'admin' and password == 'admin':
            session.permanent = True
            session['logged_in'] = True
            session['username'] = username
            
            logger.info(f"Login bem-sucedido: {username}")
            return jsonify({
                'success': True,
                'message': 'Login realizado com sucesso!',
                'username': username
            })
        else:
            logger.warning(f"Tentativa de login falhou: {username}")
            return jsonify({
                'success': False,
                'message': 'Usuário ou senha inválidos'
            }), 401
            
    except Exception as e:
        logger.error(f"Erro no login: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Erro ao processar login'
        }), 500


@app.route('/api/logout', methods=['POST'])
def api_logout():
    """Logout do usuário"""
    username = session.get('username', 'Desconhecido')
    session.clear()
    logger.info(f"Logout: {username}")
    return jsonify({'success': True, 'message': 'Logout realizado'})


@app.route('/api/config', methods=['GET'])
@login_required
def api_config():
    """Retorna informações sobre a API pré-configurada"""
    return jsonify({
        'success': True,
        'api_configured': True,
        'api_url': API_BASE_URL,
        'message': 'API pré-configurada e pronta para uso!'
    })


@app.route('/api/consultar/cpf', methods=['POST'])
@login_required
def api_consultar_cpf():
    """Consulta CPF"""
    try:
        data = request.get_json()
        value = data.get('value', '').strip()
        
        # Remover máscara
        cpf = ''.join(filter(str.isdigit, value))
        
        # Validar CPF
        is_valid, message = validate_cpf(cpf)
        if not is_valid:
            return jsonify({
                'success': False,
                'error': message
            }), 400
        
        # Consultar API
        url = get_api_url('cpf', cpf)
        logger.info(f"Consultando CPF: {mask_cpf(cpf)} por {session.get('username')}")
        
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        result = response.json()
        
        try:
            entry = create_history_entry('cpf', cpf, result, session.get('username'))
            history_manager.add_entry(entry)
        except Exception as exc:
            logger.error(f"Falha ao salvar histórico CPF: {exc}")

        return jsonify({
            'success': True,
            'message': 'Consulta realizada com sucesso!',
            'data': result
        })
            
    except requests.exceptions.RequestException as e:
        logger.error(f"Erro na requisição CPF: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Erro ao conectar com a API'
        }), 500
    except Exception as e:
        logger.error(f"Erro ao consultar CPF: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Erro na consulta: {str(e)}'
        }), 500


@app.route('/api/consultar/cnpj', methods=['POST'])
@login_required
def api_consultar_cnpj():
    """Consulta CNPJ"""
    try:
        data = request.get_json()
        value = data.get('value', '').strip()
        
        # Remover máscara
        cnpj = ''.join(filter(str.isdigit, value))
        
        # Validar CNPJ
        is_valid, message = validate_cnpj(cnpj)
        if not is_valid:
            return jsonify({
                'success': False,
                'error': message
            }), 400
        
        # Consultar API
        url = get_api_url('cnpj', cnpj)
        logger.info(f"Consultando CNPJ: {mask_cnpj(cnpj)} por {session.get('username')}")
        
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        result = response.json()
        
        try:
            entry = create_history_entry('cnpj', cnpj, result, session.get('username'))
            history_manager.add_entry(entry)
        except Exception as exc:
            logger.error(f"Falha ao salvar histórico CNPJ: {exc}")

        return jsonify({
            'success': True,
            'message': 'Consulta realizada com sucesso!',
            'data': result
        })
            
    except requests.exceptions.RequestException as e:
        logger.error(f"Erro na requisição CNPJ: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Erro ao conectar com a API'
        }), 500
    except Exception as e:
        logger.error(f"Erro ao consultar CNPJ: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Erro na consulta: {str(e)}'
        }), 500


@app.route('/api/consultar/telefone', methods=['POST'])
@login_required
def api_consultar_telefone():
    """Consulta Telefone"""
    try:
        data = request.get_json()
        value = data.get('value', '').strip()
        
        # Remover máscara
        telefone = ''.join(filter(str.isdigit, value))
        
        # Validar Telefone
        is_valid, message = validate_phone(telefone)
        if not is_valid:
            return jsonify({
                'success': False,
                'error': message
            }), 400
        
        # Consultar API
        url = get_api_url('phone', telefone)
        logger.info(f"Consultando Telefone: {mask_phone(telefone)} por {session.get('username')}")
        
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        result = response.json()
        
        try:
            entry = create_history_entry('telefone', telefone, result, session.get('username'))
            history_manager.add_entry(entry)
        except Exception as exc:
            logger.error(f"Falha ao salvar histórico Telefone: {exc}")

        return jsonify({
            'success': True,
            'message': 'Consulta realizada com sucesso!',
            'data': result
        })
            
    except requests.exceptions.RequestException as e:
        logger.error(f"Erro na requisição Telefone: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Erro ao conectar com a API'
        }), 500
    except Exception as e:
        logger.error(f"Erro ao consultar Telefone: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Erro na consulta: {str(e)}'
        }), 500


@app.route('/api/validar', methods=['POST'])
def api_validar():
    """Validar CPF/CNPJ/Telefone sem consultar"""
    try:
        data = request.get_json()
        tipo = data.get('tipo', '').lower()
        valor = data.get('valor', '').strip()
        
        if tipo == 'cpf':
            is_valid, message = validate_cpf(valor)
            formatted = mask_cpf(valor) if is_valid else ''
        elif tipo == 'cnpj':
            is_valid, message = validate_cnpj(valor)
            formatted = mask_cnpj(valor) if is_valid else ''
        elif tipo == 'telefone':
            is_valid, message = validate_phone(valor)
            formatted = mask_phone(valor) if is_valid else ''
        else:
            return jsonify({
                'success': False,
                'message': 'Tipo inválido'
            }), 400
        
        return jsonify({
            'success': True,
            'valid': is_valid,
            'message': message,
            'formatted': formatted
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@app.route('/api/historico', methods=['GET'])
@login_required
def api_historico_list():
    """Retorna itens do histórico de consultas."""
    try:
        limit = request.args.get('limit', type=int)
        items = history_manager.list_entries(limit=limit)
        return jsonify({
            'success': True,
            'items': items
        })
    except Exception as e:
        logger.error(f"Erro ao carregar histórico: {e}")
        return jsonify({
            'success': False,
            'message': 'Erro ao carregar histórico'
        }), 500


@app.route('/api/historico/<entry_id>', methods=['DELETE'])
@login_required
def api_historico_delete(entry_id):
    """Remove um item específico do histórico."""
    try:
        removed = history_manager.delete_entry(entry_id)
        if removed:
            return jsonify({
                'success': True,
                'message': 'Registro removido'
            })
        return jsonify({
            'success': False,
            'message': 'Registro não encontrado'
        }), 404
    except Exception as e:
        logger.error(f"Erro ao remover histórico: {e}")
        return jsonify({
            'success': False,
            'message': 'Erro ao remover registro'
        }), 500


@app.route('/api/historico', methods=['DELETE'])
@login_required
def api_historico_clear():
    """Remove todos os itens do histórico."""
    try:
        history_manager.clear()
        return jsonify({
            'success': True,
            'message': 'Histórico limpo com sucesso'
        })
    except Exception as e:
        logger.error(f"Erro ao limpar histórico: {e}")
        return jsonify({
            'success': False,
            'message': 'Erro ao limpar histórico'
        }), 500


# ========== ERROR HANDLERS ==========

@app.errorhandler(404)
def not_found(error):
    """Página não encontrada"""
    return render_template('404.html'), 404


@app.errorhandler(500)
def server_error(error):
    """Erro interno do servidor"""
    logger.error(f"Erro 500: {str(error)}")
    return render_template('500.html'), 500


# ========== MAIN ==========

if __name__ == '__main__':
    logger.info("=" * 60)
    logger.info("STORM CONSULTAS - WEB APPLICATION")
    logger.info("=" * 60)
    logger.info("Servidor Flask iniciando...")
    logger.info("Acesse: http://localhost:5000")
    logger.info("Login padrão: admin / admin")
    logger.info("=" * 60)
    
    # Modo de desenvolvimento
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=True
    )
