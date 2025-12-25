#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Consulta360 — App de consultas (CPF, CNPJ, Telefone) em PyQt6

UI moderna, com transições suaves, validação (inclui DV de CPF/CNPJ),
checkbox de base legal obrigatória e armazenamento seguro do token em QSettings.

Dependências:
    pip install PyQt6 requests

Execução:
    python consulta360_pyqt.py

⚠️ Uso responsável e base legal
Este app é um exemplo educacional. Consultas a CPF/CNPJ/telefone lidam com dados pessoais.
Use apenas com autorização/base legal. Você é responsável por conformidade e segurança dos dados.
"""
from __future__ import annotations

import json
import os
import sys
import time
import threading
from dataclasses import dataclass
from typing import Any, Dict, Optional
from datetime import datetime, date

import requests
from PyQt6 import QtCore, QtGui, QtWidgets

APP_ORG = "Consulta360"
APP_NAME = "Consulta360"

OWNDATA_DEFAULT_BASE = "https://owndata.zip/OwnData/api.php"

# ------------------------------ Utilitários ------------------------------- #

def only_digits(s: str) -> str:
    return "".join(ch for ch in (s or "") if ch.isdigit())


def mask_cpf(s: str) -> str:
    d = only_digits(s)[:11]
    out = d
    if len(d) > 3:
        out = f"{d[:3]}.{d[3:]}"
    if len(d) > 6:
        out = f"{d[:3]}.{d[3:6]}.{d[6:]}"
    if len(d) > 9:
        out = f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:11]}"
    return out


def mask_cnpj(s: str) -> str:
    d = only_digits(s)[:14]
    out = d
    if len(d) > 2:
        out = f"{d[:2]}.{d[2:]}"
    if len(d) > 5:
        out = f"{d[:2]}.{d[2:5]}.{d[5:]}"
    if len(d) > 8:
        out = f"{d[:2]}.{d[2:5]}.{d[5:8]}/{d[8:]}"
    if len(d) > 12:
        out = f"{d[:2]}.{d[2:5]}.{d[5:8]}/{d[8:12]}-{d[12:14]}"
    return out


def mask_phone(s: str) -> str:
    d = only_digits(s)[:11]
    if len(d) <= 10:
        # (11) 1234-5678
        if len(d) >= 2:
            out = f"({d[:2]}) {d[2:]}"
        else:
            out = d
        if len(d) > 6:
            out = f"({d[:2]}) {d[2:6]}-{d[6:10]}"
        return out
    # 11 dígitos: (11) 91234-5678
    out = f"({d[:2]}) {d[2:7]}-{d[7:11]}"
    return out


# DV CPF

def validate_cpf(num: str) -> bool:
    d = only_digits(num)
    if len(d) != 11 or len(set(d)) == 1:
        return False
    def dv_calc(n: str) -> int:
        s = sum(int(n[i]) * (len(n) + 1 - i) for i in range(len(n)))
        r = (s * 10) % 11
        return 0 if r == 10 else r
    dv1 = dv_calc(d[:9])
    dv2 = dv_calc(d[:10])
    return dv1 == int(d[9]) and dv2 == int(d[10])


# DV CNPJ

def validate_cnpj(num: str) -> bool:
    d = only_digits(num)
    if len(d) != 14 or len(set(d)) == 1:
        return False
    def dv_calc(n: str, weights: list[int]) -> int:
        s = sum(int(n[i]) * weights[i] for i in range(len(n)))
        r = s % 11
        return 0 if r < 2 else 11 - r
    w1 = [5,4,3,2,9,8,7,6,5,4,3,2]
    w2 = [6,5,4,3,2,9,8,7,6,5,4,3,2]
    dv1 = dv_calc(d[:12], w1)
    dv2 = dv_calc(d[:13], w2)
    return dv1 == int(d[12]) and dv2 == int(d[13])


@dataclass
class QueryResult:
    ok: bool
    modulo: str
    consulta: str
    data: Any
    cached: bool = False
    error: Optional[str] = None


# ---------------------------- Cliente da API ------------------------------ #

class APIClient:
    def __init__(self, base_url: str, token: str, timeout: int = 20):
        self.base_url = base_url.rstrip(" ")
        self.token = token
        self.timeout = timeout
        self._cache: Dict[str, tuple[float, Any]] = {}
        self._ttl = 60 * 5  # 5 minutos

    def _key(self, modulo: str, consulta: str) -> str:
        return f"{modulo}:{consulta}"

    def _get_cached(self, modulo: str, consulta: str) -> Optional[Any]:
        k = self._key(modulo, consulta)
        item = self._cache.get(k)
        if not item:
            return None
        ts, payload = item
        if (time.time() - ts) <= self._ttl:
            return payload
        self._cache.pop(k, None)
        return None

    def _set_cache(self, modulo: str, consulta: str, payload: Any):
        self._cache[self._key(modulo, consulta)] = (time.time(), payload)

    def query(self, modulo: str, consulta: str, legal_basis: bool = False) -> QueryResult:
        if not self.token:
            return QueryResult(False, modulo, consulta, None, error="Token não configurado")
        modulo = (modulo or "").lower()
        if modulo not in {"cpf", "cnpj", "phone"}:
            return QueryResult(False, modulo, consulta, None, error="Módulo inválido: use cpf, cnpj ou phone")

        # Cache
        cached = self._get_cached(modulo, consulta)
        if cached is not None:
            return QueryResult(True, modulo, consulta, cached, cached=True)

        params = {
            "token": self.token,
            "modulo": modulo,
            "consulta": consulta,
        }
        headers = {}
        if legal_basis:
            headers["X-Legal-Basis"] = "yes"

        try:
            r = requests.get(self.base_url, params=params, headers=headers, timeout=self.timeout)
            r.raise_for_status()
            text = r.text
            try:
                data = r.json()
            except Exception:
                data = {"raw": text}
            self._set_cache(modulo, consulta, data)
            return QueryResult(True, modulo, consulta, data)
        except requests.RequestException as e:
            return QueryResult(False, modulo, consulta, None, error=str(e))


# ---------------------------- Worker (Thread) ----------------------------- #

class QueryWorker(QtCore.QObject):
    finished = QtCore.pyqtSignal(QueryResult)

    def __init__(self, client: APIClient, modulo: str, consulta: str, legal_basis: bool):
        super().__init__()
        self.client = client
        self.modulo = modulo
        self.consulta = consulta
        self.legal_basis = legal_basis

    @QtCore.pyqtSlot()
    def run(self):
        res = self.client.query(self.modulo, self.consulta, self.legal_basis)
        self.finished.emit(res)


# ----------------------------- UI Helpers -------------------------------- #

class FadeWidget(QtWidgets.QWidget):
    """Widget com efeito fade-in/out e slide usando QGraphicsOpacityEffect."""
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Efeito de opacidade
        self._opacity_effect = QtWidgets.QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self._opacity_effect)
        
        # Animação de opacidade
        self._opacity_anim = QtCore.QPropertyAnimation(self._opacity_effect, b"opacity", self)
        self._opacity_anim.setDuration(400)
        self._opacity_anim.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        
        # Animação de posição para slide effect
        self._slide_anim = QtCore.QPropertyAnimation(self, b"pos", self)
        self._slide_anim.setDuration(400)
        self._slide_anim.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        
        # Grupo de animações paralelas
        self._anim_group = QtCore.QParallelAnimationGroup(self)
        self._anim_group.addAnimation(self._opacity_anim)
        self._anim_group.addAnimation(self._slide_anim)

    def fade_in(self):
        """Fade in com efeito slide suave"""
        self._anim_group.stop()
        
        # Configurar valores iniciais
        self._opacity_effect.setOpacity(0.0)
        start_pos = self.pos()
        slide_start = QtCore.QPoint(start_pos.x(), start_pos.y() + 20)
        self.move(slide_start)
        
        # Configurar animações
        self._opacity_anim.setStartValue(0.0)
        self._opacity_anim.setEndValue(1.0)
        
        self._slide_anim.setStartValue(slide_start)
        self._slide_anim.setEndValue(start_pos)
        
        # Iniciar animação
        self._anim_group.start()
    
    def fade_out(self):
        """Fade out com efeito slide suave"""
        self._anim_group.stop()
        
        # Configurar valores finais
        start_pos = self.pos()
        slide_end = QtCore.QPoint(start_pos.x(), start_pos.y() - 20)
        
        # Configurar animações
        self._opacity_anim.setStartValue(self._opacity_effect.opacity())
        self._opacity_anim.setEndValue(0.0)
        
        self._slide_anim.setStartValue(start_pos)
        self._slide_anim.setEndValue(slide_end)
        
        # Iniciar animação
        self._anim_group.start()


def set_modern_dark_theme(app: QtWidgets.QApplication):
    """Aplicar um tema dark vibrante inspirado em dashboards de vendas"""
    app.setStyle("Fusion")
    
    # Paleta vibrante focada em crescimento e conversões
    THEME_COLORS = {
        "background": "#040111",
        "background_gradient": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #060320, stop:0.45 #0c1038, stop:1 #140b3c)",
        "card_bg": "#101538",
        "card_gradient": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #121a44, stop:1 #101233)",
        "highlight": "#FF6B9A",
        "highlight_alt": "#FFB347",
        "focus": "#7C5CFF",
        "text_primary": "#F6F7FF",
        "text_secondary": "#C5C7E6",
        "muted": "#7A7FAD",
        "border": "#272C5A",
        "input_bg": "#0C1030",
        "input_border": "#2F3570",
        "button_secondary": "#141B46",
        "hover_bg": "#1D2454",
        "table_header": "#181F52",
        "table_row_alt": "#101538"
    }
    
    # Configurar palette base
    palette = QtGui.QPalette()
    palette.setColor(QtGui.QPalette.ColorRole.Window, QtGui.QColor("#090F3A"))
    palette.setColor(QtGui.QPalette.ColorRole.WindowText, QtGui.QColor(THEME_COLORS["text_primary"]))
    palette.setColor(QtGui.QPalette.ColorRole.Base, QtGui.QColor("#0A1029"))
    palette.setColor(QtGui.QPalette.ColorRole.AlternateBase, QtGui.QColor(THEME_COLORS["table_row_alt"]))
    palette.setColor(QtGui.QPalette.ColorRole.Text, QtGui.QColor(THEME_COLORS["text_primary"]))
    palette.setColor(QtGui.QPalette.ColorRole.Button, QtGui.QColor(THEME_COLORS["card_bg"]))
    palette.setColor(QtGui.QPalette.ColorRole.ButtonText, QtGui.QColor(THEME_COLORS["text_primary"]))
    palette.setColor(QtGui.QPalette.ColorRole.Highlight, QtGui.QColor(THEME_COLORS["highlight"]))
    palette.setColor(QtGui.QPalette.ColorRole.HighlightedText, QtGui.QColor("#120C24"))
    app.setPalette(palette)
    
    # CSS global para toda a aplicação
    global_style = f"""
    /* Fonte base com peso comercial */
    * {{
        font-family: 'Inter', 'Segoe UI', 'Roboto', sans-serif;
        font-size: 13px;
        font-weight: 400;
        letter-spacing: 0.1px;
    }}
    
    QMainWindow {{
        background: {THEME_COLORS['background_gradient']};
        color: {THEME_COLORS['text_primary']};
    }}
    
    /* Cards principais com brilho de vitrine */
    QFrame[class="card"] {{
        background: {THEME_COLORS['card_gradient']};
        border: 1px solid rgba(255, 255, 255, 0.04);
        border-radius: 16px;
        box-shadow: 0 18px 42px rgba(8, 0, 41, 0.45);
    }}
    
    QLabel {{
        color: {THEME_COLORS['text_primary']};
    }}
    
    QLabel[class="subtitle"] {{
        color: {THEME_COLORS['text_secondary']};
        font-size: 14px;
    }}
    
    /* Botões primários com gradiente neon */
    QPushButton[class="primary"] {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {THEME_COLORS['highlight']}, stop:1 {THEME_COLORS['highlight_alt']});
        color: #16072E;
        border: none;
        border-radius: 10px;
        padding: 10px 22px;
        font-weight: 700;
        font-size: 14px;
        letter-spacing: 0.4px;
        transition: all 0.25s ease;
        box-shadow: 0 12px 26px rgba(255, 107, 154, 0.35);
    }}
    
    QPushButton[class="primary"]:hover {{
        transform: translateY(-2px) scale(1.01);
        box-shadow: 0 16px 34px rgba(255, 146, 120, 0.4);
    }}
    
    QPushButton[class="primary"]:pressed {{
        transform: translateY(0px) scale(0.98);
        box-shadow: 0 8px 18px rgba(255, 107, 154, 0.28);
    }}
    
    /* Botões secundários estilo ghost */
    QPushButton[class="secondary"] {{
        background-color: {THEME_COLORS['button_secondary']};
        border: 1px solid rgba(255, 255, 255, 0.16);
        color: {THEME_COLORS['text_primary']};
        border-radius: 10px;
        padding: 10px 20px;
        font-weight: 600;
        transition: all 0.25s ease;
    }}
    
    QPushButton[class="secondary"]:hover {{
        border-color: {THEME_COLORS['highlight']};
        color: {THEME_COLORS['highlight']};
        box-shadow: 0 12px 24px rgba(124, 92, 255, 0.25);
        transform: translateY(-2px);
    }}
    
    QPushButton[class="secondary"]:pressed {{
        transform: translateY(0px) scale(0.99);
    }}
    
    QPushButton {{
        background-color: transparent;
        border-radius: 8px;
        font-weight: 500;
        transition: all 0.2s ease;
        color: {THEME_COLORS['text_primary']};
    }}
    
    QPushButton:hover {{
        background-color: rgba(255, 255, 255, 0.06);
    }}
    
    QPushButton:pressed {{
        transform: scale(0.97);
    }}
    
    /* Campos de formulário premium */
    QLineEdit {{
        background-color: {THEME_COLORS['input_bg']};
        border: 1px solid {THEME_COLORS['input_border']};
        border-radius: 12px;
        color: {THEME_COLORS['text_primary']};
        padding: 10px 18px;
        font-size: 14px;
        transition: all 0.22s ease;
    }}
    
    QLineEdit:focus {{
        border: 1px solid {THEME_COLORS['highlight']};
        box-shadow: 0 0 0 4px rgba(255, 107, 154, 0.16);
        background-color: rgba(16, 19, 60, 0.96);
    }}
    
    QLineEdit::placeholder {{
        color: {THEME_COLORS['muted']};
    }}
    
    /* Inputs auxiliares */
    QPlainTextEdit, QTreeWidget {{
        background-color: rgba(9, 16, 55, 0.85);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 8px;
        color: {THEME_COLORS['text_primary']};
    }}
    
    /* Radio buttons e checkboxes */
    QRadioButton, QCheckBox {{
        color: {THEME_COLORS['text_primary']};
        font-weight: 600;
        padding: 4px 10px;
    }}
    
    QRadioButton:hover, QCheckBox:hover {{
        color: {THEME_COLORS['highlight']};
    }}
    
    QRadioButton::indicator, QCheckBox::indicator {{
        width: 18px;
        height: 18px;
        border-radius: 9px;
        border: 2px solid rgba(255, 255, 255, 0.18);
        background: rgba(14, 20, 60, 0.9);
        transition: all 0.2s ease;
    }}
    
    QRadioButton::indicator:checked, QCheckBox::indicator:checked {{
        border-color: {THEME_COLORS['highlight']};
        background: qradialgradient(cx:0.5, cy:0.5, radius:0.6, stop:0 {THEME_COLORS['highlight']}, stop:1 rgba(255, 186, 71, 0.55));
        box-shadow: 0 0 0 4px rgba(255, 107, 154, 0.18);
    }}
    
    /* Tabs estilo pill */
    QTabWidget::pane {{
        border: 1px solid rgba(255, 255, 255, 0.04);
        border-radius: 16px;
        background: rgba(10, 12, 42, 0.8);
    }}
    
    QTabBar::tab {{
        background: rgba(20, 24, 64, 0.65);
        color: {THEME_COLORS['muted']};
        padding: 10px 18px;
        border-radius: 14px;
        margin: 6px;
        font-weight: 600;
        letter-spacing: 0.2px;
        transition: all 0.2s ease;
    }}
    
    QTabBar::tab:selected {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {THEME_COLORS['highlight']}, stop:1 {THEME_COLORS['highlight_alt']});
        color: #16072E;
        box-shadow: 0 10px 24px rgba(255, 107, 154, 0.28);
        transform: scale(1.05);
    }}
    
    QTabBar::tab:hover:!selected {{
        color: {THEME_COLORS['text_primary']};
        background: rgba(34, 41, 95, 0.85);
    }}
    
    /* Tabelas */
    QTableWidget {{
        background: rgba(12, 16, 48, 0.86);
        alternate-background-color: rgba(18, 24, 58, 0.8);
        gridline-color: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.04);
        border-radius: 12px;
        color: {THEME_COLORS['text_primary']};
    }}
    
    QTableWidget QHeaderView::section {{
        background: rgba(24, 31, 82, 0.95);
        color: {THEME_COLORS['text_secondary']};
        font-weight: 600;
        border: none;
        padding: 10px 12px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}
    
    QTableWidget::item {{
        padding: 10px 12px;
        border: none;
        transition: background-color 0.15s ease;
    }}
    
    QTableWidget::item:selected {{
        background: rgba(124, 92, 255, 0.28);
    }}
    
    QTableWidget::item:hover {{
        background: rgba(255, 107, 154, 0.12);
    }}
    
    /* Scrollbars */
    QScrollBar:vertical {{
        background: rgba(12, 17, 48, 0.9);
        border-radius: 8px;
        width: 12px;
    }}
    
    QScrollBar::handle:vertical {{
        background: rgba(255, 255, 255, 0.12);
        border-radius: 8px;
        min-height: 24px;
    }}
    
    QScrollBar::handle:vertical:hover {{
        background: rgba(255, 107, 154, 0.35);
    }}
    
    QScrollBar::add-line, QScrollBar::sub-line {{
        height: 0px;
        background: transparent;
    }}
    
    QStatusBar {{
        background: transparent;
        color: {THEME_COLORS['muted']};
        border-top: 1px solid rgba(255, 255, 255, 0.06);
    }}
    
    QDialog {{
        background: {THEME_COLORS['background_gradient']};
        color: {THEME_COLORS['text_primary']};
    }}
    """
    
    app.setStyleSheet(global_style)


def json_to_tree(widget: QtWidgets.QTreeWidget, data: Any):
    widget.clear()
    widget.setHeaderLabels(["Chave", "Valor"])

    def add_items(parent: QtWidgets.QTreeWidgetItem, value: Any, key: str = "raiz"):
        if isinstance(value, dict):
            node = QtWidgets.QTreeWidgetItem([str(key), "{…}"])
            parent.addChild(node)
            for k, v in value.items():
                add_items(node, v, str(k))
        elif isinstance(value, list):
            node = QtWidgets.QTreeWidgetItem([str(key), f"[{len(value)}]"])
            parent.addChild(node)
            for i, v in enumerate(value):
                add_items(node, v, str(i))
        else:
            node = QtWidgets.QTreeWidgetItem([str(key), str(value)])
            parent.addChild(node)

    root = QtWidgets.QTreeWidgetItem(["Resposta", ""])
    widget.addTopLevelItem(root)
    add_items(root, data)
    widget.expandToDepth(1)


# ---------------------------- UI util avançado ---------------------------- #

class Badge(QtWidgets.QLabel):
    """Badge colorida para destacar informações importantes"""
    def __init__(self, text: str, style: str = "default"):
        super().__init__(text)
        self.setProperty("class", "badge")
        
        styles = {
            "success": {"bg": "#064e3b", "text": "#a7f3d0", "border": "#065f46"},
            "warning": {"bg": "#92400e", "text": "#fde68a", "border": "#b45309"},
            "error": {"bg": "#7f1d1d", "text": "#fca5a5", "border": "#991b1b"},
            "info": {"bg": "#1e3a8a", "text": "#bfdbfe", "border": "#1d4ed8"},
            "neutral": {"bg": "#374151", "text": "#d1d5db", "border": "#4b5563"},
            "default": {"bg": "#1f2937", "text": "#e5e7eb", "border": "#374151"}
        }
        
        color_scheme = styles.get(style, styles["default"])
        
        self.setStyleSheet(f"""
            QLabel[class="badge"] {{
                background-color: {color_scheme['bg']};
                color: {color_scheme['text']};
                border: 1px solid {color_scheme['border']};
                border-radius: 10px;
                padding: 4px 10px;
                font-size: 11px;
                font-weight: 600;
                text-align: center;
            }}
        """)
        
        # Ajustar tamanho automaticamente
        self.setFixedHeight(24)
        self.adjustSize()


class StatusChip(QtWidgets.QLabel):
    """Chip de status estilizado para mostrar informações como token configurado"""
    def __init__(self, text: str, status: str = "success"):
        super().__init__(text)
        self.setProperty("class", "status-chip")
        
        if status == "success":
            bg_color = "#064e3b"  # green-900
            text_color = "#a7f3d0"  # green-200
            border_color = "#065f46"  # green-800
        elif status == "warning":
            bg_color = "#92400e"  # amber-800
            text_color = "#fde68a"  # amber-200
            border_color = "#b45309"  # amber-700
        else:  # error
            bg_color = "#7f1d1d"  # red-900
            text_color = "#fca5a5"  # red-300
            border_color = "#991b1b"  # red-800
            
        self.setStyleSheet(f"""
            QLabel[class="status-chip"] {{
                background-color: {bg_color};
                color: {text_color};
                border: 1px solid {border_color};
                border-radius: 12px;
                padding: 4px 12px;
                font-size: 12px;
                font-weight: 500;
            }}
        """)


class TagLabel(QtWidgets.QLabel):
    def __init__(self, text: str, fg="#c7f9cc", bg="#064e3b"):
        super().__init__(text)
        self.setStyleSheet(
            f"padding:2px 8px; border-radius:10px; color:{fg}; background:{bg}; font-size:11px;"
        )


def fmt_cpf(d: str) -> str:
    d = only_digits(d)
    if len(d) == 11:
        return f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}"
    return d


def fmt_cnpj(d: str) -> str:
    d = only_digits(d)
    if len(d) == 14:
        return f"{d[:2]}.{d[2:5]}.{d[5:8]}/{d[8:12]}-{d[12:]}"
    return d


def fmt_phone_br(d: str) -> str:
    d = only_digits(d)
    if len(d) == 11:
        return f"({d[:2]}) {d[2:7]}-{d[7:]}"
    if len(d) == 10:
        return f"({d[:2]}) {d[2:6]}-{d[6:]}"
    return d


def parse_date_any(s: str) -> Optional[date]:
    if not s:
        return None
    # Tenta vários formatos comuns
    for fmt in ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%d/%m/%Y"):
        try:
            return datetime.strptime(s[:19], fmt).date()
        except Exception:
            pass
    # ISO parcial (ex.: 2021-06-10T13:56:45.000Z)
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).date()
    except Exception:
        return None


def fmt_date_br(s: str) -> str:
    dt = parse_date_any(s)
    return dt.strftime("%d/%m/%Y") if dt else (s or "")


def age_from_date_str(s: str) -> Optional[int]:
    dt = parse_date_any(s)
    if not dt:
        return None
    today = date.today()
    years = today.year - dt.year - ((today.month, today.day) < (dt.month, dt.day))
    return max(0, years)


def build_table(headers: list[str], rows: list[list[str]]) -> QtWidgets.QTableWidget:
    table = QtWidgets.QTableWidget(len(rows), len(headers))
    table.setAlternatingRowColors(True)
    table.setHorizontalHeaderLabels(headers)
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            item = QtWidgets.QTableWidgetItem(str(val))
            item.setFlags(item.flags() ^ QtCore.Qt.ItemFlag.ItemIsEditable)
            table.setItem(r, c, item)
    table.horizontalHeader().setStretchLastSection(True)
    table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
    # O estilo será aplicado pelo tema global
    return table


def make_card(title: str, inner: QtWidgets.QWidget | QtWidgets.QLayout) -> QtWidgets.QFrame:
    frame = QtWidgets.QFrame()
    frame.setProperty("class", "card")
    lay = QtWidgets.QVBoxLayout(frame)
    lay.setContentsMargins(20, 20, 20, 20)
    lay.setSpacing(14)
    
    # Header do card com título estilizado
    h = QtWidgets.QHBoxLayout()
    lbl = QtWidgets.QLabel(f"<b>{title}</b>")
    lbl.setStyleSheet("font-size: 17px; font-weight: 700; color: #F6F7FF; text-transform: uppercase; letter-spacing: 0.6px;")
    h.addWidget(lbl)
    h.addStretch(1)
    lay.addLayout(h)
    
    if isinstance(inner, QtWidgets.QLayout):
        lay.addLayout(inner)
    else:
        lay.addWidget(inner)
    return frame

# ------------------------------- Main UI --------------------------------- #

class SettingsDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configurações — Consulta360")
        self.resize(520, 240)
        layout = QtWidgets.QFormLayout(self)

        self.base_edit = QtWidgets.QLineEdit(OWNDATA_DEFAULT_BASE)
        self.token_edit = QtWidgets.QLineEdit()
        self.token_edit.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password)

        layout.addRow("Base URL:", self.base_edit)
        layout.addRow("Token:", self.token_edit)

        btns = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.StandardButton.Save |
            QtWidgets.QDialogButtonBox.StandardButton.Cancel
        )
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)

        # Carregar de QSettings
        s = QtCore.QSettings(APP_ORG, APP_NAME)
        self.base_edit.setText(s.value("base_url", OWNDATA_DEFAULT_BASE))
        self.token_edit.setText(s.value("token", os.getenv("OWNDATA_TOKEN", "")))

    def get_values(self) -> tuple[str, str]:
        return self.base_edit.text().strip(), self.token_edit.text().strip()


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Consulta360 — Sistema de Consultas Moderno")
        self.resize(1100, 720)
        self.setMinimumSize(900, 600)

        # State / settings
        s = QtCore.QSettings(APP_ORG, APP_NAME)
        base_url = s.value("base_url", OWNDATA_DEFAULT_BASE)
        token = s.value("token", os.getenv("OWNDATA_TOKEN", ""))
        self.client = APIClient(base_url, token)

        # Central widget
        cw = QtWidgets.QWidget()
        self.setCentralWidget(cw)
        root = QtWidgets.QVBoxLayout(cw)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(20)

        # Header premium estilo hero
        header_container = QtWidgets.QFrame()
        header_container.setProperty("class", "card")
        header_container.setStyleSheet("""
            QFrame[class="card"] {
                padding: 0px;
                border-radius: 24px;
                border: 2px solid rgba(46, 199, 169, 0.25);
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(14, 24, 76, 1), stop:0.4 rgba(24, 14, 66, 0.98), stop:1 rgba(46, 199, 169, 0.08));
                box-shadow: 0 8px 32px rgba(46, 199, 169, 0.15);
            }
        """)
        hero_layout = QtWidgets.QHBoxLayout(header_container)
        hero_layout.setContentsMargins(24, 20, 24, 20)
        hero_layout.setSpacing(24)

        # Coluna esquerda (mensagem e CTA)
        hero_left = QtWidgets.QVBoxLayout()
        hero_left.setSpacing(12)

        promo_container = QtWidgets.QHBoxLayout()
        promo_container.setSpacing(10)
        hero_badge = Badge("🔥 NOVO: Painel Turbo de Vendas", "success")
        promo_container.addWidget(hero_badge)
        limited_badge = QtWidgets.QLabel("⚡ Acesso limitado")
        limited_badge.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 rgba(255, 107, 107, 0.85), stop:1 rgba(255, 159, 64, 0.85));
            color: #FFFFFF;
            border: 1px solid rgba(255, 107, 107, 0.6);
            border-radius: 12px;
            padding: 5px 12px;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        """)
        promo_container.addWidget(limited_badge)
        promo_container.addStretch(1)
        hero_left.addLayout(promo_container)

        hero_title = QtWidgets.QLabel("Transforme <span style='color: #2EC7A9; text-decoration: underline;'>dados em dinheiro</span> com o painel mais rápido do mercado")
        hero_title.setWordWrap(True)
        hero_title.setTextFormat(QtCore.Qt.TextFormat.RichText)
        hero_title.setStyleSheet("""
            font-size: 26px;
            font-weight: 900;
            line-height: 1.35;
            color: #FFFFFF;
            margin-bottom: 6px;
            letter-spacing: -0.5px;
        """)
        hero_left.addWidget(hero_title)

        hero_subtitle = QtWidgets.QLabel(
            "📈 Qualifique leads em 12 segundos • 🛡️ Evite fraudes antes de acontecer • 💰 Feche 3x mais rápido"
        )
        hero_subtitle.setWordWrap(True)
        hero_subtitle.setStyleSheet("""
            font-size: 14px;
            font-weight: 600;
            line-height: 1.6;
            color: #B8E5DC;
            padding: 4px 0;
        """)
        hero_left.addWidget(hero_subtitle)

        cta_row = QtWidgets.QHBoxLayout()
        cta_row.setSpacing(10)

        self.hero_cta_btn = QtWidgets.QPushButton("🚀 Ativar meu painel agora")
        self.hero_cta_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(46, 199, 169, 1), stop:1 rgba(34, 176, 148, 1));
                color: #0E1116;
                border: 2px solid rgba(46, 199, 169, 0.4);
                border-radius: 12px;
                padding: 12px 24px;
                font-size: 15px;
                font-weight: 800;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(56, 219, 189, 1), stop:1 rgba(46, 199, 169, 1));
                border: 2px solid rgba(56, 219, 189, 0.6);
            }
            QPushButton:pressed {
                background: rgba(34, 176, 148, 1);
            }
        """)
        self.hero_cta_btn.setMinimumWidth(200)
        self.hero_cta_btn.setMaximumWidth(280)
        self.hero_cta_btn.setMinimumHeight(48)
        self.hero_cta_btn.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self.hero_cta_btn.clicked.connect(self.focus_search)
        cta_row.addWidget(self.hero_cta_btn)

        self.hero_demo_btn = QtWidgets.QPushButton("📊 Ver demonstração")
        self.hero_demo_btn.setStyleSheet("""
            QPushButton {
                background: rgba(20, 28, 68, 0.7);
                color: #E6EAF2;
                border: 2px solid rgba(148, 163, 184, 0.3);
                border-radius: 12px;
                padding: 12px 20px;
                font-size: 14px;
                font-weight: 700;
            }
            QPushButton:hover {
                background: rgba(30, 38, 78, 0.9);
                border: 2px solid rgba(148, 163, 184, 0.5);
                color: #FFFFFF;
            }
        """)
        self.hero_demo_btn.setMinimumWidth(160)
        self.hero_demo_btn.setMaximumWidth(220)
        self.hero_demo_btn.setMinimumHeight(48)
        self.hero_demo_btn.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self.hero_demo_btn.clicked.connect(self.open_settings)
        cta_row.addWidget(self.hero_demo_btn)
        cta_row.addStretch(1)

        hero_left.addLayout(cta_row)

        trust_container = QtWidgets.QHBoxLayout()
        trust_container.setSpacing(8)
        trust_icon = QtWidgets.QLabel("🔒")
        trust_icon.setStyleSheet("font-size: 16px;")
        trust_container.addWidget(trust_icon)
        trust_label = QtWidgets.QLabel("<b>100% em conformidade com LGPD</b> • Dados atualizados em tempo real")
        trust_label.setTextFormat(QtCore.Qt.TextFormat.RichText)
        trust_label.setStyleSheet("color: #B8E5DC; font-size: 12px; font-weight: 500;")
        trust_container.addWidget(trust_label)
        trust_container.addStretch(1)
        hero_left.addLayout(trust_container)

        legal_row = QtWidgets.QHBoxLayout()
        legal_row.setSpacing(6)
        legal_icon = QtWidgets.QLabel("📄")
        legal_icon.setStyleSheet("font-size: 16px;")
        legal_row.addWidget(legal_icon, 0, QtCore.Qt.AlignmentFlag.AlignTop)

        self.legal_checkbox = QtWidgets.QCheckBox("Declaro que possuo base legal/autorização para cada consulta realizada")
        self.legal_checkbox.setStyleSheet("color: #C5C7E6; font-size: 12px; font-weight: 500;")
        legal_row.addWidget(self.legal_checkbox)
        hero_left.addLayout(legal_row)

        # Métricas rápidas
        metrics_layout = QtWidgets.QHBoxLayout()
        metrics_layout.setSpacing(18)

        def build_metric(value: str, label: str) -> QtWidgets.QFrame:
            frame = QtWidgets.QFrame()
            frame.setStyleSheet("""
                QFrame {
                    background: rgba(10, 16, 46, 0.8);
                    border: 1px solid rgba(255,255,255,0.06);
                    border-radius: 14px;
                }
            """)
            lay = QtWidgets.QVBoxLayout(frame)
            lay.setContentsMargins(16, 12, 16, 12)
            lay.setSpacing(6)
            title_lbl = QtWidgets.QLabel(value)
            title_lbl.setStyleSheet("""
                font-size: 28px;
                font-weight: 900;
                color: #2EC7A9;
                letter-spacing: -1px;
            """)
            lay.addWidget(title_lbl)
            subtitle_lbl = QtWidgets.QLabel(label)
            subtitle_lbl.setWordWrap(True)
            subtitle_lbl.setStyleSheet("""
                color: #8F95A7;
                font-size: 10px;
                text-transform: uppercase;
                letter-spacing: 1px;
                font-weight: 600;
            """)
            lay.addWidget(subtitle_lbl)
            return frame

        metrics = [
            ("+320%", "velocidade de enriquecimento"),
            ("12s", "tempo médio de resposta"),
            ("98%", "dados com validação LGPD"),
        ]
        for value, label in metrics:
            metrics_layout.addWidget(build_metric(value, label.upper()))
        metrics_layout.addStretch(1)
        hero_left.addLayout(metrics_layout)

        proof_row = QtWidgets.QHBoxLayout()
        proof_row.setSpacing(18)
        proof_badges = [
            ("👥", "<b>3.200+</b> equipes comerciais"),
            ("⭐", "<b>4.8/5</b> avaliação média"),
            ("🏆", "<b>#1</b> em velocidade"),
        ]
        for icon, text in proof_badges:
            proof_frame = QtWidgets.QFrame()
            proof_frame.setStyleSheet("""
                QFrame {
                    background: rgba(46, 199, 169, 0.08);
                    border: 1px solid rgba(46, 199, 169, 0.2);
                    border-radius: 10px;
                    padding: 6px 12px;
                }
            """)
            proof_layout = QtWidgets.QHBoxLayout(proof_frame)
            proof_layout.setContentsMargins(4, 4, 4, 4)
            proof_layout.setSpacing(6)
            icon_lbl = QtWidgets.QLabel(icon)
            icon_lbl.setStyleSheet("font-size: 14px;")
            proof_layout.addWidget(icon_lbl)
            text_lbl = QtWidgets.QLabel(text)
            text_lbl.setTextFormat(QtCore.Qt.TextFormat.RichText)
            text_lbl.setStyleSheet("color: #B8E5DC; font-size: 11px; font-weight: 600;")
            proof_layout.addWidget(text_lbl)
            proof_row.addWidget(proof_frame)
        proof_row.addStretch(2)
        hero_left.addLayout(proof_row)
        hero_left.addStretch(1)

        hero_layout.addLayout(hero_left)

        hero_right = QtWidgets.QVBoxLayout()
        hero_right.setSpacing(12)

        highlight_card = QtWidgets.QFrame()
        highlight_card.setSizePolicy(QtWidgets.QSizePolicy.Policy.Preferred, QtWidgets.QSizePolicy.Policy.Maximum)
        highlight_card.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(46, 199, 169, 0.25), stop:1 rgba(14, 45, 63, 0.5));
                border: 2px solid rgba(46, 199, 169, 0.6);
                border-radius: 20px;
                padding: 20px;
            }
        """)
        highlight_layout = QtWidgets.QVBoxLayout(highlight_card)
        highlight_layout.setContentsMargins(16, 14, 16, 14)
        highlight_layout.setSpacing(10)

        highlight_header = QtWidgets.QHBoxLayout()
        highlight_icon = QtWidgets.QLabel("🎯")
        highlight_icon.setStyleSheet("font-size: 20px;")
        highlight_header.addWidget(highlight_icon)
        highlight_title = QtWidgets.QLabel("<b>Playbook visual de qualificação</b>")
        highlight_title.setTextFormat(QtCore.Qt.TextFormat.RichText)
        highlight_title.setStyleSheet("font-size: 15px; font-weight: 700; color: #FFFFFF;")
        highlight_header.addWidget(highlight_title)
        highlight_header.addStretch(1)
        highlight_layout.addLayout(highlight_header)

        for bullet in (
            "Priorize leads com score alto automático",
            "Combine dados oficiais + sinais sociais",
            "Receba recomendações em tempo real",
        ):
            bullet_lbl = QtWidgets.QLabel(f"• {bullet}")
            bullet_lbl.setWordWrap(True)
            bullet_lbl.setStyleSheet("color: #CFF9F0; font-size: 11px; font-weight: 500;")
            highlight_layout.addWidget(bullet_lbl)

        hero_right.addWidget(highlight_card)

        growth_card = QtWidgets.QFrame()
        growth_card.setSizePolicy(QtWidgets.QSizePolicy.Policy.Preferred, QtWidgets.QSizePolicy.Policy.Maximum)
        growth_card.setStyleSheet("""
            QFrame {
                background: rgba(15, 21, 60, 0.72);
                border: 1px solid rgba(255,255,255,0.08);
                border-radius: 18px;
                padding: 18px;
            }
        """)
        growth_layout = QtWidgets.QVBoxLayout(growth_card)
        growth_layout.setContentsMargins(14, 12, 14, 12)
        growth_layout.setSpacing(6)
        growth_title = QtWidgets.QLabel("Pipeline aquecido")
        growth_title.setStyleSheet("font-size: 13px; font-weight: 700; color: #F6F7FF;")
        growth_layout.addWidget(growth_title)
        growth_desc = QtWidgets.QLabel("Veja quem está pronto para fechar na semana.")
        growth_desc.setWordWrap(True)
        growth_desc.setStyleSheet("color: #C5C7E6; font-size: 11px;")
        growth_layout.addWidget(growth_desc)

        sparkline = QtWidgets.QLabel()
        sparkline.setFixedHeight(70)
        sparkline.setStyleSheet("background: qlineargradient(x1:0, y1:1, x2:1, y2:0, stop:0 rgba(46,199,169,0.05), stop:1 rgba(46,199,169,0.28)); border-radius: 12px;")
        growth_layout.addWidget(sparkline)

        hero_right.addWidget(growth_card)
        hero_right.addStretch(1)

        hero_layout.addLayout(hero_right)
        hero_layout.setStretch(0, 3)
        hero_layout.setStretch(1, 2)

        root.addWidget(header_container)
        root.addSpacing(18)

        # Cartão de busca premium
        search_card = QtWidgets.QFrame()
        search_card.setProperty("class", "card")
        search_card.setStyleSheet("""
            QFrame[class="card"] {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(20, 28, 68, 0.98), stop:1 rgba(14, 20, 48, 0.95));
                border: 2px solid rgba(46, 199, 169, 0.15);
                border-radius: 20px;
            }
        """)
        search_layout = QtWidgets.QVBoxLayout(search_card)
        search_layout.setContentsMargins(24, 20, 24, 20)
        search_layout.setSpacing(16)

        search_header = QtWidgets.QHBoxLayout()
        search_header.setSpacing(10)

        title_box = QtWidgets.QVBoxLayout()
        title_box.setSpacing(8)
        search_title = QtWidgets.QLabel("🚀 <span style='color: #2EC7A9;'>Enriqueça leads</span> e feche vendas em segundos")
        search_title.setTextFormat(QtCore.Qt.TextFormat.RichText)
        search_title.setStyleSheet("font-size: 20px; font-weight: 800; color: #FFFFFF; letter-spacing: -0.3px;")
        title_box.addWidget(search_title)
        search_subtitle = QtWidgets.QLabel("⚡ Insira CPF, CNPJ ou telefone e receba um <b>painel completo</b> com insights de vendas, scoring de risco e sugestões de abordagem.")
        search_subtitle.setTextFormat(QtCore.Qt.TextFormat.RichText)
        search_subtitle.setStyleSheet("color: #B8C5D0; font-size: 13px; font-weight: 500; line-height: 1.5;")
        search_subtitle.setWordWrap(True)
        title_box.addWidget(search_subtitle)
        search_header.addLayout(title_box, 1)

        self.token_status_chip = StatusChip("Token: Não configurado", "warning")
        search_header.addWidget(self.token_status_chip, 0, QtCore.Qt.AlignmentFlag.AlignTop)

        search_layout.addLayout(search_header)

        module_row = QtWidgets.QHBoxLayout()
        module_row.setSpacing(16)
        module_label = QtWidgets.QLabel("O que deseja consultar?")
        module_label.setStyleSheet("color: #8F95A7; font-size: 12px; font-weight: 600; padding-right: 6px;")
        module_row.addWidget(module_label)

        self.cpf_radio = QtWidgets.QRadioButton("CPF")
        self.cnpj_radio = QtWidgets.QRadioButton("CNPJ")
        self.phone_radio = QtWidgets.QRadioButton("Telefone")
        self.cpf_radio.setChecked(True)

        for rb in (self.cpf_radio, self.cnpj_radio, self.phone_radio):
            rb.toggled.connect(lambda _: self.update_placeholder())
            module_row.addWidget(rb)

        module_row.addStretch(1)
        search_layout.addLayout(module_row)

        controls_row = QtWidgets.QHBoxLayout()
        controls_row.setSpacing(14)

        input_container = QtWidgets.QFrame()
        input_container.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(20, 28, 58, 0.95), stop:1 rgba(26, 34, 68, 0.95));
                border: 2px solid rgba(46, 199, 169, 0.3);
                border-radius: 16px;
                min-height: 50px;
                max-height: 54px;
            }
            QFrame:focus-within {
                border: 2px solid rgba(46, 199, 169, 0.6);
            }
        """)
        input_container.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
        input_container.setMinimumWidth(320)
        input_layout = QtWidgets.QHBoxLayout(input_container)
        input_layout.setContentsMargins(16, 10, 16, 10)
        input_layout.setSpacing(10)

        search_icon = QtWidgets.QLabel("🔎")
        search_icon.setStyleSheet("font-size: 16px;")
        input_layout.addWidget(search_icon)

        self.input_edit = QtWidgets.QLineEdit()
        self.input_edit.setPlaceholderText("000.000.000-00")
        self.input_edit.setClearButtonEnabled(True)
        self.input_edit.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
        self.input_edit.setStyleSheet("""
            QLineEdit {
                background: transparent;
                border: none;
                color: #FFFFFF;
                font-size: 16px;
                font-weight: 600;
                padding: 4px;
                min-width: 200px;
            }
            QLineEdit::placeholder {
                color: rgba(184, 197, 208, 0.5);
            }
        """)
        self.input_edit.textChanged.connect(self.on_input_changed)
        input_layout.addWidget(self.input_edit, 1)

        controls_row.addWidget(input_container, 1)

        button_group = QtWidgets.QHBoxLayout()
        button_group.setSpacing(10)
        button_group.setContentsMargins(0, 0, 0, 0)

        self.query_btn = QtWidgets.QPushButton("� Consultar e qualificar")
        self.query_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(255, 107, 107, 0.95), stop:0.5 rgba(255, 159, 64, 0.95), stop:1 rgba(46, 199, 169, 0.95));
                color: #FFFFFF;
                border: 2px solid rgba(255, 159, 64, 0.4);
                border-radius: 14px;
                padding: 14px 28px;
                font-size: 15px;
                font-weight: 900;
                text-transform: uppercase;
                letter-spacing: 0.8px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(255, 117, 117, 1), stop:0.5 rgba(255, 169, 74, 1), stop:1 rgba(56, 219, 189, 1));
                border: 2px solid rgba(255, 159, 64, 0.7);
            }
            QPushButton:pressed {
                background: rgba(255, 107, 107, 1);
            }
        """)
        self.query_btn.setMinimumHeight(48)
        self.query_btn.setMaximumHeight(52)
        self.query_btn.setMinimumWidth(200)
        self.query_btn.setMaximumWidth(260)
        self.query_btn.setSizePolicy(QtWidgets.QSizePolicy.Policy.Fixed, QtWidgets.QSizePolicy.Policy.Fixed)
        self.query_btn.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self.query_btn.setDefault(True)
        self.query_btn.clicked.connect(self.on_query)
        button_group.addWidget(self.query_btn)

        self.clear_btn = QtWidgets.QPushButton("🔄 Limpar")
        self.clear_btn.setStyleSheet("""
            QPushButton {
                background: rgba(30, 38, 78, 0.6);
                color: #B8C5D0;
                border: 2px solid rgba(148, 163, 184, 0.2);
                border-radius: 14px;
                padding: 14px 20px;
                font-size: 13px;
                font-weight: 700;
            }
            QPushButton:hover {
                background: rgba(40, 48, 88, 0.8);
                border: 2px solid rgba(148, 163, 184, 0.4);
                color: #FFFFFF;
            }
        """)
        self.clear_btn.setMinimumHeight(48)
        self.clear_btn.setMaximumHeight(52)
        self.clear_btn.setMinimumWidth(110)
        self.clear_btn.setMaximumWidth(140)
        self.clear_btn.setSizePolicy(QtWidgets.QSizePolicy.Policy.Fixed, QtWidgets.QSizePolicy.Policy.Fixed)
        self.clear_btn.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self.clear_btn.clicked.connect(self.on_clear)
        button_group.addWidget(self.clear_btn)

        controls_row.addLayout(button_group, 0)

        search_layout.addLayout(controls_row)

        benefit_row = QtWidgets.QHBoxLayout()
        benefit_row.setSpacing(16)
        benefits = [
            ("✅", "<b>Validação instantânea</b> de dados"),
            ("📞", "<b>WhatsApp detectado</b> automaticamente"),
            ("🎯", "<b>Score de conversão</b> em tempo real"),
        ]
        for icon, text in benefits:
            benefit_container = QtWidgets.QHBoxLayout()
            benefit_container.setSpacing(6)
            icon_lbl = QtWidgets.QLabel(icon)
            icon_lbl.setStyleSheet("font-size: 14px;")
            benefit_container.addWidget(icon_lbl)
            text_lbl = QtWidgets.QLabel(text)
            text_lbl.setTextFormat(QtCore.Qt.TextFormat.RichText)
            text_lbl.setStyleSheet("color: #B8E5DC; font-size: 12px; font-weight: 600;")
            benefit_container.addWidget(text_lbl)
            benefit_row.addLayout(benefit_container)
        benefit_row.addStretch(1)
        search_layout.addLayout(benefit_row)

        root.addWidget(search_card)
        root.addSpacing(16)

        # Área de resultados com fade
        self.result_panel = FadeWidget()
        rlay = QtWidgets.QVBoxLayout(self.result_panel)
        rlay.setContentsMargins(12, 12, 12, 12)
        self.result_panel.setStyleSheet("border:1px solid #1f2937; border-radius:16px; background:#0b1220;")

        top_meta = QtWidgets.QHBoxLayout()
        self.meta_mod = QtWidgets.QLabel("Módulo: –")
        self.meta_val = QtWidgets.QLabel("Consulta: –")
        self.meta_cache = QtWidgets.QLabel("Cache: –")
        for w in (self.meta_mod, self.meta_val, self.meta_cache):
            w.setStyleSheet("color:#cbd5e1;")
        top_meta.addWidget(self.meta_mod)
        top_meta.addSpacing(10)
        top_meta.addWidget(self.meta_val)
        top_meta.addSpacing(10)
        top_meta.addWidget(self.meta_cache)
        top_meta.addStretch(1)

        self.copy_btn = QtWidgets.QPushButton("Copiar JSON")
        self.copy_btn.clicked.connect(self.copy_json)
        self.copy_btn.setEnabled(False)
        top_meta.addWidget(self.copy_btn)

        rlay.addLayout(top_meta)

        # Tabs redesenhadas com estilo pill
        self.tabs = QtWidgets.QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #222834;
                background-color: #161A22;
                border-radius: 8px;
                border-top-left-radius: 0px;
                border-top-right-radius: 0px;
            }
            
            QTabBar::tab {
                background-color: #12161F;
                color: #8A8F99;
                padding: 10px 20px;
                border-radius: 20px;
                margin-right: 6px;
                margin-top: 4px;
                font-weight: 500;
                font-size: 14px;
                min-width: 100px;
            }
            
            QTabBar::tab:selected {
                background-color: #2EC7A9;
                color: #0E1116;
                font-weight: 600;
            }
            
            QTabBar::tab:hover:!selected {
                background-color: #222834;
                color: #E6EAF2;
            }
            
            QTabBar {
                alignment: center;
            }
        """)

        # Painel organizado (scroll)
        self.painel = QtWidgets.QScrollArea()
        self.painel.setWidgetResizable(True)
        self.painel.setStyleSheet("""
            QScrollArea {
                background-color: #161A22;
                border: none;
            }
        """)
        self.painel_inner = QtWidgets.QWidget()
        self.painel.setWidget(self.painel_inner)
        self.painel_layout = QtWidgets.QVBoxLayout(self.painel_inner)
        self.painel_layout.setContentsMargins(16, 16, 16, 16)
        self.painel_layout.setSpacing(16)

        # Visualização em árvore
        self.tree = QtWidgets.QTreeWidget()
        self.tree.setAlternatingRowColors(True)
        
        # JSON bruto
        self.raw = QtWidgets.QPlainTextEdit()
        self.raw.setReadOnly(True)
        self.raw.setStyleSheet("""
            QPlainTextEdit {
                background-color: #161A22;
                color: #E6EAF2;
                font-family: 'Consolas', 'Monaco', monospace;
                font-size: 12px;
                line-height: 1.4;
                border: none;
            }
        """)

        self.tabs.addTab(self.painel, "Painel")
        self.tabs.addTab(self.tree, "Visualização")
        self.tabs.addTab(self.raw, "JSON bruto")

        rlay.addWidget(self.tabs)

        root.addWidget(self.result_panel, 1)

        # Status bar
        self.status = self.statusBar()
        self.status.showMessage("Pronto")

        # Atualiza states iniciais
        self.update_token_status()
        self.update_placeholder()

    # --------------------------- Slots e Lógica --------------------------- #

    def open_settings(self):
        dlg = SettingsDialog(self)
        if dlg.exec() == QtWidgets.QDialog.DialogCode.Accepted:
            base, token = dlg.get_values()
            s = QtCore.QSettings(APP_ORG, APP_NAME)
            s.setValue("base_url", base)
            s.setValue("token", token)
            self.client.base_url = base
            self.client.token = token
            self.update_token_status()

    def update_token_status(self):
        has = bool(self.client.token)
        if has:
            self.token_status_chip.setText("Token: Configurado")
            self.token_status_chip.setStyleSheet("""
                QLabel[class="status-chip"] {
                    background-color: #064e3b;
                    color: #a7f3d0;
                    border: 1px solid #065f46;
                    border-radius: 12px;
                    padding: 4px 12px;
                    font-size: 12px;
                    font-weight: 500;
                }
            """)
        else:
            self.token_status_chip.setText("Token: Não configurado")
            self.token_status_chip.setStyleSheet("""
                QLabel[class="status-chip"] {
                    background-color: #7f1d1d;
                    color: #fca5a5;
                    border: 1px solid #991b1b;
                    border-radius: 12px;
                    padding: 4px 12px;
                    font-size: 12px;
                    font-weight: 500;
                }
            """)

    def current_module(self) -> str:
        if self.cpf_radio.isChecked():
            return "cpf"
        if self.cnpj_radio.isChecked():
            return "cnpj"
        return "phone"

    def update_placeholder(self):
        m = self.current_module()
        if m == "cpf":
            self.input_edit.setPlaceholderText("000.000.000-00")
        elif m == "cnpj":
            self.input_edit.setPlaceholderText("00.000.000/0000-00")
        else:
            self.input_edit.setPlaceholderText("(11) 91234-5678")

    def focus_search(self):
        if hasattr(self, "input_edit"):
            self.input_edit.setFocus()
            self.input_edit.selectAll()
        if hasattr(self, "tabs"):
            self.tabs.setCurrentWidget(self.painel)

    def on_clear(self):
        self.input_edit.clear()
        self.tree.clear()
        self.raw.clear()
        self.copy_btn.setEnabled(False)
        self.meta_mod.setText("Módulo: –")
        self.meta_val.setText("Consulta: –")
        self.meta_cache.setText("Cache: –")

    def on_input_changed(self, _text: str):
        # Reaplicar máscara dinamicamente e manter caret no final (simplificação)
        m = self.current_module()
        t = self.input_edit.text()
        if m == "cpf":
            new = mask_cpf(t)
        elif m == "cnpj":
            new = mask_cnpj(t)
        else:
            new = mask_phone(t)
        if new != t:
            pos = self.input_edit.cursorPosition()
            self.input_edit.blockSignals(True)
            self.input_edit.setText(new)
            self.input_edit.blockSignals(False)
            self.input_edit.setCursorPosition(len(new))

        # Atualiza placeholder ao trocar módulo
        self.update_placeholder()

    def validate_input(self, modulo: str, value: str) -> Optional[str]:
        d = only_digits(value)
        if modulo == "cpf":
            if len(d) != 11 or not validate_cpf(d):
                return "CPF inválido"
        elif modulo == "cnpj":
            if len(d) != 14 or not validate_cnpj(d):
                return "CNPJ inválido"
        elif modulo == "phone":
            if len(d) not in (10, 11):
                return "Telefone inválido (use DDD e 8-9 dígitos)"
        return None

    def on_query(self):
        modulo = self.current_module()
        value_masked = self.input_edit.text()
        value_digits = only_digits(value_masked)

        if not self.legal_checkbox.isChecked():
            self.status.showMessage("Você precisa declarar base legal/autorização.", 4000)
            QtWidgets.QMessageBox.warning(self, "Base legal necessária",
                "Marque a caixa de base legal antes de consultar.")
            return

        err = self.validate_input(modulo, value_masked)
        if err:
            self.status.showMessage(err, 4000)
            QtWidgets.QMessageBox.warning(self, "Valor inválido", err)
            return

        self.query_btn.setEnabled(False)
        self.status.showMessage("Consultando…")

        # Thread
        self.thread = QtCore.QThread(self)
        self.worker = QueryWorker(self.client, modulo, value_digits, True)
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)
        self.worker.finished.connect(self.on_query_finished)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.thread.start()

    @QtCore.pyqtSlot(QueryResult)
    def on_query_finished(self, result: QueryResult):
        self.query_btn.setEnabled(True)
        if not result.ok:
            self.status.showMessage("Erro: " + (result.error or "desconhecido"), 6000)
            QtWidgets.QMessageBox.critical(self, "Erro na consulta", result.error or "Erro desconhecido")
            return

        # Atualiza metadados
        self.meta_mod.setText(f"Módulo: {result.modulo.upper()}")
        self.meta_val.setText(f"Consulta: {result.consulta}")
        self.meta_cache.setText(f"Cache: {'SIM' if result.cached else 'NÃO'}")

        # Preenche painel organizado
        self.update_painel(result.data)

        # Preenche árvore e JSON
        json_to_tree(self.tree, result.data)
        self.raw.setPlainText(json.dumps(result.data, ensure_ascii=False, indent=2))
        self.copy_btn.setEnabled(True)

        # Fade-in do painel e selecionar aba
        self.result_panel.fade_in()
        self.tabs.setCurrentWidget(self.painel)
        self.status.showMessage("Concluído")

    # ----------------------- Construção do Painel ------------------------ #
    def update_painel(self, data: Any):
        # Limpa layout atual
        while self.painel_layout.count():
            item = self.painel_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        data = data or {}
        db = data.get("DadosBasicos", {}) or {}
        situacao_cadastral = db.get("situacaoCadastral", {}) or {}

        nome = db.get("nome", "—")
        cpf = fmt_cpf(db.get("cpf", ""))
        nasc = db.get("dataNascimento", "")
        nasc_fmt = fmt_date_br(nasc)
        idade = age_from_date_str(nasc)
        sexo = db.get("sexo", "")
        cor = db.get("cor", "")
        mae = db.get("nomeMae", "")
        pai = db.get("nomePai", "")
        cns = db.get("cns", "")
        sit = situacao_cadastral.get("descricaoSituacaoCadastral", "")
        data_sit = situacao_cadastral.get("dataSituacaoCadastral", "")

        enderecos = data.get("enderecos", []) or []
        telefones = data.get("telefones", []) or []
        beneficios = data.get("beneficios", []) or []
        empresas = data.get("empresas", []) or []

        whats_count = sum(1 for t in telefones if t.get("whatsapp") is True)
        contatos_favoraveis = len(telefones)
        empresas_ativas = sum(1 for emp in empresas if not emp.get("demissao"))

        # ====================== Resumo do cadastro ====================== #
        resumo = QtWidgets.QWidget()
        rlay = QtWidgets.QVBoxLayout(resumo)
        rlay.setContentsMargins(0, 0, 0, 0)
        rlay.setSpacing(18)

        name_label = QtWidgets.QLabel(f"👤 {nome}")
        name_label.setStyleSheet("""
            font-size: 22px;
            font-weight: 700;
            color: #F6F7FF;
        """)
        rlay.addWidget(name_label)

        badges_row = QtWidgets.QHBoxLayout()
        badges_row.setSpacing(8)
        if cpf and cpf != "—":
            badges_row.addWidget(Badge(f"📄 CPF: {cpf}", "info"))
        if idade is not None:
            badges_row.addWidget(Badge(f"🎂 {idade} anos ({nasc_fmt})", "neutral"))
        if sit:
            sit_style = "success" if sit.upper() in {"REGULAR", "ATIVO"} else "warning"
            badges_row.addWidget(Badge(f"🛡️ {sit}", sit_style))
        if cns:
            badges_row.addWidget(Badge(f"🏥 CNS: {cns}", "info"))
        badges_row.addStretch()
        rlay.addLayout(badges_row)

        info_container = QtWidgets.QWidget()
        info_layout = QtWidgets.QGridLayout(info_container)
        info_layout.setContentsMargins(0, 0, 0, 0)
        info_layout.setHorizontalSpacing(30)
        info_layout.setVerticalSpacing(10)

        def add_info(col: int, row: int, icon: str, label: str, value: str | None):
            field = QtWidgets.QWidget()
            field_layout = QtWidgets.QHBoxLayout(field)
            field_layout.setContentsMargins(0, 0, 0, 0)
            field_layout.setSpacing(8)

            icon_lbl = QtWidgets.QLabel(icon)
            icon_lbl.setStyleSheet("font-size: 16px; color: #9CA3AF;")
            field_layout.addWidget(icon_lbl)

            label_lbl = QtWidgets.QLabel(label)
            label_lbl.setStyleSheet("font-size: 13px; color: #9CA3AF; font-weight: 600;")
            field_layout.addWidget(label_lbl)

            field_layout.addStretch()

            if value:
                value_lbl = QtWidgets.QLabel(value)
                value_lbl.setStyleSheet("font-size: 13px; color: #F6F7FF; font-weight: 500;")
            else:
                value_lbl = QtWidgets.QLabel("—")
                value_lbl.setStyleSheet("font-size: 13px; color: #6B7280;")
            field_layout.addWidget(value_lbl)

            info_layout.addWidget(field, row, col)

        add_info(0, 0, "⚥", "Sexo", sexo)
        add_info(0, 1, "🎨", "Cor/Raça", cor)
        add_info(0, 2, "👩", "Nome da mãe", mae)
        add_info(1, 0, "👨", "Nome do pai", pai)
        add_info(1, 1, "📅", "Situação desde", fmt_date_br(data_sit) if data_sit else "")
        add_info(1, 2, "🧾", "Nascimento", nasc_fmt)

        rlay.addWidget(info_container)

        self.painel_layout.addWidget(make_card("Resumo do cadastro", resumo))

        # =================== Termômetro da oportunidade =================== #
        metric_widget = QtWidgets.QWidget()
        metric_layout = QtWidgets.QHBoxLayout(metric_widget)
        metric_layout.setContentsMargins(0, 0, 0, 0)
        metric_layout.setSpacing(12)

        metric_data = [
            {
                "icon": "🛡️",
                "title": "Status cadastral",
                "value": sit or "Não informado",
                "badge_style": "success" if sit and sit.upper() in {"REGULAR", "ATIVO"} else ("warning" if sit else None),
                "foot": f"Atualizado em {fmt_date_br(data_sit)}" if data_sit else "",
            },
            {
                "icon": "📞",
                "title": "Telefones mapeados",
                "value": str(contatos_favoraveis),
                "foot": f"{whats_count} com WhatsApp" if whats_count else ("Sem WhatsApp indicado" if contatos_favoraveis else "Nenhum telefone cadastrado"),
            },
            {
                "icon": "🏠",
                "title": "Endereços validados",
                "value": str(len(enderecos)),
                "foot": "Cidades estratégicas mapeadas" if enderecos else "Sem endereços registrados",
            },
            {
                "icon": "💼",
                "title": "Vínculos ativos",
                "value": str(empresas_ativas),
                "foot": f"{len(empresas)} registros históricos" if empresas else "Sem vínculos declarados",
            },
        ]

        for metric in metric_data:
            card = QtWidgets.QFrame()
            card.setStyleSheet("""
                QFrame {
                    background: rgba(15, 21, 60, 0.75);
                    border: 1px solid rgba(255, 255, 255, 0.08);
                    border-radius: 14px;
                    padding: 16px;
                }
            """)
            card.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Minimum)
            card_layout = QtWidgets.QVBoxLayout(card)
            card_layout.setContentsMargins(8, 8, 8, 8)
            card_layout.setSpacing(10)

            top_row = QtWidgets.QHBoxLayout()
            top_row.setContentsMargins(0, 0, 0, 0)
            top_row.setSpacing(8)
            icon_lbl = QtWidgets.QLabel(metric["icon"])
            icon_lbl.setStyleSheet("font-size: 20px;")
            top_row.addWidget(icon_lbl)
            title_lbl = QtWidgets.QLabel(metric["title"])
            title_lbl.setStyleSheet("font-size: 13px; font-weight: 600; color: #C5C7E6;")
            top_row.addWidget(title_lbl)
            top_row.addStretch()
            card_layout.addLayout(top_row)

            if metric.get("badge_style"):
                card_layout.addWidget(Badge(metric["value"], metric["badge_style"]))
            else:
                value_lbl = QtWidgets.QLabel(metric["value"] or "—")
                value_lbl.setStyleSheet("font-size: 24px; font-weight: 700; color: #F6F7FF;")
                card_layout.addWidget(value_lbl)

            foot = metric.get("foot")
            if foot:
                foot_lbl = QtWidgets.QLabel(foot)
                foot_lbl.setWordWrap(True)
                foot_lbl.setStyleSheet("font-size: 12px; color: #9CA3AF;")
                card_layout.addWidget(foot_lbl)

            metric_layout.addWidget(card)

        metric_layout.addStretch(1)
        self.painel_layout.addWidget(make_card("Termômetro da oportunidade", metric_widget))

        # ======================= Insights comerciais ======================= #
        insights_data: list[tuple[str, str, str]] = []

        if whats_count:
            primeiro_whats = next((t for t in telefones if t.get("whatsapp")), None)
            numero_whats = fmt_phone_br(primeiro_whats.get("telefone", "")) if primeiro_whats else ""
            insights_data.append((
                "💬",
                "WhatsApp quente disponível",
                f"{whats_count} contato(s) com WhatsApp ativo — comece por {numero_whats or 'o canal mais engajado'} com uma oferta consultiva."
            ))
        elif contatos_favoraveis:
            insights_data.append((
                "☎️",
                "Telefone é o canal principal",
                "Nenhum WhatsApp marcado, priorize ligação humana com roteiro objetivo."
            ))
        else:
            insights_data.append((
                "🔍",
                "Sem contatos validados",
                "Solicite atualização de telefone/WhatsApp para acelerar a conversão."
            ))

        if enderecos:
            cidades = sorted({(e.get("cidade", ""), e.get("uf", "")) for e in enderecos})
            cidades_texto = ", ".join([f"{c}/{uf}" if c and uf else (c or uf) for c, uf in cidades][:3])
            insights_data.append((
                "📍",
                "Foco geográfico",
                f"A atuação aparece em {len(enderecos)} endereço(s). Valorize {cidades_texto or 'as praças registradas'} na conversa."
            ))

        if beneficios:
            principal_beneficio = beneficios[0]
            beneficio_nome = principal_beneficio.get("beneficio", "Benefício")
            total_recebido = principal_beneficio.get("totalRecebido", "valor não informado")
            insights_data.append((
                "🎯",
                "Potencial financeiro",
                f"{len(beneficios)} benefício(s) detectados. Use {beneficio_nome} ({total_recebido}) como gatilho de proposta."
            ))
        elif empresas:
            insights_data.append((
                "🏢",
                "Relacionamentos corporativos",
                f"{len(empresas)} vínculo(s) encontrados — alinhe discurso ao contexto profissional atual."
            ))

        insights_widget = QtWidgets.QWidget()
        insights_layout = QtWidgets.QVBoxLayout(insights_widget)
        insights_layout.setContentsMargins(0, 0, 0, 0)
        insights_layout.setSpacing(14)

        for icon, title, desc in insights_data:
            row = QtWidgets.QHBoxLayout()
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(12)

            icon_lbl = QtWidgets.QLabel(icon)
            icon_lbl.setStyleSheet("font-size: 20px;")
            row.addWidget(icon_lbl)

            text_box = QtWidgets.QVBoxLayout()
            text_box.setContentsMargins(0, 0, 0, 0)
            text_box.setSpacing(4)

            title_lbl = QtWidgets.QLabel(title)
            title_lbl.setStyleSheet("font-size: 14px; font-weight: 600; color: #F6F7FF;")
            text_box.addWidget(title_lbl)

            desc_lbl = QtWidgets.QLabel(desc)
            desc_lbl.setWordWrap(True)
            desc_lbl.setStyleSheet("font-size: 12px; color: #C5C7E6;")
            text_box.addWidget(desc_lbl)

            row.addLayout(text_box)
            insights_layout.addLayout(row)

        self.painel_layout.addWidget(make_card("Insights comerciais", insights_widget))

        # ===================== Playbook de abordagem ====================== #
        canal_preferencial = None
        if whats_count:
            canal_preferencial = "WhatsApp"
        elif contatos_favoraveis:
            canal_preferencial = "telefone"
        elif enderecos:
            canal_preferencial = "presencial"

        cidade_destaque = None
        if enderecos:
            principal_endereco = enderecos[0]
            cidade = principal_endereco.get("cidade", "")
            uf = principal_endereco.get("uf", "")
            cidade_destaque = f"{cidade}/{uf}" if cidade or uf else None

        playbook_steps = [
            (
                "🚀",
                "Abertura rápida",
                f"Comece pelo {canal_preferencial or 'melhor canal disponível'} reforçando por que a solução gera resultado imediato."
            ),
            (
                "🧠",
                "Dores e gatilhos",
                "Conecte a oferta aos dados mapeados (benefícios, vínculos, situação cadastral) para gerar autoridade."
            ),
            (
                "🎁",
                "Proposta irresistível",
                "Entregue algo utilizável em 24h (diagnóstico, bônus de onboarding) e convide para próximo passo."
            ),
            (
                "📆",
                "Próximo passo",
                f"Agende follow-up já na conversa principal, preferencialmente focando em {cidade_destaque or 'a região indicada'}."
            ),
        ]

        playbook_widget = QtWidgets.QWidget()
        playbook_layout = QtWidgets.QVBoxLayout(playbook_widget)
        playbook_layout.setContentsMargins(0, 0, 0, 0)
        playbook_layout.setSpacing(16)

        for icon, title, desc in playbook_steps:
            row = QtWidgets.QHBoxLayout()
            row.setSpacing(12)
            row.setContentsMargins(0, 0, 0, 0)

            icon_lbl = QtWidgets.QLabel(icon)
            icon_lbl.setStyleSheet("font-size: 18px;")
            row.addWidget(icon_lbl)

            text_box = QtWidgets.QVBoxLayout()
            text_box.setSpacing(4)
            text_box.setContentsMargins(0, 0, 0, 0)

            title_lbl = QtWidgets.QLabel(title)
            title_lbl.setStyleSheet("font-size: 14px; font-weight: 700; color: #F6F7FF;")
            text_box.addWidget(title_lbl)

            desc_lbl = QtWidgets.QLabel(desc)
            desc_lbl.setWordWrap(True)
            desc_lbl.setStyleSheet("font-size: 12px; color: #C5C7E6;")
            text_box.addWidget(desc_lbl)

            row.addLayout(text_box)
            playbook_layout.addLayout(row)

        self.painel_layout.addWidget(make_card("Playbook de ação comercial", playbook_widget))

        # =================== Contatos estratégicos =================== #
        address_card = None
        if enderecos:
            endereco_container = QtWidgets.QWidget()
            endereco_layout = QtWidgets.QVBoxLayout(endereco_container)
            endereco_layout.setContentsMargins(0, 0, 0, 0)
            endereco_layout.setSpacing(12)

            for e in enderecos:
                card = QtWidgets.QFrame()
                card.setStyleSheet("""
                    QFrame {
                        background: rgba(14, 20, 56, 0.78);
                        border: 1px solid rgba(255, 255, 255, 0.06);
                        border-radius: 12px;
                        padding: 14px;
                    }
                """)
                card_layout = QtWidgets.QVBoxLayout(card)
                card_layout.setContentsMargins(10, 10, 10, 10)
                card_layout.setSpacing(6)

                linha_principal = QtWidgets.QLabel(f"🏠 {e.get('logradouro', '')}, {e.get('logradouroNumero', '')}".strip(", "))
                linha_principal.setStyleSheet("font-size: 14px; font-weight: 700; color: #F6F7FF;")
                card_layout.addWidget(linha_principal)

                detalhes_layout = QtWidgets.QHBoxLayout()
                detalhes_layout.setSpacing(6)

                bairro = e.get("bairro", "")
                if bairro:
                    detalhes_layout.addWidget(Badge(f"📍 {bairro}", "neutral"))

                cidade = e.get("cidade", "")
                uf = e.get("uf", "")
                if cidade or uf:
                    detalhes_layout.addWidget(Badge(f"🌎 {cidade}/{uf}".strip("/"), "info"))

                cep = e.get("cep", "")
                if cep:
                    detalhes_layout.addWidget(Badge(f"📮 {cep}", "info"))

                situacao = e.get("situacao", "") or e.get("tipo", "")
                if situacao:
                    detalhes_layout.addWidget(Badge(situacao, "warning"))

                detalhes_layout.addStretch()
                card_layout.addLayout(detalhes_layout)
                endereco_layout.addWidget(card)

            address_card = make_card("Endereços estratégicos", endereco_container)

        phones_card = None
        if telefones:
            telefone_container = QtWidgets.QWidget()
            telefone_layout = QtWidgets.QVBoxLayout(telefone_container)
            telefone_layout.setContentsMargins(0, 0, 0, 0)
            telefone_layout.setSpacing(12)

            for t in telefones:
                card = QtWidgets.QFrame()
                card.setStyleSheet("""
                    QFrame {
                        background: rgba(15, 21, 60, 0.80);
                        border: 1px solid rgba(255, 255, 255, 0.06);
                        border-radius: 12px;
                        padding: 12px;
                    }
                """)
                card_layout = QtWidgets.QHBoxLayout(card)
                card_layout.setContentsMargins(12, 10, 12, 10)
                card_layout.setSpacing(10)

                numero_formatado = fmt_phone_br(t.get("telefone", ""))
                numero_label = QtWidgets.QLabel(f"📞 {numero_formatado}")
                numero_label.setStyleSheet("font-size: 14px; font-weight: 700; color: #F6F7FF;")
                card_layout.addWidget(numero_label)

                tipo = t.get("tipo", "")
                if tipo:
                    card_layout.addWidget(Badge(tipo, "neutral"))

                operadora = t.get("operadora", "")
                if operadora:
                    card_layout.addWidget(Badge(operadora, "info"))

                status = t.get("status", "")
                if status:
                    status_style = "success" if status.upper() in {"ATIVO", "CONFIRMADO"} else "warning"
                    card_layout.addWidget(Badge(status, status_style))

                whatsapp = t.get("whatsapp")
                numero_digitos = only_digits(t.get("telefone", ""))
                if whatsapp:
                    card_layout.addWidget(Badge("💬 WhatsApp", "success"))

                card_layout.addStretch()

                copy_btn = QtWidgets.QPushButton("📋")
                copy_btn.setProperty("class", "secondary")
                copy_btn.setToolTip("Copiar número")
                copy_btn.setMaximumWidth(44)
                copy_btn.clicked.connect(lambda _, num=numero_formatado: QtWidgets.QApplication.clipboard().setText(num))
                card_layout.addWidget(copy_btn)

                if whatsapp and numero_digitos:
                    whats_btn = QtWidgets.QPushButton("💬")
                    whats_btn.setProperty("class", "primary")
                    whats_btn.setToolTip("Abrir no WhatsApp")
                    whats_btn.setMaximumWidth(44)
                    whats_btn.clicked.connect(lambda _, nd=numero_digitos: QtGui.QDesktopServices.openUrl(QtCore.QUrl(f"https://wa.me/55{nd}")))
                    card_layout.addWidget(whats_btn)

                telefone_layout.addWidget(card)

            phones_card = make_card("Telefones validados", telefone_container)

        contact_cards = [c for c in (address_card, phones_card) if c]
        if contact_cards:
            if len(contact_cards) == 1:
                self.painel_layout.addWidget(contact_cards[0])
            else:
                row = QtWidgets.QHBoxLayout()
                row.setSpacing(18)
                for card in contact_cards:
                    card.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Maximum)
                    row.addWidget(card)
                self.painel_layout.addLayout(row)

        # =================== Tabelas complementares =================== #
        rg = data.get("registroGeral", {}) or {}
        if rg:
            rows = [[
                rg.get("rgNumero", ""),
                rg.get("orgaoEmissor", ""),
                rg.get("ufEmissao", ""),
                fmt_date_br(rg.get("dataEmissao", "")),
            ]]
            self.painel_layout.addWidget(make_card(
                "Documento de identidade (RG)",
                build_table(["Número", "Órgão emissor", "UF", "Data de emissão"], rows)
            ))

        if empresas:
            rows = []
            for emp in empresas:
                rows.append([
                    fmt_cnpj(emp.get("cnpj", "")),
                    emp.get("tipoRelacao", ""),
                    emp.get("relacao", ""),
                    fmt_date_br(emp.get("admissao", "")),
                    fmt_date_br(emp.get("demissao", "")),
                ])
            self.painel_layout.addWidget(make_card(
                "Relacionamentos profissionais",
                build_table(["CNPJ", "Tipo", "Cargo/Parentesco", "Admissão", "Término"], rows)
            ))

        if beneficios:
            rows = []
            for b in beneficios:
                rows.append([
                    b.get("beneficio", ""),
                    b.get("totalParcelasRecebidas", 0),
                    b.get("totalRecebido", ""),
                ])
            self.painel_layout.addWidget(make_card(
                "Benefícios em recebimento",
                build_table(["Benefício", "Parcelas", "Total recebido"], rows)
            ))

        vacs = data.get("imunoBiologicos", []) or []
        if vacs:
            rows = []
            for v in vacs:
                rows.append([
                    v.get("VacinaNome", ""),
                    fmt_date_br(v.get("VacinaDataAplicacao", "")),
                    v.get("VacinaDescricaoDose", v.get("VacinaNumDose", "")),
                    v.get("VacinaLote", ""),
                    f"{v.get('EstabelecimentoMunicipioNome', '')}/{v.get('EstabelecimentoUf', '')}",
                ])
            self.painel_layout.addWidget(make_card(
                "Histórico de vacinação",
                build_table(["Vacina", "Aplicação", "Dose", "Lote", "Local"], rows)
            ))

        parentes = data.get("parentes", []) or []
        if parentes:
            rows = []
            for p in parentes:
                rows.append([
                    p.get("nomeParente", ""),
                    p.get("grauParentesco", ""),
                    fmt_cpf(p.get("cpfParente", "")),
                ])
            self.painel_layout.addWidget(make_card(
                "Rede familiar",
                build_table(["Nome", "Grau", "CPF"], rows)
            ))

        spacer = QtWidgets.QWidget()
        spacer.setFixedHeight(6)
        self.painel_layout.addWidget(spacer)

    def copy_json(self):
        QtWidgets.QApplication.clipboard().setText(self.raw.toPlainText())
        self.status.showMessage("JSON copiado para a área de transferência", 2000)

    # Overridden para manter a máscara ao mudar seleção de módulo
    def event(self, e: QtCore.QEvent) -> bool:
        # Mantido para futuras customizações; hoje não interceptamos eventos personalizados.
        # Em PyQt6, o enum é QEvent.Type.User (não Type_User).
        if e.type() == QtCore.QEvent.Type.User:
            pass
        return super().event(e)

    # Ao alternar rádio, atualiza máscara imediatamente
    def showEvent(self, e: QtGui.QShowEvent):
        super().showEvent(e)
        for rb in (self.cpf_radio, self.cnpj_radio, self.phone_radio):
            rb.toggled.connect(lambda _:
                self.on_input_changed(self.input_edit.text())
            )


def main():
    app = QtWidgets.QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(APP_ORG)

    set_modern_dark_theme(app)

    w = MainWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
