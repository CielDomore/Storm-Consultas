// ========================================
// Storm Consultas - Dashboard Logic
// ========================================

let lastResults = null;
let historyItems = [];
let activePage = 'consulta';

// === INPUT MASKS ===
const masks = {
    cpf: '000.000.000-00',
    cnpj: '00.000.000/0000-00',
    telefone: '(00) 00000-0000'
};

// Mask patterns
function applyMask(value, type) {
    if (!value) return '';
    
    // Remove all non-numeric characters
    const numbers = value.replace(/\D/g, '');
    
    if (type === 'cpf') {
        // 000.000.000-00
        return numbers
            .replace(/(\d{3})(\d)/, '$1.$2')
            .replace(/(\d{3})(\d)/, '$1.$2')
            .replace(/(\d{3})(\d{1,2})$/, '$1-$2')
            .substring(0, 14);
    } else if (type === 'cnpj') {
        // 00.000.000/0000-00
        return numbers
            .replace(/(\d{2})(\d)/, '$1.$2')
            .replace(/(\d{3})(\d)/, '$1.$2')
            .replace(/(\d{3})(\d)/, '$1/$2')
            .replace(/(\d{4})(\d{1,2})$/, '$1-$2')
            .substring(0, 18);
    } else if (type === 'telefone') {
        // (00) 00000-0000 ou (00) 0000-0000
        if (numbers.length <= 10) {
            return numbers
                .replace(/(\d{2})(\d)/, '($1) $2')
                .replace(/(\d{4})(\d{1,4})$/, '$1-$2')
                .substring(0, 14);
        } else {
            return numbers
                .replace(/(\d{2})(\d)/, '($1) $2')
                .replace(/(\d{5})(\d{1,4})$/, '$1-$2')
                .substring(0, 15);
        }
    }
    
    return value;
}

// === SEARCH TYPE CHANGE ===
function onTypeChange() {
    const typeSelect = document.getElementById('queryType');
    const searchInput = document.getElementById('queryValue');
    
    if (!typeSelect || !searchInput) return;
    
    const type = typeSelect.value;
    
    // Update placeholder
    const placeholders = {
        cpf: '000.000.000-00',
        cnpj: '00.000.000/0000-00',
        telefone: '(00) 00000-0000'
    };
    
    searchInput.placeholder = placeholders[type] || 'Digite o valor';
    searchInput.value = '';
    searchInput.focus();
}

// === APPLY MASK ON INPUT ===
function setupInputMask() {
    const typeSelect = document.getElementById('queryType');
    const searchInput = document.getElementById('queryValue');
    
    if (!searchInput || !typeSelect) return;
    
    searchInput.addEventListener('input', (e) => {
        const type = typeSelect.value;
        const cursorPos = e.target.selectionStart;
        const oldValue = e.target.value;
        const newValue = applyMask(oldValue, type);
        
        e.target.value = newValue;
        
        // Try to maintain cursor position
        if (newValue.length < oldValue.length) {
            e.target.setSelectionRange(cursorPos, cursorPos);
        }
    });
    
    typeSelect.addEventListener('change', onTypeChange);
}

