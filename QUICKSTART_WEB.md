# ⚡ Storm Consultas Web - Guia Rápido

## 🚀 Início Rápido em 5 Minutos

### 1️⃣ Instalar Dependências (1 min)

```powershell
# Ative o ambiente virtual (crie se necessário)
python -m venv venv
.\venv\Scripts\Activate.ps1

# Instale as dependências
pip install -r requirements_web.txt
```

### 2️⃣ Configurar Ambiente (30 seg)

```powershell
# Copie o arquivo de exemplo
copy .env.example .env

# Gere uma chave secreta
python -c "import secrets; print(secrets.token_hex(32))"

# Cole a chave gerada no arquivo .env em FLASK_SECRET_KEY
```

### 3️⃣ Iniciar Servidor (10 seg)

```powershell
python app_web.py
```

### 4️⃣ Acessar Aplicação (10 seg)

Abra seu navegador em: **http://localhost:5000**

**Login Padrão:**
- Usuário: `admin`
- Senha: `admin`

### 5️⃣ Configurar API (1 min)

1. No dashboard, clique em **"Configurações"** na sidebar
2. Preencha:
   - **URL da API**: `https://sua-api.com`
   - **Token**: `seu-token-aqui`
3. Clique em **"Salvar Configurações"**

### 6️⃣ Fazer Primeira Consulta (30 seg)

1. No dashboard, selecione o tipo: **CPF**, **CNPJ** ou **Telefone**
2. Digite o valor (máscaras automáticas aplicadas)
3. Clique em **"Consultar"**
4. Veja os resultados organizados em cards! 🎉

---

## 📋 Checklist de Instalação

- [ ] Python 3.10+ instalado
- [ ] Ambiente virtual criado e ativado
- [ ] Dependências instaladas (`pip install -r requirements_web.txt`)
- [ ] Arquivo `.env` criado e configurado
- [ ] Secret key gerada e configurada
- [ ] Servidor iniciado (`python app_web.py`)
- [ ] Navegador aberto em `http://localhost:5000`
- [ ] Login realizado (`admin` / `admin`)
- [ ] API configurada (URL + Token)
- [ ] Primeira consulta realizada com sucesso

---

## 🎯 Comandos Essenciais

### Iniciar Desenvolvimento
```powershell
python app_web.py
```

### Iniciar Produção
```powershell
gunicorn -w 4 -b 0.0.0.0:5000 app_web:app
```

### Ver Logs
```powershell
Get-Content logs\app.log -Tail 50 -Wait
```

### Gerar Secret Key
```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

---

## 🔍 URLs Principais

| Página | URL | Descrição |
|--------|-----|-----------|
| Login | http://localhost:5000/login | Página de autenticação |
| Dashboard | http://localhost:5000/dashboard | Página principal |
| Configurações | http://localhost:5000/config | Configurar API |
| API Login | http://localhost:5000/api/login | Endpoint de login |
| API Consultar CPF | http://localhost:5000/api/consultar/cpf | Consultar CPF |

---

## 💡 Dicas Rápidas

### Alterar Porta
Edite `app_web.py` linha ~250:
```python
app.run(host='0.0.0.0', port=8080, debug=True)
```

### Alterar Credenciais
Edite `app_web.py` linha ~30:
```python
USERS = {
    'seu_usuario': 'sua_senha'
}
```

### Desabilitar Debug
No arquivo `.env`:
```env
FLASK_DEBUG=False
```

### Tema Claro/Escuro
Clique no ícone ☀️/🌙 no canto superior direito

---

## ❓ Problemas Comuns

### Erro: "Module not found"
```powershell
.\venv\Scripts\Activate.ps1
pip install -r requirements_web.txt
```

### Erro: "Port already in use"
Altere a porta em `app_web.py` ou mate o processo:
```powershell
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

### Erro: "API não configurada"
1. Acesse `/config`
2. Configure URL e Token
3. Salve

### Sessão expira
Aumente tempo em `app_web.py`:
```python
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)
```

---

## 🎨 Recursos Visuais

### Tema Dark (Padrão)
- Fundo escuro (#0f172a)
- Acentos verdes (#10b981)
- Animações suaves

### Máscaras Automáticas
- **CPF**: 000.000.000-00
- **CNPJ**: 00.000.000/0000-00
- **Telefone**: (00) 00000-0000

### Cards Organizados
- **CPF**: 14 categorias de dados
- **CNPJ**: 7 categorias de dados
- **Telefone**: 7 categorias de dados

---

## 📱 Responsivo

- ✅ Desktop (1920×1080+)
- ✅ Laptop (1366×768)
- ✅ Tablet (768×1024)
- ✅ Mobile (375×667)

---

## 🔐 Segurança

### Produção
1. Altere credenciais padrão
2. Gere secret key forte
3. Use HTTPS
4. Configure `SESSION_COOKIE_SECURE=True`
5. Não versione `.env` no Git

### Desenvolvimento
Pode usar configurações padrão, mas **nunca** em produção!

---

## 📚 Documentação Completa

Para mais detalhes, consulte:
- **README_WEB.md** - Documentação completa
- **API Endpoints** - Todos os endpoints disponíveis
- **Estrutura do Projeto** - Organização dos arquivos

---

## ✨ Próximos Passos

Após configurar:
1. ✅ Teste todas as funcionalidades
2. ✅ Personalize credenciais
3. ✅ Configure API real
4. ✅ Faça consultas de teste
5. ✅ Exporte resultados (JSON)
6. ✅ Explore os cards de dados
7. ✅ Alterne entre temas
8. ✅ Teste em mobile

---

**Pronto! 🎉 Sua aplicação web está rodando!**

Qualquer dúvida, consulte o **README_WEB.md** completo.
