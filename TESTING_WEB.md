# 🧪 Storm Consultas Web - Guia de Testes

## 📋 Checklist de Testes Completo

Execute todos os testes abaixo para garantir que a aplicação está funcionando corretamente.

---

## 1️⃣ Testes de Instalação

### ✅ Teste 1: Verificar Python
```powershell
python --version
# Deve mostrar: Python 3.10.x ou superior
```

### ✅ Teste 2: Verificar Ambiente Virtual
```powershell
.\venv\Scripts\Activate.ps1
python -c "import sys; print(sys.prefix)"
# Deve mostrar o caminho do venv
```

### ✅ Teste 3: Verificar Dependências
```powershell
pip list | Select-String "Flask"
# Deve mostrar: Flask 3.0.0 ou superior
```

---

## 2️⃣ Testes de Configuração

### ✅ Teste 4: Verificar Arquivo .env
```powershell
Test-Path .env
# Deve retornar: True
```

### ✅ Teste 5: Verificar Secret Key
```powershell
Get-Content .env | Select-String "FLASK_SECRET_KEY"
# Deve mostrar uma chave (não use 'your-secret-key-here')
```

### ✅ Teste 6: Verificar Estrutura de Diretórios
```powershell
Test-Path templates; Test-Path static\css; Test-Path static\js
# Deve retornar: True True True
```

---

## 3️⃣ Testes de Servidor

### ✅ Teste 7: Iniciar Servidor
```powershell
python app_web.py
# Deve mostrar:
# * Running on http://0.0.0.0:5000
# * Restarting with stat
```

### ✅ Teste 8: Verificar Porta
Em outro terminal:
```powershell
netstat -ano | findstr :5000
# Deve mostrar conexões na porta 5000
```

### ✅ Teste 9: Acessar Página Inicial
Abra navegador em: http://localhost:5000
- Deve redirecionar para `/login`
- Deve mostrar formulário de login
- Background com círculos animados deve estar visível

---

## 4️⃣ Testes de Interface (Login)

### ✅ Teste 10: Testar Login Inválido
1. Usuário: `teste`
2. Senha: `teste123`
3. Clique em "Entrar"
4. **Esperado**: Toast vermelho com "Credenciais inválidas"

### ✅ Teste 11: Testar Login Válido
1. Usuário: `admin`
2. Senha: `admin`
3. Clique em "Entrar"
4. **Esperado**: 
   - Toast verde com "Login realizado com sucesso"
   - Redirecionamento para `/dashboard`

### ✅ Teste 12: Verificar Proteção de Rotas
1. Faça logout
2. Tente acessar: http://localhost:5000/dashboard
3. **Esperado**: Redirecionamento para `/login`

---

## 5️⃣ Testes de Dashboard

### ✅ Teste 13: Verificar Elementos da Sidebar
- [ ] Logo "Storm Consultas" visível
- [ ] Menu "Consultas" (ativo)
- [ ] Menu "Histórico"
- [ ] Menu "Configurações"
- [ ] Informações do usuário (admin)
- [ ] Botão de logout

### ✅ Teste 14: Verificar Top Bar
- [ ] Título "Dashboard"
- [ ] Botão de menu (mobile)
- [ ] Botão de toggle tema (☀️ ou 🌙)

### ✅ Teste 15: Verificar Formulário de Busca
- [ ] Select com opções: CPF, CNPJ, Telefone
- [ ] Input de busca
- [ ] Botão "Consultar"

### ✅ Teste 16: Testar Toggle de Tema
1. Clique no botão ☀️/🌙
2. **Esperado**: 
   - Tema muda de dark para light (ou vice-versa)
   - Ícone muda
   - Cores da interface mudam suavemente

---

## 6️⃣ Testes de Máscaras

### ✅ Teste 17: Máscara de CPF
1. Selecione "CPF"
2. Digite: `12345678900`
3. **Esperado**: Input mostra `123.456.789-00`

### ✅ Teste 18: Máscara de CNPJ
1. Selecione "CNPJ"
2. Digite: `12345678000199`
3. **Esperado**: Input mostra `12.345.678/0001-99`

### ✅ Teste 19: Máscara de Telefone (Celular)
1. Selecione "Telefone"
2. Digite: `11987654321`
3. **Esperado**: Input mostra `(11) 98765-4321`

### ✅ Teste 20: Máscara de Telefone (Fixo)
1. Selecione "Telefone"
2. Digite: `1133334444`
3. **Esperado**: Input mostra `(11) 3333-4444`

---

## 7️⃣ Testes de Validação

