"""
Componentes UI reutilizáveis
"""
from PyQt6 import QtWidgets, QtCore, QtGui
from PyQt6.QtCore import Qt

from src.utils.formatters import safe_str


class Badge(QtWidgets.QLabel):
    """Badge colorida para destacar informações"""
    
    STYLES = {
        "success": {"bg": "#064E3B", "text": "#A7F3D0", "border": "#065F46"},
        "error": {"bg": "#7F1D1D", "text": "#FCA5A5", "border": "#991B1B"},
        "warning": {"bg": "#92400E", "text": "#FDE68A", "border": "#B45309"},
        "info": {"bg": "#1E3A8A", "text": "#BFDBFE", "border": "#1D4ED8"},
        "neutral": {"bg": "#374151", "text": "#D1D5DB", "border": "#4B5563"},
    }
    
    def __init__(self, text: str, style: str = "neutral", parent=None):
        super().__init__(text, parent)
        
        colors = self.STYLES.get(style, self.STYLES["neutral"])
        
        self.setStyleSheet(f"""
            QLabel {{
                background: {colors['bg']};
                color: {colors['text']};
                border: 1px solid {colors['border']};
                border-radius: 10px;
                padding: 4px 12px;
                font-size: 11px;
                font-weight: 600;
            }}
        """)
        
        self.setFixedHeight(24)
        self.adjustSize()


class Card(QtWidgets.QFrame):
    """Card estilizado para agrupar conteúdo"""
    
    def __init__(self, title: str = None, parent=None):
        super().__init__(parent)
        
        self.setProperty("class", "card")
        
        # Layout principal
        self.main_layout = QtWidgets.QVBoxLayout(self)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(16)
        
        # Header com título se fornecido
        if title:
            header = QtWidgets.QHBoxLayout()
            
            title_label = QtWidgets.QLabel(title)
            title_label.setProperty("class", "title")
            header.addWidget(title_label)
            
            header.addStretch()
            self.main_layout.addLayout(header)
        
        # Container para conteúdo
        self.content_layout = QtWidgets.QVBoxLayout()
        self.content_layout.setSpacing(12)
        self.main_layout.addLayout(self.content_layout)
    
    def add_widget(self, widget: QtWidgets.QWidget):
        """Adiciona widget ao card"""
        self.content_layout.addWidget(widget)
    
    def add_layout(self, layout: QtWidgets.QLayout):
        """Adiciona layout ao card"""
        self.content_layout.addLayout(layout)


class InfoRow(QtWidgets.QWidget):
    """Linha de informação com ícone, label e valor"""
    
    def __init__(self, icon: str, label: str, value: str = None, parent=None):
        super().__init__(parent)
        
        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        
        # Ícone
        icon_label = QtWidgets.QLabel(icon)
        icon_label.setStyleSheet("font-size: 16px;")
        layout.addWidget(icon_label)
        
        # Label
        label_widget = QtWidgets.QLabel(label)
        label_widget.setProperty("class", "subtitle")
        layout.addWidget(label_widget)
        
        layout.addStretch()
        
        # Valor
        if value is not None:
            value_label = QtWidgets.QLabel(safe_str(value))
            value_label.setStyleSheet("font-weight: 600; color: #F6F7FF;")
            layout.addWidget(value_label)


class MetricCard(QtWidgets.QFrame):
    """Card de métrica com ícone, título e valor"""
    
    def __init__(self, icon: str, title: str, value: str, subtitle: str = None, parent=None):
        super().__init__(parent)
        
        self.setStyleSheet("""
            QFrame {
                background: rgba(15, 21, 60, 0.8);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 14px;
                padding: 16px;
            }
        """)
        
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)
        
        # Header com ícone e título
        header = QtWidgets.QHBoxLayout()
        header.setSpacing(8)
        
        icon_label = QtWidgets.QLabel(icon)
        icon_label.setStyleSheet("font-size: 20px;")
        header.addWidget(icon_label)
        
        title_label = QtWidgets.QLabel(title)
        title_label.setProperty("class", "subtitle")
        header.addWidget(title_label)
        
        header.addStretch()
        layout.addLayout(header)
        
        # Valor
        value_label = QtWidgets.QLabel(value)
        value_label.setStyleSheet("""
            font-size: 28px;
            font-weight: 700;
            color: #F6F7FF;
        """)
        layout.addWidget(value_label)
        
        # Subtitle se fornecido
        if subtitle:
            subtitle_label = QtWidgets.QLabel(subtitle)
            subtitle_label.setProperty("class", "muted")
            subtitle_label.setWordWrap(True)
            layout.addWidget(subtitle_label)


