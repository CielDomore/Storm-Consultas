# 💡 GUIA DE USO - Storm Consultas

## 🚀 Início Rápido

### 1️⃣ Primeira Execução
```powershell
cd c:\Users\ciel\Documents\StormConsultas
python app.py
```

### 2️⃣ Configurar API
1. Clique no ícone **⚙️** (engrenagem) no canto superior direito
2. Preencha:
   - **URL da API**: `https://sua-api.com/consulta`
   - **Token**: Seu token de autenticação
3. Clique em **Salvar**

### 3️⃣ Fazer Primeira Consulta
1. Selecione o tipo: **CPF**, **CNPJ** ou **Telefone**
2. Digite o número (máscara é aplicada automaticamente)
3. Clique em **🔍 Consultar**
4. Aguarde o loading (1-3 segundos)
5. Veja os resultados organizados!

---

## 📱 Consulta de TELEFONE

### Como Usar:
1. Selecione **"Telefone"** no dropdown
2. Digite apenas números: `22988391500`
3. O campo formata automaticamente: `(22) 98839-1500`
4. Clique em **Consultar**

### O que você verá:
- ✅ Número formatado em destaque
- ✅ DDD, Operadora, Tipo
- ✅ **Badge verde** se tem WhatsApp
- ✅ **Botão** para abrir WhatsApp Web
- ✅ Localização (Cidade, Estado)
- ✅ Dados de portabilidade (se houver)
- ✅ Informações do titular (se disponível)
- ✅ Botões para: Copiar, Ligar

### Ações Disponíveis:
```
[📋 Copiar Número]  → Copia para área de transferência
[📞 Ligar]          → Abre discador do sistema (tel:)
[💬 WhatsApp]       → Abre conversa no WhatsApp Web
```

### Exemplo Real:
```
Input:  22988391500
Output: 📱 Painel completo com:
        - Número: (22) 98839-1500
        - Operadora: CLARO
        - Tipo: MÓVEL PRÉ-PAGO
        - WhatsApp: ✓ Disponível (botão verde)
        - Localização: MIRACEMA/RJ
        - + Ações rápidas
```

---

## 👤 Consulta de CPF

### Como Usar:
1. Selecione **"CPF"** no dropdown
2. Digite apenas números: `49040839700`
3. O campo formata: `490.408.397-00`
4. Clique em **Consultar**

### O que você verá (16 Cards):

#### 1. 👤 Identificação Pessoal
- Nome completo (destaque verde)
- CPF, Data de nascimento, Idade
- Sexo, Cor/Raça
- Nome da mãe e do pai
- Situação cadastral (badge colorido)
- Cartão SUS

#### 2. 🆔 RG
- Número, Órgão emissor
- UF e Data de emissão

#### 3. 📱 Telefones
- Lista de até 5 telefones
- Badge 💬 para WhatsApp
- Tipo e Operadora
- "... e mais X telefone(s)" se houver mais

#### 4. 📧 E-mails
- Lista de até 3 e-mails
- Formatados e organizados

#### 5. 🏠 Endereços
- Endereço completo formatado
- Bairro, Cidade/UF, CEP
- Até 3 endereços exibidos

#### 6. 💼 Vínculos Empresariais
- CNPJ da empresa (verde)
- Razão Social
- Cargo/Função
- Data admissão
- Status: "Vínculo Ativo ✓" ou data término

#### 7. 🎯 Benefícios Governamentais
- Auxílio Emergencial
- Bolsa Família
- BPC
- INSS
- Total de parcelas e valores

#### 8. 👨‍👩‍👧‍👦 Rede Familiar
- Nome dos parentes
- CPF formatado
- Grau de parentesco (Mãe, Pai, Filho, Neto)

#### 9. 💰 Perfil Econômico
- Score CSB e CSBA (com cores)
  - 🟢 Verde: Baixo risco
  - 🟡 Amarelo: Médio risco
  - 🔴 Vermelho: Alto risco
- Serasa Mosaic (classificação comportamental)
- Poder aquisitivo

#### 10. 🛒 Perfil de Consumo
- **Possui**: Lista de itens que a pessoa tem
- **Alta Probabilidade**: Top 5 probabilidades >50%

#### 11. 🏘️ Vizinhos
- Lista de pessoas no mesmo endereço
- Nome, CPF, Idade, Sexo

#### 12. 💉 Histórico de Vacinação
- Nome da vacina
- Dose (1ª, 2ª, Reforço)
- Data e Lote

#### 13. 🏛️ Servidor Público (se aplicável)
- ID SIAPE
- Órgão
- Cargo
- Remuneração

#### 14. ⚠️ Alertas PEP (se aplicável)
- Card com borda laranja
- Cargo político
- Órgão

