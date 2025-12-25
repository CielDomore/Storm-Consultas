#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
StormConsultas - Sistema Profissional de Consultas
Versão 2.0 - Edição Comercial

Sistema moderno e profissional para consultas de CPF, CNPJ e Telefone
com interface elegante, animações suaves e tratamento robusto de dados.

Autor: Storm Team
Licença: Comercial
"""

import sys
import json
from pathlib import Path

from PyQt6 import QtCore, QtWidgets, QtGui
from PyQt6.QtCore import Qt

# Adiciona src ao path
sys.path.insert(0, str(Path(__file__).parent))

from src.config import APP_NAME, APP_ORG, APP_VERSION, DEFAULT_API_BASE
from src.core.api_client import APIClient, APIResult
from src.ui.theme import apply_dark_theme
from src.ui.notifications import ToastManager
from src.ui.loading import LoadingOverlay
from src.ui.animations import FadeWidget, SmoothScrollArea
from src.ui.components import Badge, Card, InfoRow, MetricCard, DataTable
from src.utils.logger import app_logger
from src.utils.validators import (
    validate_cpf, validate_cnpj, validate_phone,
    mask_cpf, mask_cnpj, mask_phone, unmask
)
from src.utils.formatters import (
    format_date_br, calculate_age, format_currency,
    format_json_pretty, safe_str, safe_int
)


class QueryWorker(QtCore.QObject):
    """Worker para executar consultas em thread separada"""
    
    finished = QtCore.pyqtSignal(APIResult)
    error = QtCore.pyqtSignal(str)
    
    def __init__(self, client: APIClient, module: str, query: str, legal_basis: bool):
        super().__init__()
        self.client = client
        self.module = module
        self.query = query
        self.legal_basis = legal_basis
    
    @QtCore.pyqtSlot()
    def run(self):
        """Executa consulta"""
        try:
            app_logger.info(f"Iniciando consulta: module={self.module}, query={self.query[:8]}...")
            result = self.client.query(self.module, self.query, self.legal_basis)
            self.finished.emit(result)
        except Exception as e:
            app_logger.exception("Erro ao executar consulta")
            self.error.emit(str(e))


class SettingsDialog(QtWidgets.QDialog):
    """Diálogo de configurações"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setWindowTitle(f"{APP_NAME} - Configurações")
        self.setModal(True)
        self.setFixedSize(550, 280)
        
        self._setup_ui()
        self._load_settings()
    
    def _setup_ui(self):
        """Configura interface"""
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # Título
        title = QtWidgets.QLabel("⚙️ Configurações da API")
        title.setProperty("class", "title")
        layout.addWidget(title)
        
        # Form
        form = QtWidgets.QFormLayout()
        form.setSpacing(16)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        
        # Base URL
        self.base_edit = QtWidgets.QLineEdit()
        self.base_edit.setPlaceholderText("https://api.example.com/endpoint")
        form.addRow("🌐 Base URL:", self.base_edit)
        
        # Token
        self.token_edit = QtWidgets.QLineEdit()
        self.token_edit.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password)
        self.token_edit.setPlaceholderText("Seu token de acesso")
        
        token_row = QtWidgets.QHBoxLayout()
        token_row.addWidget(self.token_edit)
        
        # Botão toggle visibilidade
        self.toggle_btn = QtWidgets.QPushButton("👁")
        self.toggle_btn.setFixedSize(40, 32)
        self.toggle_btn.setProperty("class", "secondary")
        self.toggle_btn.setToolTip("Mostrar/Ocultar token")
        self.toggle_btn.clicked.connect(self._toggle_token_visibility)
        token_row.addWidget(self.toggle_btn)
        
        form.addRow("🔑 Token:", token_row)
        
        layout.addLayout(form)
        
        # Info
        info = QtWidgets.QLabel(
            "💡 <b>Dica:</b> Suas configurações são armazenadas de forma segura localmente."
        )
        info.setProperty("class", "muted")
        info.setWordWrap(True)
        layout.addWidget(info)
        
        layout.addStretch()
        
        # Botões
        btn_layout = QtWidgets.QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = QtWidgets.QPushButton("Cancelar")
        cancel_btn.setProperty("class", "secondary")
        cancel_btn.setMinimumWidth(120)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        save_btn = QtWidgets.QPushButton("💾 Salvar")
        save_btn.setProperty("class", "primary")
        save_btn.setMinimumWidth(120)
        save_btn.clicked.connect(self.accept)
        btn_layout.addWidget(save_btn)
        
        layout.addLayout(btn_layout)
    
    def _toggle_token_visibility(self):
        """Alterna visibilidade do token"""
        if self.token_edit.echoMode() == QtWidgets.QLineEdit.EchoMode.Password:
            self.token_edit.setEchoMode(QtWidgets.QLineEdit.EchoMode.Normal)
            self.toggle_btn.setText("🙈")
        else:
            self.token_edit.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password)
            self.toggle_btn.setText("👁")
    
    def _load_settings(self):
        """Carrega configurações salvas"""
        settings = QtCore.QSettings(APP_ORG, APP_NAME)
        self.base_edit.setText(settings.value("base_url", DEFAULT_API_BASE))
        self.token_edit.setText(settings.value("token", ""))
    
    def get_settings(self) -> tuple[str, str]:
        """Retorna configurações (base_url, token)"""
        return self.base_edit.text().strip(), self.token_edit.text().strip()