class DataTable(QtWidgets.QTableWidget):
    """Tabela de dados estilizada"""
    
    def __init__(self, headers: list[str], parent=None):
        super().__init__(0, len(headers), parent)
        
        self.setHorizontalHeaderLabels(headers)
        self.setAlternatingRowColors(True)
        self.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QtWidgets.QAbstractItemView.SelectionMode.SingleSelection)
        self.setEditTriggers(QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers)
        
        # Ajusta colunas
        header = self.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
        
        # Remove linhas verticais
        self.setShowGrid(True)
        self.setGridStyle(Qt.PenStyle.SolidLine)
    
    def add_row(self, data: list[str]):
        """Adiciona uma linha à tabela"""
        row = self.rowCount()
        self.insertRow(row)
        
        for col, value in enumerate(data):
            item = QtWidgets.QTableWidgetItem(safe_str(value))
            item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            self.setItem(row, col, item)
    
    def clear_data(self):
        """Limpa todas as linhas mantendo headers"""
        self.setRowCount(0)


class ClickableCard(QtWidgets.QFrame):
    """Card clicável com hover effect"""
    
    clicked = QtCore.pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setProperty("class", "card")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        # Animação de hover
        self._hover_anim = QtCore.QPropertyAnimation(self, b"geometry", self)
        self._hover_anim.setDuration(200)
        self._hover_anim.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
    
    def mousePressEvent(self, event):
        """Mouse pressed"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)
    
    def enterEvent(self, event):
        """Mouse entered - efeito hover"""
        # Pequeno scale up
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """Mouse left - volta ao normal"""
        super().leaveEvent(event)


class SearchBar(QtWidgets.QFrame):
    """Barra de pesquisa estilizada"""
    
    textChanged = QtCore.pyqtSignal(str)
    returnPressed = QtCore.pyqtSignal()
    
    def __init__(self, placeholder: str = "Pesquisar...", parent=None):
        super().__init__(parent)
        
        self.setStyleSheet("""
            QFrame {
                background: rgba(12, 16, 48, 0.9);
                border: 2px solid rgba(16, 185, 129, 0.3);
                border-radius: 14px;
            }
            QFrame:focus-within {
                border-color: rgba(16, 185, 129, 0.6);
            }
        """)
        
        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(10)
        
        # Ícone
        icon = QtWidgets.QLabel("🔍")
        icon.setStyleSheet("font-size: 16px; background: transparent;")
        layout.addWidget(icon)
        
        # Input
        self.line_edit = QtWidgets.QLineEdit()
        self.line_edit.setPlaceholderText(placeholder)
        self.line_edit.setStyleSheet("""
            QLineEdit {
                background: transparent;
                border: none;
                color: #F6F7FF;
                font-size: 14px;
                font-weight: 500;
            }
            QLineEdit::placeholder {
                color: rgba(197, 199, 230, 0.5);
            }
        """)
        self.line_edit.textChanged.connect(self.textChanged.emit)
        self.line_edit.returnPressed.connect(self.returnPressed.emit)
        layout.addWidget(self.line_edit, 1)
        
        # Botão limpar
        self.clear_btn = QtWidgets.QPushButton("✕")
        self.clear_btn.setFixedSize(24, 24)
        self.clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255, 255, 255, 0.1);
                border: none;
                border-radius: 12px;
                color: #F6F7FF;
                font-size: 12px;
            }
            QPushButton:hover {
                background: rgba(239, 68, 68, 0.6);
            }
        """)
        self.clear_btn.clicked.connect(self.line_edit.clear)
        self.clear_btn.hide()
        layout.addWidget(self.clear_btn)
        
        # Mostra botão limpar quando há texto
        self.line_edit.textChanged.connect(
            lambda text: self.clear_btn.setVisible(bool(text))
        )
    
    def text(self) -> str:
        """Retorna texto atual"""
        return self.line_edit.text()
    
    def setText(self, text: str):
        """Define texto"""
        self.line_edit.setText(text)
    
    def clear(self):
        """Limpa texto"""
        self.line_edit.clear()