### Exemplo Real:
```
Input:  49040839700
Output: 📊 Painel com 14 cards preenchidos:
        ✅ Nome: ANA ROSA FLORENCO
        ✅ 91 anos (05/11/1933)
        ✅ 9 telefones (1 com WhatsApp)
        ✅ 1 endereço completo
        ✅ 2 vínculos empresariais (ativos)
        ✅ 12 parentes identificados
        ✅ Score: CSB 403 (Médio), CSBA 590 (Baixo)
        ✅ 20 vizinhos listados
        ✅ 2 vacinas COVID-19
        ✅ Perfil de consumo completo
```

---

## 🏢 Consulta de CNPJ

### Como Usar:
1. Selecione **"CNPJ"** no dropdown
2. Digite apenas números: `24388857000199`
3. O campo formata: `24.388.857/0001-99`
4. Clique em **Consultar**

### O que você verá (7 Cards):

#### 1. 🏢 Dados da Empresa
- Razão Social (destaque)
- Nome Fantasia
- CNPJ formatado
- Natureza Jurídica
- Tipo (Matriz/Filial)
- Porte (MEI, Micro, Pequena, etc.)
- Data de abertura
- Situação cadastral (badge)
- Capital social

#### 2. 📊 Atividades Econômicas
- **Atividade Principal** (CNAE + descrição)
- **Atividades Secundárias** (lista)

#### 3. 📍 Localização
- Endereço completo formatado
- Bairro
- Cidade/UF
- CEP

#### 4. 📞 Contato
- Telefone formatado
- E-mail corporativo

#### 5. 👥 Quadro Societário
- Nome dos sócios
- Qualificação (Sócio, Administrador, etc.)
- CPF/CNPJ (auto-detectado e formatado)

#### 6. 🏪 Filiais
- CNPJ de cada filial
- Nome/Razão Social
- Cidade/UF

### Exemplo Real:
```
Input:  24388857000199
Output: 🏢 Painel com 6 cards:
        ✅ Razão: ASSOCIAÇÃO COMERCIAL
        ✅ CNPJ: 24.388.857/0001-99
        ✅ Situação: ATIVA
        ✅ Endereço completo
        ✅ 1 sócio identificado
        ✅ Atividades econômicas detalhadas
```

---

## 🎨 Navegação na Interface

### Abas Disponíveis:

#### 1️⃣ **Painel Visual** (Recomendado)
- Dados organizados em cards bonitos
- Fácil de ler e navegar
- Scroll suave
- Ideal para visualização rápida

#### 2️⃣ **Árvore JSON**
- Estrutura hierárquica navegável
- Expandir/Colapsar nós
- Ideal para explorar dados brutos
- Busca por campos específicos

#### 3️⃣ **JSON Raw**
- Dados brutos da API
- Formatado e indentado
- Ideal para debugging
- Copiar/colar completo

### Barra de Ferramentas:

```
[📋 Copiar JSON]  → Copia resposta completa para área de transferência
[💾 Exportar]     → Salva JSON em arquivo .json
[⚙️ Config]       → Abre configurações (URL e Token)
```

---

## 💡 Dicas e Truques

### ✅ Validação Automática
- O sistema valida CPF/CNPJ com **Dígito Verificador**
- Se inválido, mensagem de erro aparece
- Telefone: valida formato brasileiro

### 🎯 Máscaras Automáticas
- Digite apenas números
- O campo aplica máscara ao digitar
- Exemplo: `49040839700` vira `490.408.397-00`

### 📋 Copiar Dados
- Hover sobre qualquer campo
- Click direito → Copiar (se habilitado)
- Ou use botão "Copiar JSON" para tudo

### 💾 Exportar Resultados
1. Clique em **💾 Exportar**
2. Escolha local para salvar
3. Arquivo será salvo como:
   - `consulta_cpf_49040839700_20251006.json`
   - `consulta_cnpj_24388857000199_20251006.json`
   - `consulta_telefone_22988391500_20251006.json`

### 🔍 Busca na Árvore JSON
- Use a aba "Árvore JSON"
- Expanda nós clicando no ▶
- Navegue hierarquicamente
- Encontre campos específicos facilmente

### 🎨 Toasts (Notificações)
- **Verde**: ✓ Sucesso (consulta OK)
- **Vermelho**: ✗ Erro (API, validação)
- **Amarelo**: ⚠️ Aviso (cache usado)
- **Azul**: ℹ️ Informação (copiado, etc.)

---

## 🐛 Solução de Problemas

### Erro: "Token inválido"
**Solução:**
1. Clique em ⚙️ Configurações
2. Verifique o token
3. Cole novamente (sem espaços)
4. Salve e tente novamente

### Erro: "URL da API não configurada"
**Solução:**
1. Abra configurações
2. Insira URL completa: `https://...`
3. Deve começar com `http://` ou `https://`

### Loading infinito
**Solução:**
1. Verifique conexão com internet
2. Confirme que API está online
3. Teste URL no navegador
4. Verifique token no Postman/Insomnia

