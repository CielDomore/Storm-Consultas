"""
Tema visual dark moderno e profissional
"""
from PyQt6 import QtWidgets, QtGui


def apply_dark_theme(app: QtWidgets.QApplication):
    """
    Aplica tema dark moderno e profissional
    Inspirado em dashboards de vendas e plataformas SaaS premium
    """
    app.setStyle("Fusion")
    
    # Paleta de cores
    COLORS = {
        "bg_primary": "#040111",
        "bg_secondary": "#0C1038",
        "bg_card": "#101538",
        "bg_input": "#0C1030",
        "bg_hover": "#1D2454",
        
        "accent_primary": "#10B981",  # Green
        "accent_secondary": "#059669",
        "accent_danger": "#EF4444",
        "accent_warning": "#F59E0B",
        "accent_info": "#3B82F6",
        
        "text_primary": "#F6F7FF",
        "text_secondary": "#C5C7E6",
        "text_muted": "#7A7FAD",
        
        "border": "#272C5A",
        "border_light": "rgba(255, 255, 255, 0.08)",
    }
    
    # Paleta Qt
    palette = QtGui.QPalette()
    palette.setColor(QtGui.QPalette.ColorRole.Window, QtGui.QColor(COLORS["bg_primary"]))
    palette.setColor(QtGui.QPalette.ColorRole.WindowText, QtGui.QColor(COLORS["text_primary"]))
    palette.setColor(QtGui.QPalette.ColorRole.Base, QtGui.QColor(COLORS["bg_input"]))
    palette.setColor(QtGui.QPalette.ColorRole.AlternateBase, QtGui.QColor(COLORS["bg_card"]))
    palette.setColor(QtGui.QPalette.ColorRole.Text, QtGui.QColor(COLORS["text_primary"]))
    palette.setColor(QtGui.QPalette.ColorRole.Button, QtGui.QColor(COLORS["bg_card"]))
    palette.setColor(QtGui.QPalette.ColorRole.ButtonText, QtGui.QColor(COLORS["text_primary"]))
    palette.setColor(QtGui.QPalette.ColorRole.Highlight, QtGui.QColor(COLORS["accent_primary"]))
    palette.setColor(QtGui.QPalette.ColorRole.HighlightedText, QtGui.QColor("#FFFFFF"))
    
    app.setPalette(palette)
    
    # Stylesheet global
    global_style = f"""
    /* ----- FONTE E CONFIGURAÇÕES GERAIS ----- */
    * {{
        font-family: 'Inter', 'Segoe UI', 'Roboto', sans-serif;
        font-size: 13px;
        font-weight: 400;
        letter-spacing: 0.1px;
    }}
    
    QMainWindow {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 {COLORS['bg_primary']}, stop:0.5 {COLORS['bg_secondary']}, stop:1 #140b3c);
    }}
    
    /* ----- CARDS ----- */
    QFrame[class="card"] {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 rgba(18, 26, 68, 0.95), stop:1 rgba(16, 18, 51, 0.95));
        border: 1px solid {COLORS['border_light']};
        border-radius: 16px;
    }}
    
    /* ----- LABELS ----- */
    QLabel {{
        color: {COLORS['text_primary']};
        background: transparent;
    }}
    
    QLabel[class="title"] {{
        font-size: 20px;
        font-weight: 700;
        color: {COLORS['text_primary']};
    }}
    
    QLabel[class="subtitle"] {{
        font-size: 14px;
        color: {COLORS['text_secondary']};
    }}
    
    QLabel[class="muted"] {{
        font-size: 12px;
        color: {COLORS['text_muted']};
    }}
    
    /* ----- BOTÕES PRIMÁRIOS ----- */
    QPushButton[class="primary"] {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 {COLORS['accent_primary']}, stop:1 {COLORS['accent_secondary']});
        color: #FFFFFF;
        border: none;
        border-radius: 12px;
        padding: 12px 24px;
        font-weight: 700;
        font-size: 14px;
    }}
    
    QPushButton[class="primary"]:hover {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 #14C090, stop:1 {COLORS['accent_primary']});
    }}
    
    QPushButton[class="primary"]:pressed {{
        background: {COLORS['accent_secondary']};
    }}
    
    QPushButton[class="primary"]:disabled {{
        background: rgba(16, 185, 129, 0.3);
        color: rgba(255, 255, 255, 0.4);
    }}
    
    /* ----- BOTÕES SECUNDÁRIOS ----- */
    QPushButton[class="secondary"] {{
        background: {COLORS['bg_card']};
        color: {COLORS['text_primary']};
        border: 1px solid {COLORS['border']};
        border-radius: 12px;
        padding: 12px 24px;
        font-weight: 600;
        font-size: 14px;
    }}
    
    QPushButton[class="secondary"]:hover {{
        background: {COLORS['bg_hover']};
        border-color: {COLORS['accent_primary']};
    }}
    
    QPushButton[class="secondary"]:pressed {{
        background: {COLORS['bg_input']};
    }}
    
    /* ----- BOTÕES DANGER ----- */
    QPushButton[class="danger"] {{
        background: {COLORS['accent_danger']};
        color: #FFFFFF;
        border: none;
        border-radius: 12px;
        padding: 12px 24px;
        font-weight: 700;
    }}
    
    QPushButton[class="danger"]:hover {{
        background: #DC2626;
    }}
    
    /* ----- LINE EDIT ----- */
    QLineEdit {{
        background: {COLORS['bg_input']};
        border: 1px solid {COLORS['border']};
        border-radius: 10px;
        padding: 10px 16px;
        color: {COLORS['text_primary']};
        font-size: 14px;
    }}
    
    QLineEdit:focus {{
        border: 2px solid {COLORS['accent_primary']};
        background: rgba(16, 21, 56, 0.98);
    }}
    
    QLineEdit::placeholder {{
        color: {COLORS['text_muted']};
    }}
    
    /* ----- TEXT EDIT ----- */
    QPlainTextEdit, QTextEdit {{
        background: {COLORS['bg_input']};
        border: 1px solid {COLORS['border']};
        border-radius: 10px;
        padding: 10px;
        color: {COLORS['text_primary']};
        selection-background-color: {COLORS['accent_primary']};
    }}
    
    /* ----- COMBO BOX ----- */
    QComboBox {{
        background: {COLORS['bg_input']};
        border: 1px solid {COLORS['border']};
        border-radius: 10px;
        padding: 8px 16px;
        color: {COLORS['text_primary']};
    }}
    
    QComboBox:hover {{
        border-color: {COLORS['accent_primary']};
    }}
    
    QComboBox::drop-down {{
        border: none;
        padding-right: 10px;
    }}
    
    QComboBox QAbstractItemView {{
        background: {COLORS['bg_card']};
        border: 1px solid {COLORS['border']};
        selection-background-color: {COLORS['accent_primary']};
        color: {COLORS['text_primary']};
    }}
    
    /* ----- CHECKBOX E RADIO ----- */
    QCheckBox, QRadioButton {{
        color: {COLORS['text_primary']};
        spacing: 8px;
    }}
    
    QCheckBox::indicator, QRadioButton::indicator {{
        width: 18px;
        height: 18px;
        border: 2px solid {COLORS['border']};
        background: {COLORS['bg_input']};
        border-radius: 4px;
    }}
    
    QRadioButton::indicator {{
        border-radius: 9px;
    }}
    
    QCheckBox::indicator:checked, QRadioButton::indicator:checked {{
        background: {COLORS['accent_primary']};
        border-color: {COLORS['accent_primary']};
    }}
    
    QCheckBox::indicator:hover, QRadioButton::indicator:hover {{
        border-color: {COLORS['accent_primary']};
    }}
    
    /* ----- TABS ----- */
    QTabWidget::pane {{
        border: 1px solid {COLORS['border']};
        border-radius: 12px;
        background: {COLORS['bg_card']};
        top: -1px;
    }}
    
    QTabBar::tab {{
        background: rgba(20, 27, 70, 0.7);
        color: {COLORS['text_muted']};
        padding: 10px 20px;
        border-radius: 10px;
        margin: 4px;
        font-weight: 600;
    }}
    
    QTabBar::tab:selected {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 {COLORS['accent_primary']}, stop:1 {COLORS['accent_secondary']});
        color: #FFFFFF;
    }}
    
    QTabBar::tab:hover:!selected {{
        background: {COLORS['bg_hover']};
        color: {COLORS['text_primary']};
    }}
    
    /* ----- TABLES ----- */
    QTableWidget {{
        background: rgba(12, 16, 48, 0.9);
        alternate-background-color: rgba(18, 24, 58, 0.8);
        gridline-color: {COLORS['border']};
        border: 1px solid {COLORS['border']};
        border-radius: 10px;
        color: {COLORS['text_primary']};
    }}
    
    QTableWidget QHeaderView::section {{
        background: rgba(24, 31, 82, 0.95);
        color: {COLORS['text_secondary']};
        font-weight: 600;
        border: none;
        padding: 10px;
    }}
    
    QTableWidget::item {{
        padding: 8px;
        border: none;
    }}
    
    QTableWidget::item:selected {{
        background: rgba(16, 185, 129, 0.3);
    }}
    
    QTableWidget::item:hover {{
        background: rgba(16, 185, 129, 0.15);
    }}
    
    /* ----- TREE WIDGET ----- */
    QTreeWidget {{
        background: {COLORS['bg_input']};
        border: 1px solid {COLORS['border']};
        border-radius: 10px;
        color: {COLORS['text_primary']};
    }}
    
    QTreeWidget::item:selected {{
        background: rgba(16, 185, 129, 0.3);
    }}
    
    QTreeWidget::item:hover {{
        background: rgba(16, 185, 129, 0.15);
    }}
    
    /* ----- SCROLLBARS ----- */
    QScrollBar:vertical {{
        background: rgba(12, 17, 48, 0.9);
        width: 12px;
        border-radius: 6px;
    }}
    
    QScrollBar::handle:vertical {{
        background: rgba(255, 255, 255, 0.15);
        border-radius: 6px;
        min-height: 30px;
    }}
    
    QScrollBar::handle:vertical:hover {{
        background: rgba(16, 185, 129, 0.4);
    }}
    
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    
    QScrollBar:horizontal {{
        background: rgba(12, 17, 48, 0.9);
        height: 12px;
        border-radius: 6px;
    }}
    
    QScrollBar::handle:horizontal {{
        background: rgba(255, 255, 255, 0.15);
        border-radius: 6px;
        min-width: 30px;
    }}
    
    QScrollBar::handle:horizontal:hover {{
        background: rgba(16, 185, 129, 0.4);
    }}
    
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        width: 0px;
    }}
    
    /* ----- SCROLL AREA ----- */
    QScrollArea {{
        border: none;
        background: transparent;
    }}
    
    /* ----- PROGRESS BAR ----- */
    QProgressBar {{
        background: {COLORS['bg_input']};
        border: 1px solid {COLORS['border']};
        border-radius: 6px;
        text-align: center;
        color: {COLORS['text_primary']};
        font-weight: 600;
    }}
    
    QProgressBar::chunk {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 {COLORS['accent_primary']}, stop:1 {COLORS['accent_secondary']});
        border-radius: 5px;
    }}
    
    /* ----- STATUS BAR ----- */
    QStatusBar {{
        background: transparent;
        color: {COLORS['text_muted']};
        border-top: 1px solid {COLORS['border']};
    }}
    
    /* ----- DIALOG ----- */
    QDialog {{
        background: {COLORS['bg_primary']};
        color: {COLORS['text_primary']};
    }}
    
    /* ----- MENU ----- */
    QMenu {{
        background: {COLORS['bg_card']};
        border: 1px solid {COLORS['border']};
        border-radius: 8px;
        padding: 4px;
    }}
    
    QMenu::item {{
        padding: 8px 20px;
        border-radius: 6px;
    }}
    
    QMenu::item:selected {{
        background: {COLORS['accent_primary']};
        color: #FFFFFF;
    }}
    
    /* ----- TOOLTIP ----- */
    QToolTip {{
        background: {COLORS['bg_card']};
        color: {COLORS['text_primary']};
        border: 1px solid {COLORS['border']};
        border-radius: 6px;
        padding: 6px 10px;
    }}
    """
    
    app.setStyleSheet(global_style)