### ✅ Teste 21: Validar CPF Incompleto
1. Selecione "CPF"
2. Digite: `123.456.789`
3. Clique em "Consultar"
4. **Esperado**: Toast laranja com "CPF inválido"

### ✅ Teste 22: Validar Campo Vazio
1. Deixe input vazio
2. Clique em "Consultar"
3. **Esperado**: Toast laranja com "Por favor, digite um valor"

---

## 8️⃣ Testes de Configuração

### ✅ Teste 23: Acessar Página de Configuração
1. Clique em "Configurações" na sidebar
2. **Esperado**:
   - Formulário com campos URL e Token
   - Badge de status (Configurado/Não configurado)
   - Botões "Salvar" e "Voltar"

### ✅ Teste 24: Salvar Configuração
1. URL: `https://api.teste.com`
2. Token: `test_token_123`
3. Clique em "Salvar Configurações"
4. **Esperado**: Toast verde com "Configuração salva"

### ✅ Teste 25: Verificar Configuração Persistida
1. Volte para o dashboard
2. Retorne para Configurações
3. **Esperado**: 
   - Campos preenchidos com valores salvos
   - Badge mostra "Configurado" (verde)

### ✅ Teste 26: Toggle de Visibilidade de Senha
1. Digite algo no campo Token
2. Clique no ícone do olho
3. **Esperado**: 
   - Texto fica visível
   - Ícone muda para olho cortado
   - Clicar novamente oculta o texto

---

## 9️⃣ Testes de API (Mock)

### ✅ Teste 27: Consultar CPF (Mock)
```powershell
# Em outro terminal
curl -X POST http://localhost:5000/api/consultar/cpf `
  -H "Content-Type: application/json" `
  -d '{"value": "12345678900"}' `
  -b cookies.txt

# Deve retornar JSON com dados simulados ou erro de API
```

### ✅ Teste 28: Verificar Autenticação de API
```powershell
# Sem cookie de sessão
curl -X POST http://localhost:5000/api/consultar/cpf `
  -H "Content-Type: application/json" `
  -d '{"value": "12345678900"}'

# Deve retornar erro 401 ou redirect
```

---

## 🔟 Testes de Resultados (Requer API Real)

### ✅ Teste 29: Consultar CPF Válido
1. Configure API real em Configurações
2. Selecione "CPF"
3. Digite CPF válido
4. Clique em "Consultar"
5. **Esperado**:
   - Overlay de loading aparece
   - Toast verde após sucesso
   - Cards aparecem organizados (até 14 cards)
   - Abas "Visual" e "JSON" visíveis

### ✅ Teste 30: Verificar Cards de CPF
Verifique se todos os cards aparecem (se dados disponíveis):
- [ ] 1. Identificação
- [ ] 2. RG
- [ ] 3. Telefones
- [ ] 4. E-mails
- [ ] 5. Endereços
- [ ] 6. Vínculos Empregatícios
- [ ] 7. Benefícios
- [ ] 8. Parentes
- [ ] 9. Perfil Econômico
- [ ] 10. Perfil de Consumo
- [ ] 11. Vizinhos
- [ ] 12. Vacinas
- [ ] 13. SIAPE
- [ ] 14. PEP

### ✅ Teste 31: Alternar Abas
1. Clique em aba "JSON"
2. **Esperado**: Mostra JSON formatado
3. Clique em aba "Visual"
4. **Esperado**: Volta para cards

### ✅ Teste 32: Copiar Resultados
1. Após consulta bem-sucedida
2. Clique em botão "Copiar"
3. **Esperado**: 
   - Toast verde com "Copiado para área de transferência"
   - JSON copiado (Cole em editor para verificar)

### ✅ Teste 33: Exportar Resultados
1. Clique em botão "Exportar"
2. **Esperado**:
   - Download de arquivo `.json`
   - Nome: `consulta_YYYY-MM-DDTHH-MM-SS.json`
   - Conteúdo: JSON válido

### ✅ Teste 34: Limpar Resultados
1. Clique em botão "Limpar"
2. **Esperado**:
   - Toast azul com "Resultados limpos"
   - Seção de resultados desaparece
   - Input limpo

---

## 1️⃣1️⃣ Testes de CNPJ

### ✅ Teste 35: Consultar CNPJ
1. Selecione "CNPJ"
2. Digite CNPJ válido
3. Clique em "Consultar"
4. **Esperado**: 
   - Cards de CNPJ (até 7 cards):
     1. Dados da Empresa
     2. Atividades Econômicas
     3. Localização
     4. Contato
     5. Quadro de Sócios
     6. Filiais
     7. Informações Adicionais

---

## 1️⃣2️⃣ Testes de Telefone