class MainWindow(QtWidgets.QMainWindow):
    """Janela principal da aplicação"""
    
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle(f"{APP_NAME} {APP_VERSION} - Sistema Profissional de Consultas")
        self.resize(1200, 800)
        self.setMinimumSize(1000, 700)
        
        app_logger.info(f"Iniciando {APP_NAME} {APP_VERSION}")
        
        # Estado
        self.current_result: APIResult = None
        self.worker_thread: QtCore.QThread = None
        
        # API Client
        settings = QtCore.QSettings(APP_ORG, APP_NAME)
        base_url = settings.value("base_url", DEFAULT_API_BASE)
        token = settings.value("token", "")
        self.api_client = APIClient(base_url, token)
        
        # Setup UI
        self._setup_ui()
        self._setup_notifications()
        self._update_token_status()
        
        app_logger.info("Interface inicializada com sucesso")
    
    def _setup_ui(self):
        """Configura interface principal"""
        # Widget central
        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        
        main_layout = QtWidgets.QVBoxLayout(central)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(20)
        
        # Header
        header = self._create_header()
        main_layout.addWidget(header)
        
        # Search card
        search_card = self._create_search_card()
        main_layout.addWidget(search_card)
        
        # Results
        self.results_widget = self._create_results_widget()
        main_layout.addWidget(self.results_widget, 1)
        
        # Status bar
        self.status_bar = self.statusBar()
        self.status_bar.showMessage("✓ Sistema pronto")
        
        # Loading overlay
        self.loading = LoadingOverlay("🔍 Consultando dados...", self)
        self.loading.hide()
    
    def _create_header(self) -> QtWidgets.QWidget:
        """Cria header da aplicação"""
        header = QtWidgets.QFrame()
        header.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(16, 185, 129, 0.15), stop:1 rgba(5, 150, 105, 0.08));
                border: 2px solid rgba(16, 185, 129, 0.25);
                border-radius: 18px;
                padding: 20px;
            }
        """)
        
        layout = QtWidgets.QHBoxLayout(header)
        layout.setSpacing(20)
        
        # Coluna esquerda
        left_col = QtWidgets.QVBoxLayout()
        left_col.setSpacing(12)
        
        # Título
        title = QtWidgets.QLabel(f"🚀 {APP_NAME}")
        title.setStyleSheet("""
            font-size: 28px;
            font-weight: 900;
            color: #F6F7FF;
            background: transparent;
        """)
        left_col.addWidget(title)
        
        # Subtítulo
        subtitle = QtWidgets.QLabel(
            "Sistema profissional de enriquecimento de dados • "
            "CPF • CNPJ • Telefone"
        )
        subtitle.setProperty("class", "subtitle")
        subtitle.setStyleSheet("background: transparent;")
        left_col.addWidget(subtitle)
        
        # Features
        features = QtWidgets.QHBoxLayout()
        features.setSpacing(16)
        
        for icon, text in [
            ("✓", "Validação instantânea"),
            ("🔒", "100% Seguro"),
            ("⚡", "Resultados em segundos"),
        ]:
            feature_widget = QtWidgets.QWidget()
            feature_widget.setStyleSheet("background: transparent;")
            feature_layout = QtWidgets.QHBoxLayout(feature_widget)
            feature_layout.setContentsMargins(0, 0, 0, 0)
            feature_layout.setSpacing(6)
            
            icon_lbl = QtWidgets.QLabel(icon)
            icon_lbl.setStyleSheet("font-size: 14px; background: transparent;")
            feature_layout.addWidget(icon_lbl)
            
            text_lbl = QtWidgets.QLabel(text)
            text_lbl.setStyleSheet(
                "font-size: 12px; font-weight: 600; color: #A7F3D0; background: transparent;"
            )
            feature_layout.addWidget(text_lbl)
            
            features.addWidget(feature_widget)
        
        features.addStretch()
        left_col.addLayout(features)
        
        layout.addLayout(left_col, 1)
        
        # Coluna direita - Status e ações
        right_col = QtWidgets.QVBoxLayout()
        right_col.setSpacing(10)
        right_col.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        # Status do token
        self.token_status = Badge("Token: Não configurado", "error")
        right_col.addWidget(self.token_status, 0, Qt.AlignmentFlag.AlignRight)
        
        # Botões
        btn_row = QtWidgets.QHBoxLayout()
        btn_row.setSpacing(8)
        
        settings_btn = QtWidgets.QPushButton("⚙️ Configurações")
        settings_btn.setProperty("class", "secondary")
        settings_btn.setMinimumWidth(140)
        settings_btn.clicked.connect(self._open_settings)
        btn_row.addWidget(settings_btn)
        
        right_col.addLayout(btn_row)
        
        layout.addLayout(right_col)
        
        return header
    
    def _create_search_card(self) -> QtWidgets.QWidget:
        """Cria card de pesquisa"""
        card = Card("🔍 Realizar Consulta")
        
        # Módulo
        module_layout = QtWidgets.QHBoxLayout()
        module_layout.setSpacing(16)
        
        module_label = QtWidgets.QLabel("Tipo de consulta:")
        module_label.setProperty("class", "subtitle")
        module_layout.addWidget(module_label)
        
        self.cpf_radio = QtWidgets.QRadioButton("📄 CPF")
        self.cnpj_radio = QtWidgets.QRadioButton("🏢 CNPJ")
        self.phone_radio = QtWidgets.QRadioButton("📱 Telefone")
        self.cpf_radio.setChecked(True)
        
        for radio in (self.cpf_radio, self.cnpj_radio, self.phone_radio):
            radio.toggled.connect(self._on_module_changed)
            module_layout.addWidget(radio)
        
        module_layout.addStretch()
        card.add_layout(module_layout)
        
        # Input
        input_row = QtWidgets.QHBoxLayout()
        input_row.setSpacing(12)
        
        self.input_edit = QtWidgets.QLineEdit()
        self.input_edit.setPlaceholderText("000.000.000-00")
        self.input_edit.setClearButtonEnabled(True)
        self.input_edit.textChanged.connect(self._on_input_changed)
        self.input_edit.returnPressed.connect(self._on_query)
        input_row.addWidget(self.input_edit, 1)
        
        card.add_layout(input_row)
        
        # Base legal
        self.legal_checkbox = QtWidgets.QCheckBox(
            "✓ Declaro possuir base legal/autorização para esta consulta (LGPD)"
        )
        self.legal_checkbox.setStyleSheet("font-weight: 600; color: #F59E0B;")
        card.add_widget(self.legal_checkbox)
        
        # Botões
        btn_layout = QtWidgets.QHBoxLayout()
        btn_layout.addStretch()
        
        self.clear_btn = QtWidgets.QPushButton("🔄 Limpar")
        self.clear_btn.setProperty("class", "secondary")
        self.clear_btn.setMinimumWidth(120)
        self.clear_btn.clicked.connect(self._on_clear)
        btn_layout.addWidget(self.clear_btn)
        
        self.query_btn = QtWidgets.QPushButton("🚀 Consultar")
        self.query_btn.setProperty("class", "primary")
        self.query_btn.setMinimumWidth(160)
        self.query_btn.setDefault(True)
        self.query_btn.clicked.connect(self._on_query)
        btn_layout.addWidget(self.query_btn)
        
        card.add_layout(btn_layout)
        
        return card
    
    def _create_results_widget(self) -> QtWidgets.QWidget:
        """Cria widget de resultados"""
        container = FadeWidget()
        container.hide()
        
        layout = QtWidgets.QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        
        # Header de resultados
        results_header = QtWidgets.QHBoxLayout()
        
        self.results_title = QtWidgets.QLabel("📊 Resultados da Consulta")
        self.results_title.setProperty("class", "title")
        results_header.addWidget(self.results_title)
        
        results_header.addStretch()
        
        # Botões de ação
        export_btn = QtWidgets.QPushButton("💾 Exportar JSON")
        export_btn.setProperty("class", "secondary")
        export_btn.clicked.connect(self._export_json)
        results_header.addWidget(export_btn)
        
        copy_btn = QtWidgets.QPushButton("📋 Copiar JSON")
        copy_btn.setProperty("class", "secondary")
        copy_btn.clicked.connect(self._copy_json)
        results_header.addWidget(copy_btn)
        
        layout.addLayout(results_header)
        
        # Tabs
        self.tabs = QtWidgets.QTabWidget()
        
        # Tab 1: Painel organizado
        self.panel_scroll = SmoothScrollArea()
        self.panel_widget = QtWidgets.QWidget()
        self.panel_layout = QtWidgets.QVBoxLayout(self.panel_widget)
        self.panel_layout.setSpacing(16)
        self.panel_scroll.setWidget(self.panel_widget)
        
        # Tab 2: JSON formatado
        self.json_text = QtWidgets.QPlainTextEdit()
        self.json_text.setReadOnly(True)
        self.json_text.setFont(QtGui.QFont("Consolas", 10))
        
        # Tab 3: Visualização em árvore
        self.tree_widget = QtWidgets.QTreeWidget()
        self.tree_widget.setHeaderLabels(["Chave", "Valor"])
        self.tree_widget.setAlternatingRowColors(True)
        
        self.tabs.addTab(self.panel_scroll, "📊 Painel Organizado")
        self.tabs.addTab(self.json_text, "📝 JSON")
        self.tabs.addTab(self.tree_widget, "🌳 Árvore")
        
        layout.addWidget(self.tabs)
        
        return container
    
    def _setup_notifications(self):
        """Configura sistema de notificações"""
        self.toast_manager = ToastManager(self)
    
    def _update_token_status(self):
        """Atualiza status do token"""
        if self.api_client.token:
            self.token_status.setText("Token: ✓ Configurado")
            self.token_status.setStyleSheet("""
                QLabel {
                    background: #064E3B;
                    color: #A7F3D0;
                    border: 1px solid #065F46;
                    border-radius: 10px;
                    padding: 4px 12px;
                    font-size: 11px;
                    font-weight: 600;
                }
            """)
        else:
            self.token_status.setText("Token: ✕ Não configurado")
            self.token_status.setStyleSheet("""
                QLabel {
                    background: #7F1D1D;
                    color: #FCA5A5;
                    border: 1px solid #991B1B;
                    border-radius: 10px;
                    padding: 4px 12px;
                    font-size: 11px;
                    font-weight: 600;
                }
            """)
    
    def _get_current_module(self) -> str:
        """Retorna módulo selecionado"""
        if self.cpf_radio.isChecked():
            return "cpf"
        elif self.cnpj_radio.isChecked():
            return "cnpj"
        return "phone"
    
    def _on_module_changed(self):
        """Callback quando módulo muda"""
        module = self._get_current_module()
        
        if module == "cpf":
            self.input_edit.setPlaceholderText("000.000.000-00")
        elif module == "cnpj":
            self.input_edit.setPlaceholderText("00.000.000/0000-00")
        else:
            self.input_edit.setPlaceholderText("(00) 00000-0000")
        
        # Reapl ica máscara no texto atual
        if self.input_edit.text():
            self._on_input_changed(self.input_edit.text())
    
    def _on_input_changed(self, text: str):
        """Callback quando input muda - aplica máscara"""
        module = self._get_current_module()
        
        if module == "cpf":
            masked = mask_cpf(text)
        elif module == "cnpj":
            masked = mask_cnpj(text)
        else:
            masked = mask_phone(text)
        
        if masked != text:
            cursor_pos = self.input_edit.cursorPosition()
            self.input_edit.blockSignals(True)
            self.input_edit.setText(masked)
            self.input_edit.setCursorPosition(min(cursor_pos + 1, len(masked)))
            self.input_edit.blockSignals(False)
    
    def _validate_input(self) -> tuple[bool, str]:
        """Valida input atual"""
        module = self._get_current_module()
        value = self.input_edit.text()
        
        if not value.strip():
            return False, "Por favor, insira um valor para consultar"
        
        if module == "cpf":
            valid, error = validate_cpf(value)
        elif module == "cnpj":
            valid, error = validate_cnpj(value)
        else:
            valid, error = validate_phone(value)
        
        return valid, error or "Valor inválido"
    
    def _on_clear(self):
        """Limpa formulário e resultados"""
        self.input_edit.clear()
        self.legal_checkbox.setChecked(False)
        self.results_widget.hide()
        self.current_result = None
        
        self.toast_manager.show_info("Formulário limpo")
        app_logger.info("Formulário limpo pelo usuário")
    
    def _on_query(self):
        """Executa consulta"""
        # Validações
        valid, error_msg = self._validate_input()
        if not valid:
            self.toast_manager.show_error(error_msg)
            self.status_bar.showMessage(f"✕ {error_msg}", 5000)
            return
        
        if not self.legal_checkbox.isChecked():
            self.toast_manager.show_warning(
                "Você precisa declarar base legal antes de consultar"
            )
            return
        
        if not self.api_client.token:
            self.toast_manager.show_error("Token não configurado")
            self._open_settings()
            return
        
        # Prepara consulta
        module = self._get_current_module()
        value = unmask(self.input_edit.text())
        
        app_logger.info(f"Iniciando consulta: module={module}, value={value[:8]}...")
        
        # Desabilita botão
        self.query_btn.setEnabled(False)
        self.status_bar.showMessage("🔍 Consultando...")
        
        # Mostra loading
        self.loading.set_message(f"🔍 Consultando {module.upper()}...")
        self.loading.show_animated()
        
        # Cria worker thread
        self.worker_thread = QtCore.QThread()
        self.worker = QueryWorker(self.api_client, module, value, True)
        self.worker.moveToThread(self.worker_thread)
        
        # Conecta sinais
        self.worker_thread.started.connect(self.worker.run)
        self.worker.finished.connect(self._on_query_finished)
        self.worker.error.connect(self._on_query_error)
        self.worker.finished.connect(self.worker_thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.worker_thread.finished.connect(self.worker_thread.deleteLater)
        
        # Inicia thread
        self.worker_thread.start()
    
    @QtCore.pyqtSlot(APIResult)
    def _on_query_finished(self, result: APIResult):
        """Callback quando consulta termina"""
        # Esconde loading
        self.loading.hide_animated()
        
        # Reabilita botão
        self.query_btn.setEnabled(True)
        
        if not result.success:
            error_msg = result.error or "Erro desconhecido"
            self.toast_manager.show_error(f"Erro na consulta: {error_msg}")
            self.status_bar.showMessage(f"✕ Erro: {error_msg}", 5000)
            app_logger.error(f"Consulta falhou: {error_msg}")
            return
        
        # Sucesso!
        self.current_result = result
        
        # Mensagem de sucesso animada
        cache_txt = " (cache)" if result.cached else ""
        self.toast_manager.show_success(
            f"✓ Consulta {result.module.upper()} realizada com sucesso{cache_txt}! "
            f"Tempo: {result.response_time:.2f}s"
        )
        
        self.status_bar.showMessage(
            f"✓ Consulta concluída em {result.response_time:.2f}s{cache_txt}",
            5000
        )
        
        app_logger.info(
            f"Consulta bem-sucedida: module={result.module}, "
            f"cached={result.cached}, time={result.response_time:.2f}s"
        )
        
        # Exibe resultados
        self._display_results(result)
    
    @QtCore.pyqtSlot(str)
    def _on_query_error(self, error: str):
        """Callback quando há erro na consulta"""
        self.loading.hide_animated()
        self.query_btn.setEnabled(True)
        
        self.toast_manager.show_error(f"Erro: {error}")
        self.status_bar.showMessage(f"✕ Erro: {error}", 5000)
        app_logger.error(f"Erro na consulta: {error}")
    
    def _display_results(self, result: APIResult):
        """Exibe resultados da consulta"""
        # Limpa painel
        while self.panel_layout.count():
            item = self.panel_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Atualiza título
        self.results_title.setText(
            f"📊 Resultados da Consulta {result.module.upper()} - {result.query}"
        )
        
        # JSON formatado
        self.json_text.setPlainText(format_json_pretty(result.data))
        
        # Árvore
        self._populate_tree(result.data)
        
        # Painel organizado - delega para método específico
        if result.module == "cpf":
            self._display_cpf_panel(result.data)
        elif result.module == "cnpj":
            self._display_cnpj_panel(result.data)
        else:
            self._display_phone_panel(result.data)
        
        # Mostra resultados com animação
        self.results_widget.show()
        self.results_widget.slide_in_from_bottom()
        
        # Volta ao topo
        self.panel_scroll.smooth_scroll_to_top()
        
        # Foca na aba do painel
        self.tabs.setCurrentIndex(0)
    
    def _display_cpf_panel(self, data: dict):
        """Exibe painel organizado para CPF"""
        # Extrai dados principais
        basic = data.get("DadosBasicos", {}) or {}
        situacao = basic.get("situacaoCadastral", {}) or {}
        rg = data.get("registroGeral", {}) or {}
        enderecos = data.get("enderecos", []) or []
        telefones = data.get("telefones", []) or []
        emails = data.get("emails", []) or []
        empresas = data.get("empresas", []) or []
        beneficios = data.get("beneficios", []) or []
        parentes = data.get("parentes", []) or []
        
        # Card de Identificação
        id_card = Card("👤 Identificação Pessoal")
        
        nome = safe_str(basic.get("nome"))
        cpf = mask_cpf(basic.get("cpf", ""))
        nascimento = basic.get("dataNascimento", "")
        idade = calculate_age(nascimento)
        
        # Nome em destaque
        nome_label = QtWidgets.QLabel(f"<h2>{nome}</h2>")
        nome_label.setStyleSheet("color: #10B981; margin-bottom: 10px;")
        id_card.add_widget(nome_label)
        
        id_card.add_widget(InfoRow("📄", "CPF", cpf))
        id_card.add_widget(InfoRow("🎂", "Nascimento", format_date_br(nascimento)))
        if idade:
            id_card.add_widget(InfoRow("📅", "Idade", f"{idade} anos"))
        id_card.add_widget(InfoRow("⚥", "Sexo", safe_str(basic.get("sexo"))))
        id_card.add_widget(InfoRow("🎨", "Cor/Raça", safe_str(basic.get("cor"))))
        id_card.add_widget(InfoRow("👩", "Nome da Mãe", safe_str(basic.get("nomeMae"))))
        id_card.add_widget(InfoRow("�", "Nome do Pai", safe_str(basic.get("nomePai"))))
        
        # Situação cadastral
        if situacao:
            sit_desc = safe_str(situacao.get("descricaoSituacaoCadastral"))
            sit_data = format_date_br(situacao.get("dataSituacaoCadastral", ""))
            id_card.add_widget(InfoRow("🛡️", "Situação Cadastral", sit_desc))
            if sit_data != "—":
                id_card.add_widget(InfoRow("📅", "Data da Situação", sit_data))
        
        # CNS se disponível
        cns = safe_str(basic.get("cns"))
        if cns != "—":
            id_card.add_widget(InfoRow("�", "Cartão SUS (CNS)", cns))
        
        self.panel_layout.addWidget(id_card)
        
        # Card de RG
        if rg and any(rg.values()):
            rg_card = Card("🆔 Documento de Identidade (RG)")
            rg_card.add_widget(InfoRow("📋", "Número", safe_str(rg.get("rgNumero"))))
            rg_card.add_widget(InfoRow("🏛️", "Órgão Emissor", safe_str(rg.get("orgaoEmissor"))))
            rg_card.add_widget(InfoRow("🗺️", "UF Emissão", safe_str(rg.get("ufEmissao"))))
            rg_card.add_widget(InfoRow("📅", "Data Emissão", format_date_br(rg.get("dataEmissao", ""))))
            self.panel_layout.addWidget(rg_card)
        
        # Cards de Contato
        contact_row = QtWidgets.QHBoxLayout()
        contact_row.setSpacing(16)
        
        # Telefones
        if telefones:
            tel_card = Card(f"📱 Telefones ({len(telefones)})")
            for tel in telefones[:5]:  # Máximo 5
                tel_num = mask_phone(tel.get("telefone", ""))
                tel_tipo = safe_str(tel.get("tipo", ""))
                tel_op = safe_str(tel.get("operadora", ""))
                whats = " 💬 WhatsApp" if tel.get("whatsapp") else ""
                
                tel_label = QtWidgets.QLabel(f"📞 {tel_num}{whats}")
                tel_label.setStyleSheet("font-weight: 600; color: #F6F7FF; margin: 4px 0;")
                tel_card.add_widget(tel_label)
                
                if tel_tipo != "—" or tel_op != "—":
                    detail_label = QtWidgets.QLabel(f"   {tel_tipo} • {tel_op}")
                    detail_label.setProperty("class", "muted")
                    tel_card.add_widget(detail_label)
            
            if len(telefones) > 5:
                more_label = QtWidgets.QLabel(f"   ... e mais {len(telefones) - 5} telefone(s)")
                more_label.setProperty("class", "muted")
                tel_card.add_widget(more_label)
            
            contact_row.addWidget(tel_card)
        
        # Emails
        if emails:
            email_card = Card(f"📧 E-mails ({len(emails)})")
            for email in emails[:3]:  # Máximo 3
                email_addr = safe_str(email.get("email", ""))
                email_label = QtWidgets.QLabel(f"✉️ {email_addr}")
                email_label.setStyleSheet("font-weight: 500; color: #F6F7FF; margin: 4px 0;")
                email_card.add_widget(email_label)
            
            if len(emails) > 3:
                more_label = QtWidgets.QLabel(f"   ... e mais {len(emails) - 3} e-mail(s)")
                more_label.setProperty("class", "muted")
                email_card.add_widget(more_label)
            
            contact_row.addWidget(email_card)
        
        if telefones or emails:
            self.panel_layout.addLayout(contact_row)
        
        # Endereços
        if enderecos:
            end_card = Card(f"🏠 Endereços ({len(enderecos)})")
            
            for i, end in enumerate(enderecos[:3]):  # Máximo 3
                if i > 0:
                    divider = QtWidgets.QFrame()
                    divider.setFrameShape(QtWidgets.QFrame.Shape.HLine)
                    divider.setStyleSheet("background: rgba(255,255,255,0.1); margin: 8px 0;")
                    end_card.add_widget(divider)
                
                logradouro = safe_str(end.get("logradouro"))
                numero = safe_str(end.get("logradouroNumero"))
                complemento = safe_str(end.get("complemento"))
                bairro = safe_str(end.get("bairro"))
                cidade = safe_str(end.get("cidade"))
                uf = safe_str(end.get("uf"))
                cep = safe_str(end.get("cep"))
                
                addr_line = f"{logradouro}, {numero}" if numero != "—" else logradouro
                if complemento != "—":
                    addr_line += f" - {complemento}"
                
                addr_label = QtWidgets.QLabel(f"📍 {addr_line}")
                addr_label.setStyleSheet("font-weight: 600; color: #F6F7FF; margin: 4px 0;")
                addr_label.setWordWrap(True)
                end_card.add_widget(addr_label)
                
                if bairro != "—":
                    bairro_label = QtWidgets.QLabel(f"   Bairro: {bairro}")
                    bairro_label.setProperty("class", "muted")
                    end_card.add_widget(bairro_label)
                
                cidade_line = f"{cidade}/{uf}" if cidade != "—" and uf != "—" else (cidade if cidade != "—" else uf)
                if cidade_line != "—":
                    cidade_label = QtWidgets.QLabel(f"   {cidade_line} - CEP: {cep}")
                    cidade_label.setProperty("class", "muted")
                    end_card.add_widget(cidade_label)
            
            if len(enderecos) > 3:
                more_label = QtWidgets.QLabel(f"\n... e mais {len(enderecos) - 3} endereço(s)")
                more_label.setProperty("class", "muted")
                end_card.add_widget(more_label)
            
            self.panel_layout.addWidget(end_card)
        
        # Vínculos Empresariais
        if empresas:
            emp_card = Card(f"💼 Vínculos Profissionais ({len(empresas)})")
            
            for i, emp in enumerate(empresas[:5]):  # Máximo 5
                if i > 0:
                    divider = QtWidgets.QFrame()
                    divider.setFrameShape(QtWidgets.QFrame.Shape.HLine)
                    divider.setStyleSheet("background: rgba(255,255,255,0.1); margin: 8px 0;")
                    emp_card.add_widget(divider)
                
                cnpj = mask_cnpj(emp.get("cnpj", ""))
                razao = safe_str(emp.get("razaoSocial", ""))
                cargo = safe_str(emp.get("relacao", ""))
                admissao = format_date_br(emp.get("admissao", ""))
                demissao = format_date_br(emp.get("demissao", ""))
                
                cnpj_label = QtWidgets.QLabel(f"🏢 CNPJ: {cnpj}")
                cnpj_label.setStyleSheet("font-weight: 600; color: #10B981; margin: 4px 0;")
                emp_card.add_widget(cnpj_label)
                
                if razao != "—":
                    razao_label = QtWidgets.QLabel(f"   {razao}")
                    razao_label.setProperty("class", "subtitle")
                    emp_card.add_widget(razao_label)
                
                if cargo != "—":
                    cargo_label = QtWidgets.QLabel(f"   Cargo/Relação: {cargo}")
                    cargo_label.setProperty("class", "muted")
                    emp_card.add_widget(cargo_label)
                
                periodo = ""
                if admissao != "—":
                    periodo = f"Admissão: {admissao}"
                if demissao != "—":
                    periodo += f" • Término: {demissao}"
                elif admissao != "—":
                    periodo += " • Vínculo Ativo ✓"
                
                if periodo:
                    periodo_label = QtWidgets.QLabel(f"   {periodo}")
                    periodo_label.setProperty("class", "muted")
                    emp_card.add_widget(periodo_label)
            
            if len(empresas) > 5:
                more_label = QtWidgets.QLabel(f"\n... e mais {len(empresas) - 5} vínculo(s)")
                more_label.setProperty("class", "muted")
                emp_card.add_widget(more_label)
            
            self.panel_layout.addWidget(emp_card)
        
        # Benefícios
        if beneficios:
            ben_card = Card(f"🎯 Benefícios ({len(beneficios)})")
            
            for ben in beneficios[:5]:  # Máximo 5
                ben_nome = safe_str(ben.get("beneficio", ""))
                parcelas = safe_int(ben.get("totalParcelasRecebidas", 0))
                total = safe_str(ben.get("totalRecebido", ""))
                
                ben_label = QtWidgets.QLabel(f"💰 {ben_nome}")
                ben_label.setStyleSheet("font-weight: 600; color: #F59E0B; margin: 4px 0;")
                ben_card.add_widget(ben_label)
                
                detail = f"   {parcelas} parcela(s)"
                if total != "—":
                    detail += f" • Total: R$ {total}"
                
                detail_label = QtWidgets.QLabel(detail)
                detail_label.setProperty("class", "muted")
                ben_card.add_widget(detail_label)
            
            if len(beneficios) > 5:
                more_label = QtWidgets.QLabel(f"\n... e mais {len(beneficios) - 5} benefício(s)")
                more_label.setProperty("class", "muted")
                ben_card.add_widget(more_label)
            
            self.panel_layout.addWidget(ben_card)
        
        # Parentes
        if parentes:
            par_card = Card(f"👨‍👩‍👧‍👦 Rede Familiar ({len(parentes)})")
            
            for par in parentes[:5]:  # Máximo 5
                nome = safe_str(par.get("nomeParente", ""))
                grau = safe_str(par.get("grauParentesco", ""))
                cpf_par = mask_cpf(par.get("cpfParente", ""))
                
                par_label = QtWidgets.QLabel(f"👤 {nome}")
                par_label.setStyleSheet("font-weight: 600; color: #F6F7FF; margin: 4px 0;")
                par_card.add_widget(par_label)
                
                detail_label = QtWidgets.QLabel(f"   {grau} • CPF: {cpf_par}")
                detail_label.setProperty("class", "muted")
                par_card.add_widget(detail_label)
            
            if len(parentes) > 5:
                more_label = QtWidgets.QLabel(f"\n... e mais {len(parentes) - 5} parente(s)")
                more_label.setProperty("class", "muted")
                par_card.add_widget(more_label)
            
            self.panel_layout.addWidget(par_card)
        
        # Dados Econômicos e Score
        economicos = data.get("DadosEconomicos", {}) or {}
        score = economicos.get("score", {}) or {}
        mosaic = economicos.get("serasaMosaic", {}) or {}
        
        if score or mosaic or economicos.get("renda"):
            econ_card = Card("💰 Perfil Econômico")
            
            # Renda
            renda = safe_str(economicos.get("renda", ""))
            if renda != "—":
                econ_card.add_widget(InfoRow("💵", "Renda", f"R$ {renda}"))
            
            # Poder Aquisitivo
            poder = economicos.get("poderAquisitivo", {})
            if poder:
                poder_desc = safe_str(poder.get("poderAquisitivoDescricao", ""))
                faixa = safe_str(poder.get("faixaPoderAquisitivo", ""))
                if poder_desc != "—" and "Sem descrição" not in poder_desc:
                    econ_card.add_widget(InfoRow("📊", "Poder Aquisitivo", poder_desc))
                if faixa != "—" and "Sem descrição" not in faixa:
                    econ_card.add_widget(InfoRow("📈", "Faixa", faixa))
            
            # Score de Crédito
            if score:
                score_csb = safe_str(score.get("scoreCSB", ""))
                faixa_csb = safe_str(score.get("scoreCSBFaixaRisco", ""))
                score_csba = safe_str(score.get("scoreCSBA", ""))
                faixa_csba = safe_str(score.get("scoreCSBAFaixaRisco", ""))
                
                if score_csb != "—":
                    color = "#10B981" if "BAIXO" in faixa_csb else ("#F59E0B" if "MEDIO" in faixa_csb else "#EF4444")
                    score_label = QtWidgets.QLabel(f"📊 Score CSB: <b>{score_csb}</b> ({faixa_csb})")
                    score_label.setStyleSheet(f"color: {color}; font-size: 14px; margin: 4px 0;")
                    econ_card.add_widget(score_label)
                
                if score_csba != "—":
                    color = "#10B981" if "BAIXO" in faixa_csba else ("#F59E0B" if "MEDIO" in faixa_csba else "#EF4444")
                    score_label = QtWidgets.QLabel(f"📊 Score CSBA: <b>{score_csba}</b> ({faixa_csba})")
                    score_label.setStyleSheet(f"color: {color}; font-size: 14px; margin: 4px 0;")
                    econ_card.add_widget(score_label)
            
            # Serasa Mosaic
            if mosaic:
                mosaic_desc = safe_str(mosaic.get("descricaoMosaicNovo", mosaic.get("descricaoMosaic", "")))
                mosaic_classe = safe_str(mosaic.get("classeMosaicNovo", mosaic.get("classeMosaic", "")))
                
                if mosaic_desc != "—":
                    econ_card.add_widget(InfoRow("🎯", "Mosaic", mosaic_desc))
                if mosaic_classe != "—":
                    econ_card.add_widget(InfoRow("📋", "Classe", mosaic_classe))
            
            self.panel_layout.addWidget(econ_card)
        
        # Perfil de Consumo
        perfil = data.get("perfilConsumo", {}) or {}
        if perfil:
            perfil_card = Card("🛒 Perfil de Consumo")
            
            # Itens que a pessoa possui (True)
            possui_items = []
            for key, value in perfil.items():
                if value is True and not key.startswith("__"):
                    label = key.replace("_", " ").replace("possui ", "").title()
                    possui_items.append(label)
            
            if possui_items:
                possui_label = QtWidgets.QLabel("<b>✓ Possui:</b>")
                possui_label.setStyleSheet("color: #10B981; margin-top: 8px;")
                perfil_card.add_widget(possui_label)
                
                for item in possui_items[:8]:  # Máximo 8
                    item_label = QtWidgets.QLabel(f"   • {item}")
                    item_label.setProperty("class", "muted")
                    perfil_card.add_widget(item_label)
            
            # Probabilidades mais altas (>50%)
            prob_altas = []
            for key, value in perfil.items():
                if isinstance(value, str) and "probabilidade" in value:
                    try:
                        prob = int(value.split("%")[0])
                        if prob >= 50:
                            label = key.replace("_", " ").title()
                            prob_altas.append((label, prob))
                    except:
                        pass
            
            if prob_altas:
                prob_altas.sort(key=lambda x: x[1], reverse=True)
                prob_label = QtWidgets.QLabel("\n<b>📈 Alta Probabilidade:</b>")
                prob_label.setStyleSheet("color: #F59E0B; margin-top: 8px;")
                perfil_card.add_widget(prob_label)
                
                for item, prob in prob_altas[:5]:  # Top 5
                    prob_item = QtWidgets.QLabel(f"   • {item}: {prob}%")
                    prob_item.setProperty("class", "muted")
                    perfil_card.add_widget(prob_item)
            
            self.panel_layout.addWidget(perfil_card)
        
        # Vizinhos
        vizinhos = data.get("vizinhos", []) or []
        if vizinhos:
            viz_card = Card(f"🏘️ Vizinhos do Endereço ({len(vizinhos)})")
            
            for i, viz in enumerate(vizinhos[:5]):  # Máximo 5
                if i > 0:
                    divider = QtWidgets.QFrame()
                    divider.setFrameShape(QtWidgets.QFrame.Shape.HLine)
                    divider.setStyleSheet("background: rgba(255,255,255,0.1); margin: 8px 0;")
                    viz_card.add_widget(divider)
                
                nome = safe_str(viz.get("nome", ""))
                cpf_viz = mask_cpf(viz.get("cpf", ""))
                idade = safe_int(viz.get("idade", 0))
                sexo = safe_str(viz.get("sexo", ""))
                
                nome_label = QtWidgets.QLabel(f"👤 {nome}")
                nome_label.setStyleSheet("font-weight: 600; color: #F6F7FF; margin: 4px 0;")
                viz_card.add_widget(nome_label)
                
                info_line = f"   CPF: {cpf_viz}"
                if idade > 0:
                    info_line += f" • {idade} anos"
                if sexo != "—":
                    info_line += f" • {sexo}"
                
                info_label = QtWidgets.QLabel(info_line)
                info_label.setProperty("class", "muted")
                viz_card.add_widget(info_label)
            
            if len(vizinhos) > 5:
                more_label = QtWidgets.QLabel(f"\n... e mais {len(vizinhos) - 5} vizinho(s)")
                more_label.setProperty("class", "muted")
                viz_card.add_widget(more_label)
            
            self.panel_layout.addWidget(viz_card)
        
        # Vacinas (ImunoBiológicos)
        vacinas = data.get("imunoBiologicos", []) or []
        if vacinas:
            vac_card = Card(f"💉 Histórico de Vacinação ({len(vacinas)})")
            
            for i, vac in enumerate(vacinas[:5]):  # Máximo 5
                if i > 0:
                    divider = QtWidgets.QFrame()
                    divider.setFrameShape(QtWidgets.QFrame.Shape.HLine)
                    divider.setStyleSheet("background: rgba(255,255,255,0.1); margin: 8px 0;")
                    vac_card.add_widget(divider)
                
                vac_nome = safe_str(vac.get("VacinaNome", ""))
                vac_dose = safe_str(vac.get("VacinaDescricaoDose", ""))
                vac_data = vac.get("VacinaDataAplicacao", "")
                if vac_data:
                    try:
                        from datetime import datetime
                        vac_data = datetime.fromisoformat(vac_data.replace("Z", "")).strftime("%d/%m/%Y")
                    except:
                        vac_data = safe_str(vac_data)
                vac_lote = safe_str(vac.get("VacinaLote", ""))
                
                vac_label = QtWidgets.QLabel(f"💉 {vac_nome}")
                vac_label.setStyleSheet("font-weight: 600; color: #10B981; margin: 4px 0;")
                vac_label.setWordWrap(True)
                vac_card.add_widget(vac_label)
                
                if vac_dose != "—":
                    dose_label = QtWidgets.QLabel(f"   {vac_dose}")
                    dose_label.setProperty("class", "subtitle")
                    vac_card.add_widget(dose_label)
                
                info = f"   Data: {vac_data}"
                if vac_lote != "—":
                    info += f" • Lote: {vac_lote}"
                
                info_label = QtWidgets.QLabel(info)
                info_label.setProperty("class", "muted")
                vac_card.add_widget(info_label)
            
            if len(vacinas) > 5:
                more_label = QtWidgets.QLabel(f"\n... e mais {len(vacinas) - 5} vacina(s)")
                more_label.setProperty("class", "muted")
                vac_card.add_widget(more_label)
            
            self.panel_layout.addWidget(vac_card)
        
        # Servidor SIAPE
        servidor = data.get("servidor_siape", {}) or {}
        registros = servidor.get("Registros_Servidor", []) or []
        if registros:
            siape_card = Card("🏛️ Servidor Público Federal")
            
            id_servidor = safe_str(servidor.get("ID_Servidor", ""))
            if id_servidor != "—":
                siape_card.add_widget(InfoRow("🆔", "ID SIAPE", id_servidor))
            
            for i, reg in enumerate(registros[:3]):  # Máximo 3
                if i > 0:
                    divider = QtWidgets.QFrame()
                    divider.setFrameShape(QtWidgets.QFrame.Shape.HLine)
                    divider.setStyleSheet("background: rgba(255,255,255,0.1); margin: 8px 0;")
                    siape_card.add_widget(divider)
                
                orgao = safe_str(reg.get("orgao", reg.get("orgaoLotacao", "")))
                cargo = safe_str(reg.get("cargo", ""))
                situacao = safe_str(reg.get("situacao", ""))
                
                if orgao != "—":
                    orgao_label = QtWidgets.QLabel(f"🏢 {orgao}")
                    orgao_label.setStyleSheet("font-weight: 600; color: #F6F7FF;")
                    orgao_label.setWordWrap(True)
                    siape_card.add_widget(orgao_label)
                
                if cargo != "—":
                    siape_card.add_widget(InfoRow("", "Cargo", cargo))
                if situacao != "—":
                    siape_card.add_widget(InfoRow("", "Situação", situacao))
            
            # Remunerações
            remuneracoes = servidor.get("Remuneracoes_Servidor", []) or []
            if remuneracoes:
                rem_recente = remuneracoes[0] if remuneracoes else {}
                valor = safe_str(rem_recente.get("remuneracaoBasicaBruta", ""))
                mes = safe_str(rem_recente.get("mesAno", ""))
                
                if valor != "—":
                    siape_card.add_widget(InfoRow("💰", f"Remuneração ({mes})", f"R$ {valor}"))
            
            self.panel_layout.addWidget(siape_card)
        
        # Flags e Alertas
        flags = data.get("flags", {}) or {}
        pep = data.get("pep", []) or []
        
        if flags.get("__pessoa_exposta_politicamente__") or pep:
            pep_card = Card("⚠️ Pessoa Exposta Politicamente (PEP)")
            pep_card.setStyleSheet(pep_card.styleSheet() + "border-left: 4px solid #F59E0B;")
            
            alert_label = QtWidgets.QLabel("⚠️ Esta pessoa está classificada como PEP")
            alert_label.setStyleSheet("color: #F59E0B; font-weight: 600; font-size: 14px;")
            pep_card.add_widget(alert_label)
            
            if pep:
                for p in pep[:3]:
                    cargo = safe_str(p.get("cargo", p.get("funcao", "")))
                    orgao = safe_str(p.get("orgao", ""))
                    if cargo != "—":
                        info = f"   • {cargo}"
                        if orgao != "—":
                            info += f" - {orgao}"
                        pep_info = QtWidgets.QLabel(info)
                        pep_info.setProperty("class", "muted")
                        pep_card.add_widget(pep_info)
            
            self.panel_layout.addWidget(pep_card)
        
        self.panel_layout.addStretch()
    
    def _display_cnpj_panel(self, data: dict):
        """Exibe painel organizado para CNPJ"""
        # Extrai dados principais
        basico = data.get("dadosBasicos", {}) or {}
        socios = data.get("socios", []) or []
        filiais = data.get("filiais", []) or []
        atividades = data.get("atividadesEconomicas", {}) or {}
        
    def _display_phone_panel(self, data: dict):
        """Exibe painel organizado para Telefone"""
        from src.utils.validators import only_digits
        
        # Extrai dados principais
        info_tel = data.get("telefone", {}) or data
        numero = safe_str(info_tel.get("numero", info_tel.get("telefone", "")))
        
        # Card Principal do Telefone
        tel_card = Card("📱 Informações do Telefone")
        
        # Número em destaque
        numero_fmt = mask_phone(numero)
        numero_label = QtWidgets.QLabel(f"<h2>📞 {numero_fmt}</h2>")
        numero_label.setStyleSheet("color: #10B981; margin-bottom: 10px;")
        tel_card.add_widget(numero_label)
        
        # Informações técnicas
        ddd = safe_str(info_tel.get("ddd", ""))
        if ddd == "—":
            # Tenta extrair do número
            digits = only_digits(numero)
            if len(digits) >= 2:
                ddd = digits[:2]
        
        if ddd != "—":
            tel_card.add_widget(InfoRow("📍", "DDD", ddd))
        
        tel_card.add_widget(InfoRow("🏢", "Operadora", safe_str(info_tel.get("operadora", ""))))
        tel_card.add_widget(InfoRow("📱", "Tipo", safe_str(info_tel.get("tipo", ""))))
        tel_card.add_widget(InfoRow("🌐", "Tecnologia", safe_str(info_tel.get("tecnologia", ""))))
        
        # WhatsApp
        whatsapp = info_tel.get("whatsapp")
        if whatsapp is True:
            whats_label = QtWidgets.QLabel("💬 WhatsApp Disponível ✓")
            whats_label.setStyleSheet("""
                background: rgba(16, 185, 129, 0.2);
                border: 1px solid #10B981;
                border-radius: 8px;
                padding: 8px 12px;
                color: #A7F3D0;
                font-weight: 600;
                margin: 8px 0;
            """)
            tel_card.add_widget(whats_label)
            
            # Botão para abrir WhatsApp
            whats_btn = QtWidgets.QPushButton("💬 Abrir WhatsApp Web")
            whats_btn.setProperty("class", "primary")
            whats_btn.setMinimumHeight(40)
            whats_btn.clicked.connect(
                lambda: QtGui.QDesktopServices.openUrl(
                    QtCore.QUrl(f"https://wa.me/55{only_digits(numero)}")
                )
            )
            tel_card.add_widget(whats_btn)
        elif whatsapp is False:
            no_whats_label = QtWidgets.QLabel("💬 WhatsApp não detectado")
            no_whats_label.setProperty("class", "muted")
            tel_card.add_widget(no_whats_label)
        
        # Status
        status = safe_str(info_tel.get("status", ""))
        if status != "—":
            status_badge = Badge(f"Status: {status}", "success" if "ativo" in status.lower() else "neutral")
            tel_card.add_widget(status_badge)
        
        self.panel_layout.addWidget(tel_card)
        
        # Localização (se disponível)
        estado = safe_str(info_tel.get("estado", info_tel.get("uf", "")))
        cidade = safe_str(info_tel.get("cidade", info_tel.get("municipio", "")))
        regiao = safe_str(info_tel.get("regiao", ""))
        
        if estado != "—" or cidade != "—" or regiao != "—":
            loc_card = Card("📍 Localização")
            
            if cidade != "—":
                loc_card.add_widget(InfoRow("🏙️", "Cidade", cidade))
            if estado != "—":
                loc_card.add_widget(InfoRow("🗺️", "Estado", estado))
            if regiao != "—":
                loc_card.add_widget(InfoRow("🌎", "Região", regiao))
            
            self.panel_layout.addWidget(loc_card)
        
        # Portabilidade (se disponível)
        portabilidade = info_tel.get("portabilidade", {})
        if portabilidade and isinstance(portabilidade, dict):
            port_card = Card("🔄 Informações de Portabilidade")
            
            port_card.add_widget(InfoRow("📡", "Operadora Original", safe_str(portabilidade.get("operadoraOrigem", ""))))
            port_card.add_widget(InfoRow("📡", "Operadora Atual", safe_str(portabilidade.get("operadoraDestino", ""))))
            port_card.add_widget(InfoRow("📅", "Data", format_date_br(portabilidade.get("dataPortabilidade", ""))))
            
            self.panel_layout.addWidget(port_card)
        
        # Titular (se disponível)
        titular = info_tel.get("titular", {})
        if titular and isinstance(titular, dict):
            tit_card = Card("👤 Informações do Titular")
            
            nome_tit = safe_str(titular.get("nome", ""))
            cpf_tit = safe_str(titular.get("cpf", ""))
            
            if nome_tit != "—":
                nome_label = QtWidgets.QLabel(f"<b>{nome_tit}</b>")
                nome_label.setStyleSheet("color: #F6F7FF; font-size: 15px; margin: 4px 0;")
                tit_card.add_widget(nome_label)
            
            if cpf_tit != "—":
                tit_card.add_widget(InfoRow("📄", "CPF", mask_cpf(cpf_tit)))
            
            # Outros dados do titular
            for key, label in [
                ("dataNascimento", "🎂 Nascimento"),
                ("email", "📧 E-mail"),
                ("endereco", "🏠 Endereço")
            ]:
                value = titular.get(key)
                if value:
                    if key == "dataNascimento":
                        value = format_date_br(value)
                    tit_card.add_widget(InfoRow("", label.split()[1] if " " in label else label, safe_str(value)))
            
            self.panel_layout.addWidget(tit_card)
        
        # Informações Adicionais
        extras = []
        for key in ["cobertura", "plano", "modalidade", "categoria"]:
            value = safe_str(info_tel.get(key, ""))
            if value != "—":
                extras.append((key.title(), value))
        
        if extras:
            extra_card = Card("ℹ️ Informações Adicionais")
            
            for label, value in extras:
                extra_card.add_widget(InfoRow("•", label, value))
            
            self.panel_layout.addWidget(extra_card)
        
        # Histórico (se disponível)
        historico = info_tel.get("historico", [])
        if historico and isinstance(historico, list):
            hist_card = Card(f"📜 Histórico ({len(historico)} registro(s))")
            
            for i, reg in enumerate(historico[:5]):  # Máximo 5
                if i > 0:
                    divider = QtWidgets.QFrame()
                    divider.setFrameShape(QtWidgets.QFrame.Shape.HLine)
                    divider.setStyleSheet("background: rgba(255,255,255,0.1); margin: 8px 0;")
                    hist_card.add_widget(divider)
                
                data_reg = format_date_br(reg.get("data", ""))
                evento = safe_str(reg.get("evento", reg.get("tipo", "")))
                descricao = safe_str(reg.get("descricao", ""))
                
                if data_reg != "—":
                    data_label = QtWidgets.QLabel(f"📅 {data_reg}")
                    data_label.setStyleSheet("font-weight: 600; color: #10B981;")
                    hist_card.add_widget(data_label)
                
                if evento != "—":
                    evento_label = QtWidgets.QLabel(f"   {evento}")
                    evento_label.setProperty("class", "subtitle")
                    hist_card.add_widget(evento_label)
                
                if descricao != "—":
                    desc_label = QtWidgets.QLabel(f"   {descricao}")
                    desc_label.setProperty("class", "muted")
                    desc_label.setWordWrap(True)
                    hist_card.add_widget(desc_label)
            
            if len(historico) > 5:
                more_label = QtWidgets.QLabel(f"\n... e mais {len(historico) - 5} registro(s)")
                more_label.setProperty("class", "muted")
                hist_card.add_widget(more_label)
            
            self.panel_layout.addWidget(hist_card)
        
        # Ações rápidas
        actions_card = Card("⚡ Ações Rápidas")
        actions_layout = QtWidgets.QHBoxLayout()
        actions_layout.setSpacing(10)
        
        # Copiar número
        copy_btn = QtWidgets.QPushButton("📋 Copiar Número")
        copy_btn.setProperty("class", "secondary")
        copy_btn.clicked.connect(
            lambda: (
                QtWidgets.QApplication.clipboard().setText(numero_fmt),
                self.toast_manager.show_success("Número copiado!")
            )
        )
        actions_layout.addWidget(copy_btn)
        
        # Ligar (abre discador do sistema se possível)
        call_btn = QtWidgets.QPushButton("📞 Ligar")
        call_btn.setProperty("class", "secondary")
        call_btn.clicked.connect(
            lambda: QtGui.QDesktopServices.openUrl(QtCore.QUrl(f"tel:{only_digits(numero)}"))
        )
        actions_layout.addWidget(call_btn)
        
        actions_layout.addStretch()
        
        actions_widget = QtWidgets.QWidget()
        actions_widget.setLayout(actions_layout)
        actions_card.add_widget(actions_widget)
        
        self.panel_layout.addWidget(actions_card)
        
        self.panel_layout.addStretch()
    
    def _display_cnpj_panel(self, data: dict):
        """Exibe painel organizado para CNPJ"""
        from src.utils.validators import only_digits
        
        # Extrai dados principais
        basico = data.get("dadosBasicos", {}) or {}
        socios = data.get("socios", []) or []
        filiais = data.get("filiais", []) or []
        atividades = data.get("atividadesEconomicas", {}) or {}
        
        # Card de Identificação da Empresa
        id_card = Card("🏢 Dados da Empresa")
        
        razao = safe_str(basico.get("razaoSocial", ""))
        fantasia = safe_str(basico.get("nomeFantasia", ""))
        cnpj = mask_cnpj(basico.get("cnpj", ""))
        
        # Razão social em destaque
        razao_label = QtWidgets.QLabel(f"<h2>{razao}</h2>")
        razao_label.setStyleSheet("color: #10B981; margin-bottom: 10px;")
        id_card.add_widget(razao_label)
        
        if fantasia != "—" and fantasia != razao:
            fantasia_label = QtWidgets.QLabel(f"Nome Fantasia: {fantasia}")
            fantasia_label.setProperty("class", "subtitle")
            id_card.add_widget(fantasia_label)
        
        id_card.add_widget(InfoRow("📄", "CNPJ", cnpj))
        id_card.add_widget(InfoRow("⚖️", "Natureza Jurídica", safe_str(basico.get("naturezaJuridica"))))
        id_card.add_widget(InfoRow("🏛️", "Tipo", safe_str(basico.get("tipo"))))
        id_card.add_widget(InfoRow("📊", "Porte", safe_str(basico.get("porte"))))
        id_card.add_widget(InfoRow("📅", "Abertura", format_date_br(basico.get("dataAbertura", ""))))
        id_card.add_widget(InfoRow("🛡️", "Situação", safe_str(basico.get("situacaoCadastral"))))
        
        situacao_data = format_date_br(basico.get("dataSituacaoCadastral", ""))
        if situacao_data != "—":
            id_card.add_widget(InfoRow("📅", "Data da Situação", situacao_data))
        
        capital = safe_str(basico.get("capitalSocial", ""))
        if capital != "—":
            id_card.add_widget(InfoRow("💰", "Capital Social", f"R$ {capital}"))
        
        self.panel_layout.addWidget(id_card)
        
        # Atividades Econômicas
        if atividades:
            ativ_card = Card("📊 Atividades Econômicas")
            
            principal = atividades.get("atividadePrincipal", {})
            if principal:
                principal_label = QtWidgets.QLabel(f"<b>Principal:</b> {safe_str(principal.get('descricao'))}")
                principal_label.setStyleSheet("color: #10B981; margin: 4px 0;")
                principal_label.setWordWrap(True)
                ativ_card.add_widget(principal_label)
                
                codigo_label = QtWidgets.QLabel(f"   CNAE: {safe_str(principal.get('codigo'))}")
                codigo_label.setProperty("class", "muted")
                ativ_card.add_widget(codigo_label)
            
            secundarias = atividades.get("atividadesSecundarias", [])
            if secundarias:
                ativ_card.add_widget(QtWidgets.QLabel("\n<b>Atividades Secundárias:</b>"))
                for sec in secundarias[:3]:  # Máximo 3
                    sec_label = QtWidgets.QLabel(f"• {safe_str(sec.get('descricao'))}")
                    sec_label.setProperty("class", "muted")
                    sec_label.setWordWrap(True)
                    ativ_card.add_widget(sec_label)
                
                if len(secundarias) > 3:
                    more_label = QtWidgets.QLabel(f"... e mais {len(secundarias) - 3} atividade(s)")
                    more_label.setProperty("class", "muted")
                    ativ_card.add_widget(more_label)
            
            self.panel_layout.addWidget(ativ_card)
        
        # Endereço
        endereco = basico.get("endereco", {})
        if endereco:
            end_card = Card("📍 Localização")
            
            logradouro = safe_str(endereco.get("logradouro", ""))
            numero = safe_str(endereco.get("numero", ""))
            complemento = safe_str(endereco.get("complemento", ""))
            bairro = safe_str(endereco.get("bairro", ""))
            cidade = safe_str(endereco.get("municipio", ""))
            uf = safe_str(endereco.get("uf", ""))
            cep = safe_str(endereco.get("cep", ""))
            
            addr_line = f"{logradouro}, {numero}" if numero != "—" else logradouro
            if complemento != "—":
                addr_line += f" - {complemento}"
            
            addr_label = QtWidgets.QLabel(f"🏢 {addr_line}")
            addr_label.setStyleSheet("font-weight: 600; color: #F6F7FF;")
            addr_label.setWordWrap(True)
            end_card.add_widget(addr_label)
            
            if bairro != "—":
                end_card.add_widget(InfoRow("", "Bairro", bairro))
            if cidade != "—" or uf != "—":
                end_card.add_widget(InfoRow("🗺️", "Cidade/UF", f"{cidade}/{uf}"))
            if cep != "—":
                end_card.add_widget(InfoRow("📮", "CEP", cep))
            
            self.panel_layout.addWidget(end_card)
        
        # Contatos
        email = safe_str(basico.get("email", ""))
        telefone = safe_str(basico.get("telefone", ""))
        
        if email != "—" or telefone != "—":
            contato_card = Card("📞 Contato")
            
            if telefone != "—":
                contato_card.add_widget(InfoRow("📱", "Telefone", mask_phone(telefone)))
            if email != "—":
                contato_card.add_widget(InfoRow("📧", "E-mail", email))
            
            self.panel_layout.addWidget(contato_card)
        
        # Sócios
        if socios:
            soc_card = Card(f"👥 Quadro Societário ({len(socios)})")
            
            for i, socio in enumerate(socios[:5]):  # Máximo 5
                if i > 0:
                    divider = QtWidgets.QFrame()
                    divider.setFrameShape(QtWidgets.QFrame.Shape.HLine)
                    divider.setStyleSheet("background: rgba(255,255,255,0.1); margin: 8px 0;")
                    soc_card.add_widget(divider)
                
                nome = safe_str(socio.get("nome", ""))
                qualificacao = safe_str(socio.get("qualificacao", ""))
                cpf_cnpj = safe_str(socio.get("cpfCnpj", ""))
                
                # Tenta identificar se é CPF ou CNPJ pelo tamanho
                if len(only_digits(cpf_cnpj)) == 11:
                    cpf_cnpj = mask_cpf(cpf_cnpj)
                elif len(only_digits(cpf_cnpj)) == 14:
                    cpf_cnpj = mask_cnpj(cpf_cnpj)
                
                nome_label = QtWidgets.QLabel(f"👤 {nome}")
                nome_label.setStyleSheet("font-weight: 600; color: #F6F7FF; margin: 4px 0;")
                soc_card.add_widget(nome_label)
                
                if qualificacao != "—":
                    qual_label = QtWidgets.QLabel(f"   {qualificacao}")
                    qual_label.setProperty("class", "muted")
                    soc_card.add_widget(qual_label)
                
                if cpf_cnpj != "—":
                    doc_label = QtWidgets.QLabel(f"   Documento: {cpf_cnpj}")
                    doc_label.setProperty("class", "muted")
                    soc_card.add_widget(doc_label)
            
            if len(socios) > 5:
                more_label = QtWidgets.QLabel(f"\n... e mais {len(socios) - 5} sócio(s)")
                more_label.setProperty("class", "muted")
                soc_card.add_widget(more_label)
            
            self.panel_layout.addWidget(soc_card)
        
        # Filiais
        if filiais:
            fil_card = Card(f"🏪 Filiais ({len(filiais)})")
            
            for i, filial in enumerate(filiais[:5]):  # Máximo 5
                if i > 0:
                    divider = QtWidgets.QFrame()
                    divider.setFrameShape(QtWidgets.QFrame.Shape.HLine)
                    divider.setStyleSheet("background: rgba(255,255,255,0.1); margin: 8px 0;")
                    fil_card.add_widget(divider)
                
                cnpj_fil = mask_cnpj(filial.get("cnpj", ""))
                nome_fil = safe_str(filial.get("nomeFantasia", filial.get("razaoSocial", "")))
                cidade_fil = safe_str(filial.get("municipio", ""))
                uf_fil = safe_str(filial.get("uf", ""))
                
                cnpj_label = QtWidgets.QLabel(f"🏢 CNPJ: {cnpj_fil}")
                cnpj_label.setStyleSheet("font-weight: 600; color: #10B981; margin: 4px 0;")
                fil_card.add_widget(cnpj_label)
                
                if nome_fil != "—":
                    nome_label = QtWidgets.QLabel(f"   {nome_fil}")
                    nome_label.setProperty("class", "subtitle")
                    fil_card.add_widget(nome_label)
                
                if cidade_fil != "—" or uf_fil != "—":
                    local_label = QtWidgets.QLabel(f"   📍 {cidade_fil}/{uf_fil}")
                    local_label.setProperty("class", "muted")
                    fil_card.add_widget(local_label)
            
            if len(filiais) > 5:
                more_label = QtWidgets.QLabel(f"\n... e mais {len(filiais) - 5} filial(is)")
                more_label.setProperty("class", "muted")
                fil_card.add_widget(more_label)
            
            self.panel_layout.addWidget(fil_card)
        
        self.panel_layout.addStretch()
    
    def _display_phone_panel(self, data: dict):
        """Exibe painel organizado para Telefone"""
        # Implementação similar
        card = Card("📱 Dados do Telefone")
        card.add_widget(QtWidgets.QLabel("Implementação em desenvolvimento..."))
        self.panel_layout.addWidget(card)
        self.panel_layout.addStretch()
    
    def _populate_tree(self, data: any, parent: QtWidgets.QTreeWidgetItem = None):
        """Popula árvore de dados"""
        self.tree_widget.clear()
        
        def add_items(parent_item: QtWidgets.QTreeWidgetItem, value: any, key: str = "root"):
            if isinstance(value, dict):
                node = QtWidgets.QTreeWidgetItem([str(key), "{...}"])
                if parent_item is None:
                    self.tree_widget.addTopLevelItem(node)
                else:
                    parent_item.addChild(node)
                
                for k, v in value.items():
                    add_items(node, v, str(k))
                    
            elif isinstance(value, list):
                node = QtWidgets.QTreeWidgetItem([str(key), f"[{len(value)}]"])
                if parent_item is None:
                    self.tree_widget.addTopLevelItem(node)
                else:
                    parent_item.addChild(node)
                
                for i, v in enumerate(value):
                    add_items(node, v, str(i))
                    
            else:
                node = QtWidgets.QTreeWidgetItem([str(key), str(value)])
                if parent_item is None:
                    self.tree_widget.addTopLevelItem(node)
                else:
                    parent_item.addChild(node)
        
        add_items(None, data)
        self.tree_widget.expandToDepth(1)
    
    def _open_settings(self):
        """Abre diálogo de configurações"""
        dialog = SettingsDialog(self)
        
        if dialog.exec() == QtWidgets.QDialog.DialogCode.Accepted:
            base_url, token = dialog.get_settings()
            
            # Salva configurações
            settings = QtCore.QSettings(APP_ORG, APP_NAME)
            settings.setValue("base_url", base_url)
            settings.setValue("token", token)
            
            # Atualiza cliente
            self.api_client.base_url = base_url
            self.api_client.token = token
            self.api_client.clear_cache()
            
            self._update_token_status()
            
            self.toast_manager.show_success("Configurações salvas com sucesso!")
            app_logger.info("Configurações atualizadas")
    
    def _copy_json(self):
        """Copia JSON para clipboard"""
        if self.current_result:
            text = format_json_pretty(self.current_result.data)
            QtWidgets.QApplication.clipboard().setText(text)
            self.toast_manager.show_success("JSON copiado para a área de transferência!")
            app_logger.info("JSON copiado")
    
    def _export_json(self):
        """Exporta JSON para arquivo"""
        if not self.current_result:
            return
        
        filename, _ = QtWidgets.QFileDialog.getSaveFileName(
            self,
            "Exportar JSON",
            f"consulta_{self.current_result.module}_{self.current_result.query}.json",
            "JSON Files (*.json)"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(self.current_result.data, f, ensure_ascii=False, indent=2)
                
                self.toast_manager.show_success(f"Arquivo exportado: {Path(filename).name}")
                app_logger.info(f"JSON exportado para {filename}")
                
            except Exception as e:
                self.toast_manager.show_error(f"Erro ao exportar: {str(e)}")
                app_logger.error(f"Erro ao exportar JSON: {e}")
    
    def resizeEvent(self, event):
        """Redimensiona loading overlay"""
        if hasattr(self, 'loading'):
            self.loading.setGeometry(self.centralWidget().rect())
        super().resizeEvent(event)
    
    def closeEvent(self, event):
        """Evento de fechamento"""
        app_logger.info("Aplicação fechada pelo usuário")
        super().closeEvent(event)


def main():
    """Função principal"""
    app = QtWidgets.QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(APP_ORG)
    app.setApplicationVersion(APP_VERSION)
    
    # Aplica tema
    apply_dark_theme(app)
    
    # Cria e mostra janela
    window = MainWindow()
    window.show()
    
    app_logger.info("Aplicação iniciada")
    
    # Executa
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
