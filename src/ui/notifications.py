"""
Sistema de notificações Toast/Snackbar animadas
"""
from enum import Enum
from PyQt6 import QtCore, QtWidgets, QtGui
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve

from src.config import TOAST_DURATION, TOAST_SUCCESS_DURATION, TOAST_ERROR_DURATION


class ToastType(Enum):
    """Tipos de notificação"""
    SUCCESS = "success"
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class Toast(QtWidgets.QFrame):
    """
    Notificação Toast/Snackbar animada estilo Material Design
    """
    
    # Configuração visual por tipo
    STYLES = {
        ToastType.SUCCESS: {
            "bg": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #10B981, stop:1 #059669)",
            "border": "#065F46",
            "icon": "✓",
            "icon_color": "#D1FAE5"
        },
        ToastType.ERROR: {
            "bg": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #EF4444, stop:1 #DC2626)",
            "border": "#991B1B",
            "icon": "✕",
            "icon_color": "#FEE2E2"
        },
        ToastType.WARNING: {
            "bg": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #F59E0B, stop:1 #D97706)",
            "border": "#92400E",
            "icon": "⚠",
            "icon_color": "#FEF3C7"
        },
        ToastType.INFO: {
            "bg": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #3B82F6, stop:1 #2563EB)",
            "border": "#1E3A8A",
            "icon": "ℹ",
            "icon_color": "#DBEAFE"
        }
    }
    
    closed = QtCore.pyqtSignal()
    
    def __init__(
        self,
        message: str,
        toast_type: ToastType = ToastType.INFO,
        duration: int = TOAST_DURATION,
        parent=None
    ):
        super().__init__(parent)
        
        self.message = message
        self.toast_type = toast_type
        self.duration = duration
        
        self._setup_ui()
        self._setup_animations()
        self._setup_timer()
    
    def _setup_ui(self):
        """Configura interface"""
        # Layout principal
        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)
        
        # Estilo
        style_config = self.STYLES[self.toast_type]
        
        self.setStyleSheet(f"""
            QFrame {{
                background: {style_config['bg']};
                border: 2px solid {style_config['border']};
                border-radius: 14px;
                box-shadow: 0 10px 25px rgba(0, 0, 0, 0.3);
            }}
        """)
        
        # Ícone
        icon_label = QtWidgets.QLabel(style_config['icon'])
        icon_label.setStyleSheet(f"""
            font-size: 24px;
            font-weight: bold;
            color: {style_config['icon_color']};
            background: transparent;
        """)
        layout.addWidget(icon_label)
        
        # Mensagem
        message_label = QtWidgets.QLabel(self.message)
        message_label.setWordWrap(True)
        message_label.setStyleSheet("""
            font-size: 14px;
            font-weight: 600;
            color: #FFFFFF;
            background: transparent;
            padding: 0;
        """)
        layout.addWidget(message_label, 1)
        
        # Botão fechar
        close_btn = QtWidgets.QPushButton("✕")
        close_btn.setFixedSize(28, 28)
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255, 255, 255, 0.2);
                border: none;
                border-radius: 14px;
                color: #FFFFFF;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: rgba(255, 255, 255, 0.3);
            }
            QPushButton:pressed {
                background: rgba(255, 255, 255, 0.15);
            }
        """)
        close_btn.clicked.connect(self.close_with_animation)
        layout.addWidget(close_btn)
        
        # Configurações do widget
        self.setMinimumWidth(350)
        self.setMaximumWidth(600)
        self.adjustSize()
        
        # Sombra
        shadow = QtWidgets.QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(30)
        shadow.setOffset(0, 8)
        shadow.setColor(QtGui.QColor(0, 0, 0, 100))
        self.setGraphicsEffect(shadow)
    
    def _setup_animations(self):
        """Configura animações"""
        # Opacidade
        self._opacity_effect = QtWidgets.QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self._opacity_effect)
        
        self._opacity_anim = QPropertyAnimation(self._opacity_effect, b"opacity", self)
        self._opacity_anim.setDuration(400)
        self._opacity_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        # Posição (slide)
        self._pos_anim = QPropertyAnimation(self, b"pos", self)
        self._pos_anim.setDuration(400)
        self._pos_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        # Geometria (para expansão)
        self._geo_anim = QPropertyAnimation(self, b"geometry", self)
        self._geo_anim.setDuration(300)
        self._geo_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
    
    def _setup_timer(self):
        """Configura timer de auto-fechamento"""
        if self.duration > 0:
            self._timer = QTimer(self)
            self._timer.setSingleShot(True)
            self._timer.timeout.connect(self.close_with_animation)
            self._timer.start(self.duration)
    
    def show_animated(self, position: QtCore.QPoint):
        """Mostra toast com animação"""
        # Posiciona fora da tela (acima)
        start_pos = QtCore.QPoint(position.x(), position.y() - 100)
        self.move(start_pos)
        
        # Torna visível
        self.show()
        
        # Anima entrada
        self._opacity_effect.setOpacity(0.0)
        self._opacity_anim.setStartValue(0.0)
        self._opacity_anim.setEndValue(1.0)
        
        self._pos_anim.setStartValue(start_pos)
        self._pos_anim.setEndValue(position)
        
        self._opacity_anim.start()
        self._pos_anim.start()
    
    def close_with_animation(self):
        """Fecha toast com animação"""
        # Para timer se estiver rodando
        if hasattr(self, '_timer') and self._timer.isActive():
            self._timer.stop()
        
        # Anima saída
        current_pos = self.pos()
        end_pos = QtCore.QPoint(current_pos.x(), current_pos.y() - 50)
        
        self._opacity_anim.setStartValue(1.0)
        self._opacity_anim.setEndValue(0.0)
        
        self._pos_anim.setStartValue(current_pos)
        self._pos_anim.setEndValue(end_pos)
        
        self._opacity_anim.start()
        self._pos_anim.start()
        
        # Fecha quando animação terminar
        self._opacity_anim.finished.connect(self._on_animation_finished)
    
    def _on_animation_finished(self):
        """Callback quando animação termina"""
        self.closed.emit()
        self.deleteLater()
    
    def enterEvent(self, event):
        """Mouse entrou - pausa timer"""
        if hasattr(self, '_timer') and self._timer.isActive():
            self._timer.stop()
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """Mouse saiu - retoma timer"""
        if hasattr(self, '_timer') and not self._timer.isActive():
            self._timer.start(1000)  # Fecha em 1s após mouse sair
        super().leaveEvent(event)


class ToastManager(QtCore.QObject):
    """
    Gerenciador de toasts - controla exibição e posicionamento
    """
    
    def __init__(self, parent_widget: QtWidgets.QWidget):
        super().__init__(parent_widget)
        self.parent_widget = parent_widget
        self.toasts: list[Toast] = []
        self.spacing = 10
        self.margin_right = 20
        self.margin_top = 20
    
    def show_success(self, message: str, duration: int = TOAST_SUCCESS_DURATION):
        """Mostra toast de sucesso"""
        self._show_toast(message, ToastType.SUCCESS, duration)
    
    def show_error(self, message: str, duration: int = TOAST_ERROR_DURATION):
        """Mostra toast de erro"""
        self._show_toast(message, ToastType.ERROR, duration)
    
    def show_warning(self, message: str, duration: int = TOAST_DURATION):
        """Mostra toast de aviso"""
        self._show_toast(message, ToastType.WARNING, duration)
    
    def show_info(self, message: str, duration: int = TOAST_DURATION):
        """Mostra toast de informação"""
        self._show_toast(message, ToastType.INFO, duration)
    
    def _show_toast(self, message: str, toast_type: ToastType, duration: int):
        """Mostra toast com tipo e duração específicos"""
        toast = Toast(message, toast_type, duration, self.parent_widget)
        toast.closed.connect(lambda: self._on_toast_closed(toast))
        
        # Calcula posição
        position = self._calculate_position(toast)
        
        # Adiciona à lista
        self.toasts.append(toast)
        
        # Mostra animado
        toast.show_animated(position)
    
    def _calculate_position(self, toast: Toast) -> QtCore.QPoint:
        """Calcula posição para novo toast"""
        parent_geo = self.parent_widget.geometry()
        
        # Posição X (canto direito)
        x = parent_geo.width() - toast.width() - self.margin_right
        
        # Posição Y (abaixo dos outros toasts)
        y = self.margin_top
        for existing_toast in self.toasts:
            if existing_toast.isVisible():
                y += existing_toast.height() + self.spacing
        
        return QtCore.QPoint(x, y)
    
    def _on_toast_closed(self, toast: Toast):
        """Callback quando toast é fechado"""
        if toast in self.toasts:
            self.toasts.remove(toast)
            self._reposition_toasts()
    
    def _reposition_toasts(self):
        """Reposiciona toasts após fechamento de um"""
        y = self.margin_top
        
        for toast in self.toasts:
            if toast.isVisible():
                current_pos = toast.pos()
                new_pos = QtCore.QPoint(current_pos.x(), y)
                
                # Anima reposicionamento
                if hasattr(toast, '_pos_anim'):
                    toast._pos_anim.setStartValue(current_pos)
                    toast._pos_anim.setEndValue(new_pos)
                    toast._pos_anim.start()
                
                y += toast.height() + self.spacing
    
    def clear_all(self):
        """Fecha todos os toasts"""
        for toast in self.toasts[:]:  # Cópia para evitar modificação durante iteração
            toast.close_with_animation()