### ✅ Teste 36: Consultar Telefone
1. Selecione "Telefone"
2. Digite telefone válido
3. Clique em "Consultar"
4. **Esperado**: 
   - Cards de Telefone (até 7 cards):
     1. Dados do Telefone
     2. Localização
     3. Portabilidade
     4. Titular
     5. Informações Extras
     6. Histórico
     7. Ações Relacionadas

---

## 1️⃣3️⃣ Testes de Responsividade

### ✅ Teste 37: Mobile (375px)
1. Abra DevTools (F12)
2. Toggle device toolbar (Ctrl+Shift+M)
3. Selecione iPhone SE
4. **Esperado**:
   - Sidebar oculta por padrão
   - Botão de menu visível
   - Cards ocupam largura total
   - Formulário em coluna única

### ✅ Teste 38: Tablet (768px)
1. Selecione iPad
2. **Esperado**:
   - Layout responsivo
   - Cards em 2 colunas
   - Sidebar pode aparecer/ocultar

### ✅ Teste 39: Desktop (1920px)
1. Maximize janela
2. **Esperado**:
   - Sidebar sempre visível
   - Cards em 3+ colunas
   - Espaçamento adequado

---

## 1️⃣4️⃣ Testes de Performance

### ✅ Teste 40: Tempo de Carregamento
1. Abra DevTools → Network
2. Recarregue página
3. **Esperado**: 
   - Página carrega em < 2s
   - CSS/JS carregam rápido

### ✅ Teste 41: Console de Erros
1. Abra DevTools → Console
2. **Esperado**: Nenhum erro vermelho

---

## 1️⃣5️⃣ Testes de Segurança

### ✅ Teste 42: XSS Protection
1. Digite no input: `<script>alert('XSS')</script>`
2. **Esperado**: Texto escapado, sem execução de script

### ✅ Teste 43: Session Security
1. Faça login
2. Inspecione cookies (DevTools → Application → Cookies)
3. **Esperado**: 
   - Cookie `session` presente
   - Flags: `HttpOnly`, `SameSite=Lax`

---

## 1️⃣6️⃣ Testes de Logout

### ✅ Teste 44: Logout Normal
1. Clique em botão de logout
2. **Esperado**:
   - Toast verde com "Logout realizado"
   - Redirecionamento para `/login`

### ✅ Teste 45: Sessão Expirada
1. Faça login
2. Feche navegador
3. Reabra após tempo configurado (padrão: 1 hora)
4. Tente acessar `/dashboard`
5. **Esperado**: Redirecionamento para `/login`

---

## 📊 Resumo de Testes

| Categoria | Testes | Status |
|-----------|---------|--------|
| Instalação | 3 | ⬜ |
| Configuração | 3 | ⬜ |
| Servidor | 3 | ⬜ |
| Login | 3 | ⬜ |
| Dashboard | 4 | ⬜ |
| Máscaras | 4 | ⬜ |
| Validação | 2 | ⬜ |
| Configuração API | 4 | ⬜ |
| API Mock | 2 | ⬜ |
| Resultados CPF | 6 | ⬜ |
| Resultados CNPJ | 1 | ⬜ |
| Resultados Tel | 1 | ⬜ |
| Responsividade | 3 | ⬜ |
| Performance | 2 | ⬜ |
| Segurança | 2 | ⬜ |
| Logout | 2 | ⬜ |
| **TOTAL** | **45** | **⬜** |

---

## ✅ Critérios de Sucesso

Para considerar a aplicação **100% funcional**, todos os testes devem passar:

- ✅ Todos os 45 testes executados
- ✅ Nenhum erro no console
- ✅ Máscaras funcionando corretamente
- ✅ API configurável via interface
- ✅ Resultados renderizados corretamente
- ✅ Exportação JSON funcional
- ✅ Responsivo em todos os tamanhos
- ✅ Tema dark/light funcional
- ✅ Autenticação e logout funcionando

---

## 🐛 Reportar Bugs

Se encontrar problemas:

1. Anote o número do teste que falhou
2. Capture screenshot do erro
3. Copie mensagem do console (DevTools)
4. Verifique logs em `logs/app.log`
5. Documente passos para reproduzir

---

## 🎉 Parabéns!

Se todos os testes passaram, sua aplicação Storm Consultas Web está **100% funcional**! 🚀

**Próximos passos:**
1. Configure API real em produção
2. Altere credenciais padrão
3. Deploy em servidor (Heroku, Railway, etc.)
4. Compartilhe com usuários

---

**Desenvolvido com ❤️ - Testes completos garantem qualidade!**
