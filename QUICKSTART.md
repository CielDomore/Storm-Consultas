# 🚀 Guia de Início Rápido - StormConsultas 2.0

## ⚡ Instalação Rápida (5 minutos)

### Windows

1. **Abra o Terminal** no diretório do projeto
2. **Execute**:
   ```cmd
   run.bat
   ```
3. **Pronto!** A aplicação será iniciada automaticamente

### Linux / macOS

1. **Abra o Terminal** no diretório do projeto
2. **Torne o script executável**:
   ```bash
   chmod +x run.sh
   ```
3. **Execute**:
   ```bash
   ./run.sh
   ```
4. **Pronto!** A aplicação será iniciada automaticamente

---

## 📝 Primeiro Uso

### 1. Configure sua API

Ao abrir a aplicação pela primeira vez:

1. Clique em **"⚙️ Configurações"** no canto superior direito
2. Preencha:
   - **Base URL**: `https://owndata.zip/OwnData/api.php` (ou sua API)
   - **Token**: Seu token de acesso
3. Clique em **"💾 Salvar"**

✅ **Token configurado!** Você verá um badge verde confirmando.

---

### 2. Realize sua primeira consulta

#### Consultar CPF:

1. Selecione **"📄 CPF"**
2. Digite: `123.456.789-00`
   - _A máscara é aplicada automaticamente!_
3. Marque: **"✓ Declaro possuir base legal..."**
4. Clique: **"🚀 Consultar"**

#### Você verá:
- ⏳ **Loading animado** durante a busca
- ✅ **Notificação de sucesso** com animação
- 📊 **Resultados organizados** em 3 formatos:
  - **Painel**: Dados estruturados e legíveis
  - **JSON**: Formato técnico
  - **Árvore**: Visualização hierárquica

---

### 3. Explore os recursos

#### 💾 Exportar Resultados
- Clique em **"💾 Exportar JSON"**
- Escolha onde salvar
- Arquivo JSON formatado será criado

#### 📋 Copiar JSON
- Clique em **"📋 Copiar JSON"**
- Cole onde precisar (Ctrl+V)

#### 🔄 Nova Consulta
- Clique em **"🔄 Limpar"**
- Formulário será resetado

---

## 🎯 Dicas Profissionais

### ⚡ Atalhos de Teclado

- **Enter** no campo de busca = Consultar
- **Escape** = Fechar notificações
- **Ctrl+C** no JSON = Copiar

### 🎨 Recursos Visuais

- **Hover nos botões** = Animação de destaque
- **Notificações coloridas**:
  - 🟢 Verde = Sucesso
  - 🔴 Vermelho = Erro
  - 🟡 Amarelo = Aviso
  - 🔵 Azul = Informação

### 💡 Funcionalidades Inteligentes

- **Cache automático**: Consultas recentes são instantâneas
- **Validação em tempo real**: Erros são mostrados imediatamente
- **Máscaras automáticas**: Formatação enquanto você digita
- **Feedback visual**: Sempre saiba o que está acontecendo

---

## 🔒 Segurança e LGPD

### ⚠️ Importante

**Este sistema processa dados pessoais.** Você DEVE:

1. ✅ Ter **base legal** para cada consulta
2. ✅ Informar os **titulares** sobre o tratamento
3. ✅ Implementar **medidas de segurança**
4. ✅ Manter **registro** das operações

### 🛡️ O que o StormConsultas faz por você:

- ✅ Armazena credenciais de forma segura
- ✅ Valida todas as entradas
- ✅ Registra operações em logs
- ✅ Exige declaração de base legal
- ✅ Comunicação via HTTPS

---

## 🐛 Problemas Comuns

### "Token não configurado"
**➜** Vá em Configurações e adicione seu token

### "Erro de validação"
**➜** Verifique se o formato está correto:
- CPF: `000.000.000-00`
- CNPJ: `00.000.000/0000-00`
- Tel: `(00) 00000-0000`

### "Erro de conexão"
**➜** Verifique:
- Internet funcionando?
- URL da API correta?
- Token válido?

### Interface não abre
**➜** Reinstale dependências:
```bash
pip install --upgrade -r requirements.txt
```

---

## 📞 Precisa de Ajuda?

### 📚 Documentação Completa
Leia o `README.md` para informações detalhadas

### 🔍 Logs
Verifique `logs/app.log` para detalhes técnicos

### 💬 Suporte
- Email: suporte@stormconsultas.com.br
- Telefone: Em breve

---

## 🎓 Próximos Passos

Agora que você domina o básico:

1. 📊 Explore diferentes tipos de consulta (CPF, CNPJ, Telefone)
2. 🎨 Personalize as configurações
3. 💾 Experimente exportar dados
4. 📈 Acompanhe os logs de uso

---

## ⭐ Recursos Avançados (Em Breve)

- 📦 **Consultas em lote**: Processe múltiplos registros
- 📊 **Dashboard**: Visualize estatísticas de uso
- 📝 **Histórico**: Acesse consultas anteriores
- 🎨 **Temas**: Escolha suas cores favoritas

---

**Bem-vindo ao StormConsultas 2.0!** 🎉

Transforme dados em insights com velocidade e elegância.

---

_Desenvolvido com ❤️ pela Storm Team_
