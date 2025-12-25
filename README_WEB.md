# 🌐 Storm Consultas - Web Application

Aplicação web profissional para consultas de dados (CPF, CNPJ, Telefone) com interface moderna e responsiva.

## 📋 Índice

- [Visão Geral](#visão-geral)
- [Tecnologias](#tecnologias)
- [Instalação](#instalação)
- [Configuração](#configuração)
- [Uso](#uso)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [API Endpoints](#api-endpoints)
- [Deploy](#deploy)
- [Troubleshooting](#troubleshooting)

---

## 🎯 Visão Geral

Storm Consultas é uma aplicação web completa que permite realizar consultas detalhadas de:

- **CPF**: 14 categorias de dados (Identificação, RG, Telefones, E-mails, Endereços, Vínculos, Benefícios, Parentes, Econômico, Consumo, Vizinhos, Vacinas, SIAPE, PEP)
- **CNPJ**: 7 categorias de dados (Empresa, Atividades, Localização, Contato, Sócios, Filiais, Informações Adicionais)
- **Telefone**: 7 categorias de dados (Dados, Localização, Portabilidade, Titular, Extras, Histórico, Ações)

### ✨ Recursos

- ✅ Interface moderna com tema dark/light
- ✅ Design responsivo (mobile-first)
- ✅ Máscaras automáticas para CPF/CNPJ/Telefone
- ✅ Validação de dados em tempo real
- ✅ Visualização em cards organizados
- ✅ Exportação JSON dos resultados
- ✅ Sistema de notificações (toasts)
- ✅ Autenticação com sessões Flask
- ✅ Animações suaves e transições
- ✅ Cache de requisições
- ✅ Logging completo

---

## 🚀 Tecnologias

### Backend
- **Python 3.10+**
- **Flask 3.0.0** - Web framework
- **flask-cors 4.0.0** - CORS handling
- **requests 2.31.0** - HTTP client
- **python-dotenv 1.0.0** - Environment variables

### Frontend
- **HTML5** - Estrutura semântica
- **CSS3** - Estilização moderna (gradientes, animações)
- **JavaScript ES6+** - Lógica e interatividade
- **Font Awesome 6.4.0** - Ícones

### Produção (Opcional)
- **Gunicorn 21.2.0** - WSGI server
- **Redis 5.0.0** - Cache (opcional)

---

## 📦 Instalação

### 1. Pré-requisitos

- Python 3.10 ou superior
- pip (gerenciador de pacotes Python)
- Navegador moderno (Chrome, Firefox, Edge, Safari)

### 2. Clone o Repositório (ou acesse a pasta)

```bash
cd c:\Users\ciel\Documents\StormConsultas
```

### 3. Crie um Ambiente Virtual

```powershell
# Windows PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 4. Instale as Dependências

```powershell
pip install -r requirements_web.txt
```

### 5. Configure as Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
# Configurações do Flask
FLASK_SECRET_KEY=sua-chave-secreta-aleatoria-aqui-123456
FLASK_ENV=development
FLASK_DEBUG=True

# Configurações de API (opcional - pode configurar via interface)
API_URL=https://api.exemplo.com
API_TOKEN=seu-token-aqui

# Configurações de Segurança
SESSION_COOKIE_SECURE=False
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE=Lax

# Configurações de Cache (opcional)
REDIS_URL=redis://localhost:6379/0
CACHE_ENABLED=True
```

---

## ⚙️ Configuração

### 1. Configuração Inicial da API

Você pode configurar a API de duas formas:

#### Opção A: Via Interface Web
1. Acesse `http://localhost:5000/config`
2. Preencha a URL da API
3. Insira o Token de autenticação
4. Clique em "Salvar Configurações"

#### Opção B: Via Arquivo `.env`
Configure `API_URL` e `API_TOKEN` no arquivo `.env`

### 2. Credenciais de Login Padrão

**Usuário:** `admin`  
**Senha:** `admin`

⚠️ **IMPORTANTE**: Altere as credenciais em produção editando `app_web.py`:

```python
# Linha ~30 em app_web.py
USERS = {
    'seu_usuario': 'sua_senha_forte'
}
```

### 3. Secret Key (Segurança)

Gere uma chave secreta segura:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Cole o resultado em `FLASK_SECRET_KEY` no arquivo `.env`

---

## 🎮 Uso

### Iniciar o Servidor

#### Modo Desenvolvimento

```powershell
python app_web.py
```

Acesse: **http://localhost:5000**

#### Modo Produção

```powershell
gunicorn -w 4 -b 0.0.0.0:5000 app_web:app
```

- `-w 4`: 4 workers (ajuste conforme CPU)
- `-b 0.0.0.0:5000`: Bind em todas as interfaces, porta 5000

### Realizar Consultas

1. **Login**
   - Acesse `http://localhost:5000/login`
   - Entre com `admin` / `admin`

2. **Dashboard**
   - Você será redirecionado para o dashboard
   - Selecione o tipo de consulta (CPF, CNPJ ou Telefone)
   - Digite o valor (máscaras automáticas)
   - Clique em "Consultar"

3. **Resultados**
   - **Aba Visual**: Cards organizados por categoria
   - **Aba JSON**: Visualização em formato JSON
   - **Ações**: Copiar, Exportar ou Limpar resultados

4. **Configurações**
   - Clique em "Configurações" na sidebar
   - Configure URL e Token da API
   - Salve as alterações

---

## 📁 Estrutura do Projeto

```
StormConsultas/
├── app_web.py                 # Aplicação Flask principal
├── requirements_web.txt       # Dependências Python
├── .env                       # Variáveis de ambiente (criar)
│
├── src/                       # Módulos Python (reusados)
│   ├── core/
│   │   └── api_client.py      # Cliente API
│   └── utils/
│       ├── validators.py      # Validadores
│       ├── formatters.py      # Formatadores
│       └── logger.py          # Sistema de logs
│
├── templates/                 # Templates HTML (Jinja2)
│   ├── login.html             # Página de login
│   ├── dashboard.html         # Dashboard principal
│   ├── config.html            # Configurações
│   ├── 404.html               # Erro 404
│   └── 500.html               # Erro 500
│
├── static/                    # Arquivos estáticos
│   ├── css/
│   │   └── style.css          # Estilos CSS (70KB)
│   ├── js/
│   │   ├── app.js             # Funções utilitárias
│   │   └── dashboard.js       # Lógica do dashboard (1000+ linhas)
│   └── img/                   # Imagens (opcional)
│
└── logs/                      # Logs da aplicação (auto-criado)
    └── app.log
```

---

## 🔌 API Endpoints

### Autenticação

#### POST `/api/login`
Login de usuário

**Body:**
```json
{
  "username": "admin",
  "password": "admin"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Login realizado com sucesso"
}
```

#### POST `/api/logout`
Logout de usuário

**Response:**
```json
{
  "success": true,
  "message": "Logout realizado com sucesso"
}
```

---

### Configuração

#### GET `/api/config`
Obter configurações atuais

**Response:**
```json
{
  "success": true,
  "config": {
    "api_url": "https://api.exemplo.com",
    "api_token": "tok_***************456"
  }
}
```

#### POST `/api/config`
Atualizar configurações

**Body:**
```json
{
  "api_url": "https://api.exemplo.com",
  "api_token": "seu-token-completo"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Configuração salva com sucesso"
}
```

---

### Consultas

#### POST `/api/consultar/cpf`
Consultar CPF

**Body:**
```json
{
  "value": "12345678900"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "nome": "João da Silva",
    "cpf": "123.456.789-00",
    "data_nascimento": "01/01/1990",
    "situacao_cpf": "REGULAR",
    "telefones": [...],
    "enderecos": [...],
    // ... mais 12 categorias
  }
}
```

#### POST `/api/consultar/cnpj`
Consultar CNPJ

**Body:**
```json
{
  "value": "12345678000199"
}
```

#### POST `/api/consultar/telefone`
Consultar Telefone

**Body:**
```json
{
  "value": "11987654321"
}
```

---

### Validação

#### POST `/api/validar`
Validar CPF, CNPJ ou Telefone

**Body:**
```json
{
  "type": "cpf",
  "value": "12345678900"
}
```

**Response:**
```json
{
  "success": true,
  "valid": true
}
```

---

## 🚢 Deploy

### Heroku

```bash
# 1. Instale o Heroku CLI
# 2. Login
heroku login

# 3. Crie app
heroku create storm-consultas

# 4. Adicione variáveis de ambiente
heroku config:set FLASK_SECRET_KEY=sua-chave-secreta
heroku config:set API_URL=sua-api-url
heroku config:set API_TOKEN=seu-token

# 5. Deploy
git push heroku main
```

### Railway

```bash
# 1. Instale o Railway CLI
# 2. Login
railway login

# 3. Crie projeto
railway init

# 4. Adicione variáveis
railway variables set FLASK_SECRET_KEY=sua-chave-secreta

# 5. Deploy
railway up
```

### Docker

Crie um `Dockerfile`:

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements_web.txt .
RUN pip install --no-cache-dir -r requirements_web.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app_web:app"]
```

Build e execute:

```bash
docker build -t storm-consultas .
docker run -p 5000:5000 -e FLASK_SECRET_KEY=sua-chave storm-consultas
```

---

## 🔧 Troubleshooting

### Erro: "Módulo não encontrado"

```powershell
# Certifique-se de estar no ambiente virtual
.\venv\Scripts\Activate.ps1

# Reinstale dependências
pip install -r requirements_web.txt
```

### Erro: "API não configurada"

1. Acesse `/config`
2. Configure URL e Token
3. Teste a conexão

### Erro de CORS

Verifique se `flask-cors` está instalado:

```powershell
pip install flask-cors
```

### Porta 5000 em uso

Altere a porta em `app_web.py`:

```python
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)
```

### Sessão expira rapidamente

Aumente o tempo em `app_web.py`:

```python
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)
```

---

## 📝 Notas Adicionais

### Segurança

- ✅ Use HTTPS em produção
- ✅ Altere credenciais padrão
- ✅ Gere `FLASK_SECRET_KEY` segura
- ✅ Configure `SESSION_COOKIE_SECURE=True` em produção
- ✅ Mantenha `.env` fora do Git (adicione ao `.gitignore`)

### Performance

- Use Redis para cache (opcional)
- Configure Gunicorn com workers adequados (CPU cores × 2 + 1)
- Ative compressão Gzip no servidor web
- Use CDN para assets estáticos

### Logs

Os logs são salvos em `logs/app.log` com:
- Timestamps
- Níveis (INFO, WARNING, ERROR)
- Informações de requisições
- Erros detalhados

---

## 📞 Suporte

Para problemas ou dúvidas:
1. Verifique os logs em `logs/app.log`
2. Consulte a documentação do Flask: https://flask.palletsprojects.com/
3. Verifique as issues no GitHub (se aplicável)

---

## 📄 Licença

Este projeto é privado e proprietário. Todos os direitos reservados.

---

## 🎨 Screenshots

### Login
- Background animado com círculos flutuantes
- Tema dark moderno
- Formulário centralizado

### Dashboard
- Sidebar com navegação
- Barra superior com toggle de tema
- Formulário de busca com máscaras automáticas
- Cards organizados por categoria

### Resultados
- Visualização em cards (Visual)
- Visualização em JSON
- Ações: Copiar, Exportar, Limpar

---

**Desenvolvido com ❤️ usando Flask, Python e JavaScript**