// === PERFORM SEARCH ===
async function performSearch(event) {
    event.preventDefault();
    
    const typeSelect = document.getElementById('queryType');
    const searchInput = document.getElementById('queryValue');
    
    if (!typeSelect || !searchInput) {
        showToast('Elementos do formulário não encontrados', 'error');
        return;
    }
    
    const type = typeSelect.value;
    const value = searchInput.value.replace(/\D/g, ''); // Remove mask
    
    // Validation
    if (!value) {
        showToast('Por favor, digite um valor para consultar', 'warning');
        return;
    }
    
    // Validate length
    const validLengths = {
        cpf: 11,
        cnpj: 14,
        telefone: [10, 11]
    };
    
    if (type === 'telefone') {
        if (!validLengths.telefone.includes(value.length)) {
            showToast('Telefone deve ter 10 ou 11 dígitos', 'warning');
            return;
        }
    } else if (value.length !== validLengths[type]) {
        showToast(`${type.toUpperCase()} inválido`, 'warning');
        return;
    }
    
    // Show loading
    showLoading(`Consultando ${type.toUpperCase()}...`);
    
    try {
        const response = await fetch(`/api/consultar/${type}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ value })
        });
        
        const data = await response.json();
        
        hideLoading();
        
        if (data.success) {
            lastResults = data.data;
            displayResults(data.data, type, value);
            try {
                await fetchHistory(true);
            } catch (historyError) {
                console.error('Erro ao atualizar histórico:', historyError);
            }
            showToast('Consulta realizada com sucesso!', 'success');
        } else {
            showToast(data.error || 'Erro ao realizar consulta', 'error');
        }
    } catch (error) {
        hideLoading();
        console.error('Erro na consulta:', error);
        showToast('Erro ao realizar consulta. Verifique sua conexão.', 'error');
    }
}

// === DISPLAY RESULTS ===
function displayResults(data, type, queryValue = '') {
    const resultsSection = document.getElementById('resultsSection');
    const visualResults = document.getElementById('visualResults');
    const jsonResults = document.getElementById('jsonResults');
    
    if (!resultsSection || !visualResults || !jsonResults) return;
    
    // Show results section
    resultsSection.style.display = 'block';
    
    // Generate visual cards
    let visualHtml = '';
    if (type === 'cpf') {
        visualHtml = generateCPFCards(data, queryValue);
    } else if (type === 'cnpj') {
        visualHtml = generateCNPJCards(data, queryValue);
    } else if (type === 'telefone') {
        visualHtml = generateTelefoneCards(data, queryValue);
    }
    
    visualResults.innerHTML = visualHtml;
    
    // Generate JSON view
    jsonResults.innerHTML = JSON.stringify(data, null, 2);
    
    // Switch to visual tab
    switchTab('visual');
}

// ========================================
// HISTORY MANAGEMENT
// ========================================

const PAGE_TITLES = {
    consulta: 'Consultas',
    historico: 'Histórico'
};

const HISTORY_TYPE_LABELS = {
    cpf: 'Consulta de CPF',
    cnpj: 'Consulta de CNPJ',
    telefone: 'Consulta de Telefone'
};

function setActivePage(page) {
    activePage = page;

    const sections = document.querySelectorAll('.page-section');
    sections.forEach(section => {
        if (section.dataset.page === page) {
            section.style.display = '';
            section.classList.add('active');
        } else {
            section.style.display = 'none';
            section.classList.remove('active');
        }
    });

    const navItems = document.querySelectorAll('.sidebar-nav .nav-item[data-page]');
    navItems.forEach(item => {
        if (item.dataset.page === page) {
            item.classList.add('active');
        } else {
            item.classList.remove('active');
        }
    });

    const headerTitle = document.querySelector('.top-bar h1');
    if (headerTitle) {
        headerTitle.textContent = PAGE_TITLES[page] || 'Dashboard';
    }

    if (page === 'consulta') {
        const searchInput = document.getElementById('queryValue');
        if (searchInput) {
            searchInput.focus();
        }
    }

    if (page === 'historico') {
        fetchHistory(true);
    }
}

function setupNavigation() {
    const navItems = document.querySelectorAll('.sidebar-nav .nav-item[data-page]');
    navItems.forEach(item => {
        item.addEventListener('click', (event) => {
            event.preventDefault();
            const targetPage = item.dataset.page;
            if (targetPage) {
                setActivePage(targetPage);
            }
        });
    });
}

function getHistoryTypeLabel(type) {
    return HISTORY_TYPE_LABELS[type] || 'Consulta';
}

function mapToneToBadge(tone) {
    const tones = {
        success: 'success',
        warning: 'warning',
        danger: 'danger',
        info: 'info'
    };
    return tones[tone] || 'secondary';
}

function setHistoryLoading(isLoading) {
    const loader = document.getElementById('historyLoading');
    if (loader) {
        loader.style.display = isLoading ? 'flex' : 'none';
    }
}

function updateHistoryCounters(count) {
    const listCounter = document.getElementById('historyCount');
    if (listCounter) {
        listCounter.textContent = count;
    }

    const navBadge = document.querySelector('.nav-item[data-page="historico"] .nav-count');
    if (navBadge) {
        navBadge.textContent = count;
        navBadge.style.display = count > 0 ? 'inline-flex' : 'none';
    }
}

function buildHistoryItem(entry) {
    const summary = entry.summary || {};
    const iconClass = summary.icon || 'fas fa-search';
    const subtitle = summary.subtitle || entry.masked_query || entry.query;
    const details = Array.isArray(summary.details) ? summary.details : [];
    const detailsHtml = details.length ? `
        <div class="chip-group">
            ${details.slice(0, 4).map(detail => `
                <span class="chip chip-outline">
                    <strong>${escapeHtml(String(detail.label ?? 'Info'))}:</strong>
                    ${escapeHtml(String(detail.value ?? 'N/A'))}
                </span>
            `).join('')}
        </div>
    ` : '';
    const extraDetails = details.length > 4 ? `<p class="timeline-more">+${details.length - 4} dados adicionais</p>` : '';
    const status = summary.status || null;
    const statusClass = mapToneToBadge(status?.tone);
    const statusHtml = status ? `
        <span class="badge badge-${statusClass}" title="${escapeHtml(status.label || '')}">
            ${escapeHtml(status.value || '')}
        </span>
    ` : '';
    const timestamp = formatDate(entry.timestamp);
    const userChip = entry.user ? `<span class="chip chip-outline"><i class="fas fa-user"></i> ${escapeHtml(entry.user)}</span>` : '';
    const typeLabel = getHistoryTypeLabel(entry.type);
    const maskedValue = entry.masked_query || subtitle;

    return `
        <div class="timeline-item" data-entry-id="${entry.id}">
            <div class="timeline-header">
                <span class="chip chip-secondary">${escapeHtml(typeLabel)}</span>
                <span class="chip chip-outline">${escapeHtml(maskedValue || '')}</span>
                <span class="timeline-more">${escapeHtml(timestamp)}</span>
                ${userChip}
            </div>
            <div class="card card-history">
                <div class="card-header">
                    <i class="${iconClass}"></i>
                    <h3>${escapeHtml(summary.title || typeLabel)}</h3>
                    <div class="card-header-actions">
                        ${statusHtml}
                    </div>
                </div>
                <div class="card-body">
                    ${subtitle ? `<p class="text-muted">${escapeHtml(subtitle)}</p>` : ''}
                    ${detailsHtml}
                    ${extraDetails}
                    <div class="history-actions">
                        <button class="btn btn-secondary" data-action="view" data-id="${entry.id}">
                            <i class="fas fa-eye"></i>
                            Ver detalhes
                        </button>
                        <button class="btn btn-outline" data-action="remove" data-id="${entry.id}">
                            <i class="fas fa-trash"></i>
                            Remover
                        </button>
                    </div>
                </div>
            </div>
        </div>
    `;
}

function renderHistory(items = []) {
    const timeline = document.getElementById('historyTimeline');
    const emptyState = document.getElementById('historyEmptyState');
    if (!timeline) {
        return;
    }

    if (!Array.isArray(items) || items.length === 0) {
        timeline.innerHTML = '';
        updateHistoryCounters(0);
        if (emptyState) {
            emptyState.style.display = 'flex';
        }
        return;
    }

    if (emptyState) {
        emptyState.style.display = 'none';
    }

    updateHistoryCounters(items.length);
    timeline.innerHTML = items.map(buildHistoryItem).join('');
}

async function fetchHistory(force = false) {
    if (!force && historyItems.length > 0) {
        return historyItems;
    }

    const shouldShowLoader = activePage === 'historico';
    if (shouldShowLoader) {
        setHistoryLoading(true);
    }

    try {
        const response = await fetch('/api/historico');
        const data = await response.json();
        if (data.success) {
            historyItems = Array.isArray(data.items) ? data.items : [];
            renderHistory(historyItems);
            return historyItems;
        }
        throw new Error(data.message || 'Erro ao carregar histórico');
    } catch (error) {
        console.error('Erro ao carregar histórico:', error);
        if (activePage === 'historico') {
            showToast('Não foi possível carregar o histórico', 'error');
        }
        renderHistory(historyItems);
        return historyItems;
    } finally {
        if (shouldShowLoader) {
            setHistoryLoading(false);
        }
    }
}

async function deleteHistoryEntry(entryId) {
    try {
        const response = await fetch(`/api/historico/${entryId}`, {
            method: 'DELETE'
        });
        const data = await response.json();
        if (data.success) {
            historyItems = historyItems.filter(item => item.id !== entryId);
            renderHistory(historyItems);
            showToast('Registro removido do histórico', 'success');
        } else {
            showToast(data.message || 'Não foi possível remover o registro', 'warning');
        }
    } catch (error) {
        console.error('Erro ao remover histórico:', error);
        showToast('Erro ao remover registro do histórico', 'error');
    }
}

async function clearHistory() {
    const confirmed = window.confirm('Tem certeza de que deseja limpar todo o histórico? Esta ação não pode ser desfeita.');
    if (!confirmed) {
        return;
    }

    try {
        const response = await fetch('/api/historico', {
            method: 'DELETE'
        });
        const data = await response.json();
        if (data.success) {
            historyItems = [];
            renderHistory(historyItems);
            showToast('Histórico limpo com sucesso!', 'success');
        } else {
            showToast(data.message || 'Não foi possível limpar o histórico', 'warning');
        }
    } catch (error) {
        console.error('Erro ao limpar histórico:', error);
        showToast('Erro ao limpar histórico', 'error');
    }
}

function viewHistoryEntry(entryId) {
    const entry = historyItems.find(item => item.id === entryId);
    if (!entry) {
        showToast('Registro não encontrado no histórico', 'warning');
        return;
    }

    lastResults = entry.data;
    displayResults(entry.data, entry.type, entry.query);
    setActivePage('consulta');
    showToast('Consulta carregada a partir do histórico', 'info');
}

function bindHistoryActions() {
    const timeline = document.getElementById('historyTimeline');
    if (timeline) {
        timeline.addEventListener('click', (event) => {
            const button = event.target.closest('button[data-action]');
            if (!button) {
                return;
            }
            const entryId = button.dataset.id;
            if (!entryId) {
                return;
            }

            if (button.dataset.action === 'view') {
                viewHistoryEntry(entryId);
            } else if (button.dataset.action === 'remove') {
                deleteHistoryEntry(entryId);
            }
        });
    }

    const refreshBtn = document.getElementById('historyRefreshBtn');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', async () => {
            await fetchHistory(true);
            showToast('Histórico atualizado', 'success');
        });
    }

    const clearBtn = document.getElementById('historyClearBtn');
    if (clearBtn) {
        clearBtn.addEventListener('click', clearHistory);
    }

    const navigateButtons = document.querySelectorAll('[data-page-target="consulta"]');
    navigateButtons.forEach(btn => {
        btn.addEventListener('click', () => setActivePage('consulta'));
    });
}

// === TAB SWITCHING ===
function switchTab(tabName) {
    // Update buttons
    const tabButtons = document.querySelectorAll('.tab-btn');
    tabButtons.forEach(btn => {
        if (btn.dataset.tab === tabName) {
            btn.classList.add('active');
        } else {
            btn.classList.remove('active');
        }
    });
    
    // Update panes
    const tabPanes = document.querySelectorAll('.tab-pane');
    tabPanes.forEach(pane => {
        if (pane.id === `${tabName}Tab`) {
            pane.classList.add('active');
        } else {
            pane.classList.remove('active');
        }
    });
}

// === COPY RESULTS ===
function copyResults() {
    if (!lastResults) {
        showToast('Nenhum resultado para copiar', 'warning');
        return;
    }
    
    const jsonStr = JSON.stringify(lastResults, null, 2);
    copyToClipboard(jsonStr);
}

// === EXPORT RESULTS ===
function exportResults() {
    if (!lastResults) {
        showToast('Nenhum resultado para exportar', 'warning');
        return;
    }
    
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
    const filename = `consulta_${timestamp}.json`;
    
    downloadJSON(lastResults, filename);
}

// === CLEAR RESULTS ===
function clearResults() {
    const resultsSection = document.getElementById('resultsSection');
    const visualResults = document.getElementById('visualResults');
    const jsonResults = document.getElementById('jsonResults');
    const searchInput = document.getElementById('queryValue');
    
    if (resultsSection) resultsSection.style.display = 'none';
    if (visualResults) visualResults.innerHTML = '';
    if (jsonResults) jsonResults.innerHTML = '';
    if (searchInput) searchInput.value = '';
    
    lastResults = null;
    showToast('Resultados limpos', 'info');
}

// ========================================
// PROCESS API RESPONSE
// ========================================
function processApiResponse(apiData) {
    if (!apiData) return {};
    if (Array.isArray(apiData)) {
        return apiData[0] || {};
    }
    if (apiData.msg && Array.isArray(apiData.msg) && apiData.msg.length > 0) {
        return apiData.msg[0];
    }
    if (apiData.data && Array.isArray(apiData.data) && apiData.data.length > 0) {
        return apiData.data[0];
    }
    return apiData;
}

function processApiList(apiData) {
    if (!apiData) return [];
    if (Array.isArray(apiData)) return apiData;
    if (Array.isArray(apiData.msg)) return apiData.msg;
    if (Array.isArray(apiData.data)) return apiData.data;
    const primary = processApiResponse(apiData);
    return primary ? [primary] : [];
}

function formatLabel(label) {
    if (!label) return '';
    return label
        .replace(/__/g, ' / ')
        .replace(/_/g, ' ')
        .replace(/\b\w/g, char => char.toUpperCase());
}

function formatDateValue(value) {
    if (!value) return 'N/A';
    if (typeof value !== 'string') {
        return value;
    }
    const isoMatch = value.match(/^\d{4}-\d{2}-\d{2}/);
    if (isoMatch) {
        const [year, month, day] = isoMatch[0].split('-');
        return `${day}/${month}/${year}`;
    }
    return value;
}

// ========================================
// CPF CARDS GENERATION
// ========================================

function generateCPFCards(apiData, queryValue = '') {
    const data = apiData || {};
    const basic = data.DadosBasicos || {};
    const economic = data.DadosEconomicos || {};
    const score = economic.score || {};
    const poderAquisitivo = economic.poderAquisitivo || {};
    const mosaic = economic.serasaMosaic || {};
    const obito = basic.obito || data.obito || {};
    const situacao = basic.situacaoCadastral || {};
    const documentoRG = data.registroGeral || {};
    const tituloEleitor = data.tituloEleitor || {};
    const documentos = data.listaDocumentos || {};
    const cnsList = Array.isArray(documentos.CNS) ? documentos.CNS : [];
    const identidade = documentos.outros && documentos.outros.Identidade ? documentos.outros.Identidade : {};
    const addresses = Array.isArray(data.enderecos) ? data.enderecos : [];
    const telefones = Array.isArray(data.telefones) ? data.telefones : [];
    const emails = Array.isArray(data.emails) ? data.emails : [];
    const parentes = Array.isArray(data.parentes) ? data.parentes : [];
    const empresas = Array.isArray(data.empresas) ? data.empresas : [];
    const beneficios = Array.isArray(data.beneficios) ? data.beneficios : [];
    const impostos = Array.isArray(data.DadosImposto) ? data.DadosImposto : [];
    const vacinas = Array.isArray(data.imunoBiologicos) ? data.imunoBiologicos : [];
    const consumo = data.perfilConsumo || data.perfil_consumo || {};
    const vizinhos = Array.isArray(data.vizinhos) ? data.vizinhos : [];
    const maskedCpf = queryValue ? applyMask(queryValue, 'cpf') : getSafeValue(basic, 'cpf');
    const obitoFlag = String(obito.obito || '').toLowerCase() === 'sim';
    const situacaoDescricao = situacao.descricaoSituacaoCadastral || 'Não informado';
    const situacaoBadge = situacao.codigoSituacaoCadastral === '2' ? 'success' : 'warning';
    const cards = [];

    cards.push(`
        <div class="card card-summary">
            <div class="card-header">
                <i class="fas fa-chart-pie"></i>
                <h3>Resumo da Consulta</h3>
            </div>
            <div class="card-body">
                <div class="summary-grid">
                    <div class="summary-item">
                        <p class="summary-label">CPF consultado</p>
                        <span class="badge badge-primary badge-pill">${maskedCpf || getSafeValue(basic, 'cpf')}</span>
                    </div>
                    <div class="summary-item">
                        <p class="summary-label">Nome</p>
                        <span class="card-value">${getSafeValue(basic, 'nome')}</span>
                    </div>
                    <div class="summary-item">
                        <p class="summary-label">Situação cadastral</p>
                        <span class="badge badge-${situacaoBadge}">${situacaoDescricao}</span>
                    </div>
                    <div class="summary-item">
                        <p class="summary-label">Óbito</p>
                        <span class="badge badge-${obitoFlag ? 'danger' : 'success'}">${obitoFlag ? 'SIM' : 'NÃO'}</span>
                    </div>
                    ${score.scoreCSB ? `
                    <div class="summary-item">
                        <p class="summary-label">Score CSB</p>
                        <span class="badge badge-info">${score.scoreCSB} · ${score.scoreCSBFaixaRisco || 'Risco'}</span>
                    </div>` : ''}
                    ${poderAquisitivo.poderAquisitivoDescricao ? `
                    <div class="summary-item">
                        <p class="summary-label">Poder aquisitivo</p>
                        <span class="badge badge-secondary">${poderAquisitivo.poderAquisitivoDescricao}</span>
                    </div>` : ''}
                </div>
            </div>
        </div>
    `);

    cards.push(`
        <div class="card">
            <div class="card-header">
                <i class="fas fa-id-card"></i>
                <h3>Dados Básicos</h3>
            </div>
            <div class="card-body">
                <p><strong>Data de nascimento:</strong> <span class="card-value">${getSafeValue(basic, 'dataNascimento')}</span></p>
                <p><strong>Sexo:</strong> <span class="card-value">${getSafeValue(basic, 'sexo')}</span></p>
                <p><strong>Cor:</strong> <span class="card-value">${getSafeValue(basic, 'cor')}</span></p>
                <p><strong>Mãe:</strong> <span class="card-value">${getSafeValue(basic, 'nomeMae')}</span></p>
                <p><strong>Pai:</strong> <span class="card-value">${getSafeValue(basic, 'nomePai')}</span></p>
                <p><strong>Município de nascimento:</strong> <span class="card-value">${getSafeValue(basic, 'municipioNascimento')}</span></p>
                <p><strong>Escolaridade:</strong> <span class="card-value">${getSafeValue(basic, 'escolaridade')}</span></p>
                <p><strong>Nacionalidade:</strong> <span class="card-value">${getSafeValue(basic, 'nacionalidade')}</span></p>
            </div>
        </div>
    `);

    if (economic && (economic.renda || Object.keys(score).length || Object.keys(poderAquisitivo).length || Object.keys(mosaic).length)) {
        cards.push(`
            <div class="card">
                <div class="card-header">
                    <i class="fas fa-chart-line"></i>
                    <h3>Perfil Econômico</h3>
                </div>
                <div class="card-body">
                    ${economic.renda ? `<p><strong>Renda estimada:</strong> <span class="card-value">${economic.renda}</span></p>` : ''}
                    ${score.scoreCSBA ? `<p><strong>Score CSBA:</strong> <span class="card-value">${score.scoreCSBA} · ${score.scoreCSBAFaixaRisco || 'Risco'}</span></p>` : ''}
                    ${poderAquisitivo.faixaPoderAquisitivo ? `<p><strong>Faixa:</strong> <span class="card-value">${poderAquisitivo.faixaPoderAquisitivo}</span></p>` : ''}
                    ${mosaic.descricaoMosaic ? `
                        <div class="info-callout">
                            <p><strong>Mosaic:</strong> ${mosaic.descricaoMosaic}</p>
                            <p class="text-muted">Classe: ${mosaic.classeMosaic || 'N/A'} · Código: ${mosaic.codigoMosaic || 'N/A'}</p>
                            ${mosaic.descricaoMosaicNovo ? `<p class="text-muted">Novo Mosaic: ${mosaic.descricaoMosaicNovo} (${mosaic.classeMosaicNovo || 'N/A'})</p>` : ''}
                        </div>
                    ` : ''}
                </div>
            </div>
        `);
    }

    if (Object.keys(documentoRG).length || tituloEleitor.tituloEleitorNumero || cnsList.length || Object.keys(identidade).length) {
        const cnsHtml = cnsList.slice(0, 3).map(cns => `
            <div class="list-item">
                <div class="list-title">${cns.numeroCNS || 'Não informado'}</div>
                <div class="list-subtitle">Tipo: ${cns.tipoCartao || 'N/A'} ${cns.dataAtribuicao ? '· Emitido em ' + formatDateValue(cns.dataAtribuicao) : ''}</div>
            </div>
        `).join('');
        cards.push(`
            <div class="card">
                <div class="card-header">
                    <i class="fas fa-file-alt"></i>
                    <h3>Documentos</h3>
                </div>
                <div class="card-body">
                    ${Object.keys(documentoRG).length ? `
                        <div class="list-item">
                            <div class="list-title">RG ${getSafeValue(documentoRG, 'rgNumero')}</div>
                            <div class="list-subtitle">${getSafeValue(documentoRG, 'orgaoEmissor')} · ${getSafeValue(documentoRG, 'ufEmissao')}</div>
                            <p class="text-muted">Emissão: ${formatDateValue(getSafeValue(documentoRG, 'dataEmissao'))}</p>
                        </div>
                    ` : ''}
                    ${tituloEleitor.tituloEleitorNumero ? `
                        <div class="list-item">
                            <div class="list-title">Título de eleitor ${tituloEleitor.tituloEleitorNumero}</div>
                            <div class="list-subtitle">Zona ${tituloEleitor.zonaTitulo || 'N/A'} · Seção ${tituloEleitor.secaoTitulo || 'N/A'}</div>
                        </div>
                    ` : ''}
                    ${Object.keys(identidade).length ? `
                        <div class="list-item">
                            <div class="list-title">Identidade ${getSafeValue(identidade, 'numeroIdentidade')}</div>
                            <div class="list-subtitle">${getSafeValue(identidade, 'OrgaoEmissor.nomeOrgaoEmissor')} · ${getSafeValue(identidade, 'siglaUF')}</div>
                            <p class="text-muted">Expedição: ${formatDateValue(getSafeValue(identidade, 'dataExpedicao'))}</p>
                        </div>
                    ` : ''}
                    ${cnsHtml}
                    ${cnsList.length > 3 ? `<p class="text-muted list-group-more">+${cnsList.length - 3} cartões CNS adicionais na aba JSON</p>` : ''}
                </div>
            </div>
        `);
    }

    if (addresses.length > 0) {
        const addressesHtml = addresses.map(end => `
            <div class="list-item">
                <div class="list-title">${end.logradouro || 'Logradouro não informado'} ${end.logradouroNumero || ''}</div>
                <div class="list-subtitle">${end.bairro || 'Bairro não informado'} · ${end.cidade || 'Cidade'} / ${end.uf || '--'}</div>
                <p class="text-muted">CEP: ${end.cep || 'N/A'}${end.complemento ? ' · ' + end.complemento : ''}</p>
            </div>
        `).join('');
        cards.push(`
            <div class="card">
                <div class="card-header">
                    <i class="fas fa-map-marker-alt"></i>
                    <h3>Endereços (${addresses.length})</h3>
                </div>
                <div class="card-body list-group">
                    ${addressesHtml}
                </div>
            </div>
        `);
    }

    if (telefones.length > 0) {
        const telefonesHtml = telefones.map(tel => `
            <div class="list-item">
                <div class="list-title">${tel.telefone || 'Telefone não informado'}</div>
                <div class="list-subtitle">${tel.tipo || 'Tipo não informado'}${tel.operadora ? ' · ' + tel.operadora : ''}</div>
                <div class="list-tags">
                    ${tel.status ? `<span class="chip chip-outline">${formatLabel(String(tel.status))}</span>` : ''}
                    ${tel.whatsapp ? `<span class="chip chip-success">WhatsApp</span>` : ''}
                </div>
            </div>
        `).join('');
        cards.push(`
            <div class="card">
                <div class="card-header">
                    <i class="fas fa-phone"></i>
                    <h3>Telefones (${telefones.length})</h3>
                </div>
                <div class="card-body list-group">
                    ${telefonesHtml}
                </div>
            </div>
        `);
    }

    if (emails.length > 0) {
        const emailsHtml = emails.map(email => `<span class="chip chip-outline">${email}</span>`).join('');
        cards.push(`
            <div class="card">
                <div class="card-header">
                    <i class="fas fa-envelope"></i>
                    <h3>E-mails (${emails.length})</h3>
                </div>
                <div class="card-body chip-group">
                    ${emailsHtml}
                </div>
            </div>
        `);
    }

    if (empresas.length > 0) {
        const empresasHtml = empresas.map(emp => `
            <div class="list-item">
                <div class="list-title">${emp.tipoRelacao || 'Relação'}${emp.relacao ? ' · ' + emp.relacao : ''}</div>
                <div class="list-subtitle">CNPJ ${emp.cnpj || 'N/A'}</div>
                <p class="text-muted">Admissão: ${emp.admissao || 'N/A'}${emp.demissao && emp.demissao !== '31/12/9999' ? ' · Demissão: ' + emp.demissao : ''}</p>
            </div>
        `).join('');
        cards.push(`
            <div class="card">
                <div class="card-header">
                    <i class="fas fa-building"></i>
                    <h3>Vínculos Empresariais (${empresas.length})</h3>
                </div>
                <div class="card-body list-group">
                    ${empresasHtml}
                </div>
            </div>
        `);
    }

    if (beneficios.length > 0 || impostos.length > 0) {
        const beneficiosHtml = beneficios.map(ben => `
            <div class="list-item">
                <div class="list-title">${ben.beneficio || formatLabel(ben.tipo)}</div>
                <div class="list-subtitle">Parcelas: ${ben.totalParcelasRecebidas || 0} · Total: ${ben.totalRecebido || 'R$ 0'}</div>
            </div>
        `).join('');
        const impostosHtml = impostos.map(imp => `
            <div class="list-item">
                <div class="list-title">IRPF ${imp.ano || 'N/A'}</div>
                <div class="list-subtitle">${imp.status || 'Status não informado'}</div>
            </div>
        `).join('');
        cards.push(`
            <div class="card">
                <div class="card-header">
                    <i class="fas fa-hand-holding-dollar"></i>
                    <h3>Benefícios &amp; Impostos</h3>
                </div>
                <div class="card-body list-group">
                    ${beneficiosHtml}${impostosHtml}
                </div>
            </div>
        `);
    }

    if (parentes.length > 0) {
        const parentesHtml = parentes.slice(0, 8).map(par => `
            <div class="list-item">
                <div class="list-title">${par.nomeParente || 'Nome não informado'}</div>
                <div class="list-subtitle">${par.grauParentesco || 'Grau não informado'}${par.cpfParente ? ' · CPF ' + par.cpfParente : ''}</div>
            </div>
        `).join('');
        cards.push(`
            <div class="card">
                <div class="card-header">
                    <i class="fas fa-users"></i>
                    <h3>Parentes (${parentes.length})</h3>
                </div>
                <div class="card-body list-group">
                    ${parentesHtml}
                    ${parentes.length > 8 ? `<p class="text-muted list-group-more">+${parentes.length - 8} parentes na aba JSON</p>` : ''}
                </div>
            </div>
        `);
    }

    if (vacinas.length > 0) {
        const vacinasHtml = vacinas.slice(0, 5).map(vac => `
            <div class="timeline-item">
                <div class="timeline-header">
                    <span class="badge badge-primary">${formatDateValue(vac.VacinaDataAplicacao || vac.Timestamp)}</span>
                    <span class="chip chip-outline">${vac.VacinaDescricaoDose || 'Dose'}</span>
                </div>
                <p class="timeline-title">${vac.VacinaNome || 'Imunização'}</p>
                <p class="text-muted">Aplicado em ${vac.EstabelecimentoMunicipioNome || 'N/A'} · Lote ${vac.VacinaLote || 'N/A'}</p>
            </div>
        `).join('');
        cards.push(`
            <div class="card">
                <div class="card-header">
                    <i class="fas fa-syringe"></i>
                    <h3>Histórico de Vacinação</h3>
                </div>
                <div class="card-body timeline">
                    ${vacinasHtml}
                    ${vacinas.length > 5 ? `<p class="text-muted timeline-more">+${vacinas.length - 5} registros na aba JSON</p>` : ''}
                </div>
            </div>
        `);
    }

    const consumoEntries = Object.entries(consumo).filter(([key, value]) => {
        if (typeof value === 'boolean') return value === true;
        if (typeof value === 'string') {
            const normalized = value.trim().toLowerCase();
            if (!normalized || normalized === 'false' || normalized === 'não' || normalized === 'nao') return false;
            return normalized.includes('%') || normalized.includes('probabilidade') || normalized === 'sim';
        }
        if (typeof value === 'number') return value > 0;
        return false;
    }).slice(0, 24);
    if (consumoEntries.length > 0) {
        const consumoHtml = consumoEntries.map(([key, value]) => `
            <span class="chip">${formatLabel(key)}: ${typeof value === 'boolean' ? (value ? 'Sim' : 'Não') : value}</span>
        `).join('');
        cards.push(`
            <div class="card">
                <div class="card-header">
                    <i class="fas fa-shopping-bag"></i>
                    <h3>Perfil de Consumo</h3>
                </div>
                <div class="card-body chip-group">
                    ${consumoHtml}
                </div>
            </div>
        `);
    }

    if (vizinhos.length > 0) {
        const vizinhosHtml = vizinhos.slice(0, 6).map(viz => `
            <div class="list-item">
                <div class="list-title">${viz.nome || 'Nome não informado'}</div>
                <div class="list-subtitle">CPF ${viz.cpf || 'N/A'}${viz.idade ? ' · ' + viz.idade + ' anos' : ''}</div>
                <p class="text-muted">${viz.dataNascimento || ''}${viz.nomeMae ? ' · Mãe: ' + viz.nomeMae : ''}</p>
            </div>
        `).join('');
        cards.push(`
            <div class="card">
                <div class="card-header">
                    <i class="fas fa-people-group"></i>
                    <h3>Vizinhos (${vizinhos.length})</h3>
                </div>
                <div class="card-body list-group">
                    ${vizinhosHtml}
                    ${vizinhos.length > 6 ? `<p class="text-muted list-group-more">+${vizinhos.length - 6} vizinhos na aba JSON</p>` : ''}
                </div>
            </div>
        `);
    }

    return cards.join('');
}

// ========================================
// CNPJ CARDS GENERATION
// ========================================

function generateCNPJCards(apiData, queryValue = '') {
    const data = apiData || {};
    const company = data.company || {};
    const address = data.address || {};
    const phones = Array.isArray(data.phones) ? data.phones : [];
    const emails = Array.isArray(data.emails) ? data.emails : [];
    const sideActivities = Array.isArray(data.sideActivities) ? data.sideActivities : [];
    const members = Array.isArray(company.members) ? company.members : [];
    const mainActivity = data.mainActivity || {};
    const status = data.status || {};
    const maskedCnpj = queryValue ? applyMask(queryValue, 'cnpj') : (data.taxId || company.taxId || '');
    const cnpjDisplay = maskedCnpj || data.taxId || 'Não informado';
    const updatedDisplay = formatDateValue(data.updated);
    const foundedDisplay = formatDateValue(data.founded);
    const statusDateDisplay = formatDateValue(data.statusDate);
    const equityValue = typeof company.equity === 'number'
        ? company.equity.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })
        : (company.equity || 'N/A');
    const natureText = (company.nature && (company.nature.text || company.nature.id)) || 'Não informado';
    const sizeText = (company.size && (company.size.text || company.size.acronym)) || 'Não informado';
    const statusBadge = (status.text || '').toLowerCase() === 'ativa' ? 'success' : 'warning';
    const cards = [];

    const phonesHtml = phones.map(phone => {
        const phoneType = phone.type ? String(phone.type).toLowerCase() : 'telefone';
        const area = phone.area ? `(${phone.area}) ` : '';
        const number = phone.number || 'Número não informado';
        return `
            <div class="list-item">
                <div class="list-title">${area}${number}</div>
                <div class="list-subtitle">${formatLabel(phoneType)}</div>
            </div>
        `;
    }).join('');

    const emailsHtml = emails.map(email => `<span class="chip chip-outline">${email}</span>`).join('');

    const sideActivitiesHtml = sideActivities.slice(0, 8).map(activity => `
        <div class="list-item">
            <div class="list-title">${activity.id || 'CNAE'}</div>
            <div class="list-subtitle">${activity.text || 'Descrição não informada'}</div>
        </div>
    `).join('');

    const membersHtml = members.slice(0, 8).map(member => {
        const person = member.person || {};
        const role = member.role || {};
        const agent = member.agent || {};
        const agentPerson = agent.person || {};
        return `
            <div class="list-item">
                <div class="list-title">${person.name || 'Nome não informado'}</div>
                <div class="list-subtitle">${role.text || 'Função não informada'}${person.age ? ' · ' + person.age : ''}</div>
                <p class="text-muted">Desde ${formatDateValue(member.since)}${person.taxId ? ' · Doc: ' + person.taxId : ''}</p>
                ${agentPerson.name ? `<p class="text-muted">Representante: ${agentPerson.name}</p>` : ''}
            </div>
        `;
    }).join('');

    cards.push(`
        <div class="card card-summary">
            <div class="card-header">
                <i class="fas fa-building"></i>
                <h3>Resumo da Consulta</h3>
            </div>
            <div class="card-body">
                <div class="summary-grid">
                    <div class="summary-item">
                        <p class="summary-label">CNPJ consultado</p>
                        <span class="badge badge-primary badge-pill">${cnpjDisplay}</span>
                    </div>
                    <div class="summary-item">
                        <p class="summary-label">Situação</p>
                        <span class="badge badge-${statusBadge}">${status.text || 'Não informado'}</span>
                    </div>
                    <div class="summary-item">
                        <p class="summary-label">Atualização</p>
                        <span class="card-value">${updatedDisplay}</span>
                    </div>
                    <div class="summary-item">
                        <p class="summary-label">Tipo de unidade</p>
                        <span class="badge badge-${data.head ? 'success' : 'secondary'}">${data.head ? 'Matriz' : 'Filial'}</span>
                    </div>
                </div>
            </div>
        </div>
    `);

    cards.push(`
        <div class="card">
            <div class="card-header">
                <i class="fas fa-industry"></i>
                <h3>Dados Corporativos</h3>
            </div>
            <div class="card-body">
                <p><strong>Razão social:</strong> <span class="card-value">${company.name || 'Não informado'}</span></p>
                <p><strong>Natureza jurídica:</strong> <span class="card-value">${natureText}</span></p>
                <p><strong>Porte:</strong> <span class="card-value">${sizeText}</span></p>
                <p><strong>Capital social:</strong> <span class="card-value">${equityValue}</span></p>
                ${data.alias ? `<p><strong>Nome fantasia:</strong> <span class="card-value">${data.alias}</span></p>` : ''}
            </div>
        </div>
    `);

    if (mainActivity.text || sideActivities.length > 0) {
        cards.push(`
            <div class="card">
                <div class="card-header">
                    <i class="fas fa-diagram-project"></i>
                    <h3>Atividades Econômicas</h3>
                </div>
                <div class="card-body">
                    ${mainActivity.text ? `
                        <div class="info-callout">
                            <p><strong>Principal:</strong> ${mainActivity.text}</p>
                            ${mainActivity.id ? `<p class="text-muted">CNAE ${mainActivity.id}</p>` : ''}
                        </div>
                    ` : '<p>Atividade principal não informada.</p>'}
                    ${sideActivities.length > 0 ? `
                        <h4 class="section-subtitle">Secundárias</h4>
                        <div class="list-group">
                            ${sideActivitiesHtml}
                        </div>
                        ${sideActivities.length > 8 ? `<p class="text-muted list-group-more">+${sideActivities.length - 8} atividades adicionais na aba JSON</p>` : ''}
                    ` : ''}
                </div>
            </div>
        `);
    }

    cards.push(`
        <div class="card">
            <div class="card-header">
                <i class="fas fa-map-location-dot"></i>
                <h3>Endereço</h3>
            </div>
            <div class="card-body">
                <p><strong>Logradouro:</strong> <span class="card-value">${address.street || 'Não informado'}</span>${address.number ? ', ' + address.number : ''}</p>
                ${address.details ? `<p><strong>Complemento:</strong> <span class="card-value">${address.details}</span></p>` : ''}
                <p><strong>Bairro:</strong> <span class="card-value">${address.district || 'Não informado'}</span></p>
                <p><strong>Cidade:</strong> <span class="card-value">${address.city || 'Não informado'} / ${address.state || '--'}</span></p>
                <p><strong>CEP:</strong> <span class="card-value">${address.zip || 'N/A'}</span></p>
                ${address.country && address.country.name ? `<p><strong>País:</strong> <span class="card-value">${address.country.name}</span></p>` : ''}
            </div>
        </div>
    `);

    if (phones.length > 0 || emails.length > 0) {
        cards.push(`
            <div class="card">
                <div class="card-header">
                    <i class="fas fa-headset"></i>
                    <h3>Contato</h3>
                </div>
                <div class="card-body">
                    ${phones.length > 0 ? `
                        <h4 class="section-subtitle">Telefones</h4>
                        <div class="list-group">
                            ${phonesHtml}
                        </div>
                    ` : ''}
                    ${emails.length > 0 ? `
                        <h4 class="section-subtitle">E-mails</h4>
                        <div class="chip-group">
                            ${emailsHtml}
                        </div>
                    ` : ''}
                </div>
            </div>
        `);
    }

    if (members.length > 0) {
        cards.push(`
            <div class="card">
                <div class="card-header">
                    <i class="fas fa-users"></i>
                    <h3>Estrutura societária (${members.length})</h3>
                </div>
                <div class="card-body list-group">
                    ${membersHtml}
                    ${members.length > 8 ? `<p class="text-muted list-group-more">+${members.length - 8} integrantes na aba JSON</p>` : ''}
                </div>
            </div>
        `);
    }

    if (foundedDisplay !== 'N/A' || statusDateDisplay !== 'N/A') {
        cards.push(`
            <div class="card">
                <div class="card-header">
                    <i class="fas fa-circle-info"></i>
                    <h3>Informações Complementares</h3>
                </div>
                <div class="card-body">
                    ${foundedDisplay !== 'N/A' ? `<p><strong>Fundação:</strong> <span class="card-value">${foundedDisplay}</span></p>` : ''}
                    ${statusDateDisplay !== 'N/A' ? `<p><strong>Data da situação cadastral:</strong> <span class="card-value">${statusDateDisplay}</span></p>` : ''}
                    ${status.id ? `<p><strong>Código da situação:</strong> <span class="card-value">${status.id}</span></p>` : ''}
                </div>
            </div>
        `);
    }

    return cards.join('');
}

// ========================================
// TELEFONE CARDS GENERATION
// ========================================

function generateTelefoneCards(apiData, queryValue = '') {
    const results = processApiList(apiData);
    const primary = processApiResponse(apiData);
    const totalResults = apiData.total || results.length || 0;
    const maskedPhone = queryValue ? applyMask(queryValue, 'telefone') : '';
    const uniqueNames = Array.from(new Set(results.map(item => item && item.nome).filter(Boolean)));
    const namesPreview = uniqueNames.slice(0, 2).join(', ');
    const extraNames = uniqueNames.length > 2 ? ` +${uniqueNames.length - 2}` : '';
    const namesDisplay = uniqueNames.length ? `${namesPreview}${extraNames}` : 'Não identificado';
    const operator = primary && (primary.operadora || primary.operadoraAtual || primary.operadora_anatel || '');
    const statusRaw = primary && primary.status ? String(primary.status).toLowerCase() : '';
    const status = statusRaw ? formatLabel(statusRaw) : '';
    const statusBadgeClass = statusRaw && (statusRaw.includes('ativo') || statusRaw.includes('regular') || statusRaw.includes('ok') || statusRaw.includes('liberado')) ? 'success' : 'warning';
    const cards = [];

    const collectAddresses = (entry) => {
        if (!entry || !entry.endereco) return [];
        const raw = entry.endereco;
        if (Array.isArray(raw)) return raw;
        return [raw];
    };

    const formatAddressLine = (addr) => {
        if (!addr) return '';
        const parts = [];
        if (addr.logradouro) {
            const numero = addr.logradouroNumero || addr.numero;
            parts.push(`${addr.logradouro}${numero ? ', ' + numero : ''}`);
        }
        if (addr.bairro) parts.push(addr.bairro);
        const cidadeUf = [addr.cidade, addr.uf].filter(Boolean).join(' / ');
        if (cidadeUf) parts.push(cidadeUf);
        if (addr.cep) parts.push(`CEP ${addr.cep}`);
        return parts.join(' · ');
    };

    const allAddresses = results.flatMap(collectAddresses).filter(addr => addr && (addr.logradouro || addr.cidade || addr.bairro));

    cards.push(`
        <div class="card card-summary">
            <div class="card-header">
                <i class="fas fa-phone-volume"></i>
                <h3>Resumo da Consulta</h3>
            </div>
            <div class="card-body">
                <div class="summary-grid">
                    ${maskedPhone ? `
                    <div class="summary-item">
                        <p class="summary-label">Telefone consultado</p>
                        <span class="badge badge-primary badge-pill">${maskedPhone}</span>
                    </div>
                    ` : ''}
                    <div class="summary-item">
                        <p class="summary-label">Total de registros</p>
                        <span class="badge badge-info">${totalResults}</span>
                    </div>
                    <div class="summary-item">
                        <p class="summary-label">Possíveis titulares</p>
                        <span class="card-value">${namesDisplay}</span>
                    </div>
                    ${operator ? `
                    <div class="summary-item">
                        <p class="summary-label">Operadora</p>
                        <span class="badge badge-secondary">${operator}</span>
                    </div>
                    ` : ''}
                    ${status ? `
                    <div class="summary-item">
                        <p class="summary-label">Status</p>
                        <span class="badge badge-${statusBadgeClass}">${status}</span>
                    </div>
                    ` : ''}
                </div>
            </div>
        </div>
    `);

    if (primary && (primary.nome || primary.cpf_cnpj || primary.nomeMae || primary.dataNascimento)) {
        cards.push(`
            <div class="card">
                <div class="card-header">
                    <i class="fas fa-user"></i>
                    <h3>Possível titular</h3>
                </div>
                <div class="card-body">
                    ${primary.nome ? `<p><strong>Nome:</strong> <span class="card-value">${primary.nome}</span></p>` : ''}
                    ${primary.cpf_cnpj ? `<p><strong>CPF:</strong> <span class="card-value">${primary.cpf_cnpj}</span></p>` : ''}
                    ${primary.dataNascimento ? `<p><strong>Data de nascimento:</strong> <span class="card-value">${primary.dataNascimento}</span></p>` : ''}
                    ${primary.nomeMae ? `<p><strong>Mãe:</strong> <span class="card-value">${primary.nomeMae}</span></p>` : ''}
                </div>
            </div>
        `);
    }

    if (results.length > 0) {
        const resultsHtml = results.map((item, index) => {
            if (!item) return '';
            const label = item.nome || `Registro ${index + 1}`;
            const cpf = item.cpf_cnpj ? `<span class="badge badge-secondary">${item.cpf_cnpj}</span>` : '';
            const addressLine = formatAddressLine(collectAddresses(item)[0]);
            const tags = [];
            if (item.status) {
                tags.push(`<span class="chip chip-outline">${formatLabel(String(item.status).toLowerCase())}</span>`);
            }
            if (item.operadora) {
                tags.push(`<span class="chip chip-outline">${item.operadora}</span>`);
            }
            if (item.tipo) {
                tags.push(`<span class="chip chip-outline">${formatLabel(String(item.tipo).toLowerCase())}</span>`);
            }
            return `
                <div class="list-item">
                    <div class="list-title">${label} ${cpf}</div>
                    ${addressLine ? `<p class="text-muted">${addressLine}</p>` : ''}
                    ${tags.length ? `<div class="list-tags">${tags.join('')}</div>` : ''}
                </div>
            `;
        }).join('');

        cards.push(`
            <div class="card">
                <div class="card-header">
                    <i class="fas fa-list-ul"></i>
                    <h3>Ocorrências (${results.length})</h3>
                </div>
                <div class="card-body list-group">
                    ${resultsHtml}
                </div>
            </div>
        `);
    }

    if (allAddresses.length > 0) {
        const addressesHtml = allAddresses.slice(0, 6).map(addr => `
            <div class="list-item">
                <div class="list-title">${formatAddressLine(addr) || 'Endereço não informado'}</div>
            </div>
        `).join('');

        cards.push(`
            <div class="card">
                <div class="card-header">
                    <i class="fas fa-map-signs"></i>
                    <h3>Localizações (${allAddresses.length})</h3>
                </div>
                <div class="card-body list-group">
                    ${addressesHtml}
                    ${allAddresses.length > 6 ? `<p class="text-muted list-group-more">+${allAddresses.length - 6} endereços na aba JSON</p>` : ''}
                </div>
            </div>
        `);
    }

    if (results.length === 0) {
        cards.push(`
            <div class="card">
                <div class="card-header">
                    <i class="fas fa-circle-check"></i>
                    <h3>Consulta concluída</h3>
                </div>
                <div class="card-body">
                    <p class="text-muted" style="text-align: center;">Nenhum detalhe adicional retornado. Confira a aba JSON para os dados completos.</p>
                </div>
            </div>
        `);
    }

    return cards.join('');
}

// === INITIALIZE ===
document.addEventListener('DOMContentLoaded', () => {
    // Setup input mask
    setupInputMask();
    
    // Setup form submission
    const searchForm = document.getElementById('searchForm');
    if (searchForm) {
        searchForm.addEventListener('submit', performSearch);
    }
    
    // Setup tab buttons
    const tabButtons = document.querySelectorAll('.tab-btn');
    tabButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            switchTab(btn.dataset.tab);
        });
    });

    setupNavigation();
    bindHistoryActions();
    setActivePage('consulta');
    fetchHistory(true);
    
    console.log('Dashboard initialized');
});