### Dados não aparecem no painel
**Solução:**
1. Verifique aba "JSON Raw" se dados chegaram
2. Se sim, pode ser estrutura diferente da API
3. Verifique console (F12 no navegador)
4. Entre em contato com suporte

### CPF/CNPJ inválido
**Solução:**
- Sistema valida **Dígito Verificador**
- Se erro persiste, número está realmente inválido
- Use validador online para confirmar

---

## 🔐 Segurança

### Token da API
- Armazenado de forma **segura** no sistema
- Não é visível em logs
- Não é exposto em toasts de erro
- Use variáveis de ambiente para produção

### Dados Pessoais
- Dados são **temporários** (não salvos em banco)
- Cache de API expira em **5 minutos**
- Feche o aplicativo para limpar cache
- Não compartilhe resultados sem consentimento

### LGPD
- Consultas devem ter **finalidade legítima**
- Obtenha **consentimento** quando necessário
- Mantenha **registro** de consultas (se obrigatório)
- Respeite direitos dos titulares

---

## 📊 Estatísticas de Uso

### Cache da API
- **Duração**: 5 minutos
- **Benefício**: Evita consultas duplicadas
- **Economia**: Até 80% menos requisições
- **Limpar**: Feche e reabra o app

### Performance
- **Consulta**: 1-3 segundos (depende da API)
- **Renderização**: ~500ms
- **Animações**: 400ms (suaves)
- **Memória**: ~50-100 MB

### Logs
- **Local**: `logs/storm_consultas.log`
- **Rotação**: 10 MB por arquivo
- **Backups**: Últimos 5 arquivos
- **Formato**: [TIMESTAMP] [LEVEL] Mensagem

---

## 🚀 Atalhos de Teclado

```
Ctrl + Q  → Fechar aplicativo
Ctrl + ,  → Abrir configurações
Ctrl + C  → Copiar JSON (na aba JSON Raw)
F5        → Atualizar painel
Ctrl + F  → Buscar na árvore JSON (futuro)
```

---

## 📞 Suporte

### Recursos Disponíveis:
- 📖 **README.md** - Documentação completa
- 🚀 **QUICKSTART.md** - Início rápido
- 📋 **CHANGELOG.md** - Histórico de versões
- 🗺️ **MAPEAMENTO_API.md** - Estrutura de dados
- 🎨 **PREVIEW_VISUAL.md** - Exemplos visuais
- 💡 **GUIA_DE_USO.md** - Este arquivo

### Problemas Comuns:
1. Token inválido → Configurações
2. URL errada → Configurações
3. Dados faltando → Estrutura da API diferente
4. Lentidão → Verifique internet/API

### Melhorias Futuras:
- [ ] Histórico de consultas (SQLite)
- [ ] Exportar para PDF
- [ ] Exportar para Excel
- [ ] Consultas em lote
- [ ] Gráficos e estatísticas
- [ ] Modo claro (light theme)
- [ ] Tradução (i18n)

---

## ✨ Recursos Extras

### 🎨 Temas
- **Dark Mode**: Padrão (atual)
- **Cores**: Verde (#10B981), Laranja (#F59E0B), Vermelho (#EF4444)
- **Personalização**: Futuro (temas customizáveis)

### 📱 WhatsApp Integration
- Detecção automática de números com WhatsApp
- Botão direto para abrir conversa
- Link: `https://wa.me/5522988391500`

### 📊 Visualizações
- Cards organizados
- Badges coloridos
- Divisores visuais
- Ícones contextuais
- Animações suaves

---

## 🎯 Boas Práticas

### ✅ DO:
- ✅ Configure token antes da primeira consulta
- ✅ Valide números antes de consultar
- ✅ Use aba "Painel" para visualização rápida
- ✅ Exporte dados importantes
- ✅ Respeite LGPD e privacidade

### ❌ DON'T:
- ❌ Compartilhe token publicamente
- ❌ Faça consultas excessivas (cache ajuda)
- ❌ Ignore erros de validação
- ❌ Consulte sem consentimento
- ❌ Armazene dados sensíveis sem proteção

---

## 📚 Recursos de Aprendizado

### Para Desenvolvedores:
- **app.py** - Aplicação principal
- **src/core/** - Lógica de negócio
- **src/ui/** - Interface gráfica
- **src/utils/** - Utilitários

### Tecnologias Usadas:
- **PyQt6** - Framework GUI
- **requests** - HTTP client
- **Python 3.10+** - Linguagem
- **Type hints** - Tipagem estática
- **Dataclasses** - Estruturas de dados

---

**🎉 Aproveite o Storm Consultas!**

Para mais informações, consulte:
- README.md (documentação completa)
- SHOWCASE.py (demonstração interativa)
- Logs em `logs/` (debugging)

💡 **Dica Final**: Use a aba "Painel Visual" para consultas rápidas e "JSON Raw" quando precisar de dados completos para integração!
