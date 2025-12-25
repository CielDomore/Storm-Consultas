"""
Componentes de loading profissionais
"""
from PyQt6 import QtCore, QtWidgets, QtGui
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve


class LoadingSpinner(QtWidgets.QWidget):
    """Spinner de carregamento elegante"""
    
    def __init__(self, size: int = 48, color: str = "#10B981", parent=None):
        super().__init__(parent)
        
        self.size = size
        self.color = QtGui.QColor(color)
        self.angle = 0
        
        self.setFixedSize(size, size)
        
        # Timer para rotação
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._rotate)
        self.timer.setInterval(16)  # ~60 FPS
    
    def start(self):
        """Inicia animação"""
        self.timer.start()
        self.show()
    
    def stop(self):
        """Para animação"""
        self.timer.stop()
        self.hide()
    
    def _rotate(self):
        """Rotaciona spinner"""
        self.angle = (self.angle + 8) % 360
        self.update()
    
    def paintEvent(self, event):
        """Desenha spinner"""
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        
        # Centro
        center_x = self.width() / 2
        center_y = self.height() / 2
        radius = (self.size / 2) - 4
        
        # Desenha arco
        painter.setPen(Qt.PenStyle.NoPen)
        
        # Gradiente circular
        gradient = QtGui.QConicalGradient(center_x, center_y, self.angle)
        gradient.setColorAt(0.0, QtGui.QColor(self.color.red(), self.color.green(), self.color.blue(), 0))
        gradient.setColorAt(0.5, self.color)
        gradient.setColorAt(1.0, QtGui.QColor(self.color.red(), self.color.green(), self.color.blue(), 0))
        
        painter.setBrush(gradient)
        
        # Desenha círculo
        pen = QtGui.QPen(self.color)
        pen.setWidth(4)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        
        rect = QtCore.QRectF(4, 4, self.size - 8, self.size - 8)
        painter.drawArc(rect, self.angle * 16, 270 * 16)


class LoadingOverlay(QtWidgets.QWidget):
    """Overlay de carregamento com spinner e mensagem"""
    
    def __init__(self, message: str = "Carregando...", parent=None):
        super().__init__(parent)
        
        self.message = message
        
        # Configurações
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, False)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        
        self._setup_ui()
        self._setup_animations()
        
        self.hide()
    
    def _setup_ui(self):
        """Configura interface"""
        layout = QtWidgets.QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(20)
        
        # Container central
        container = QtWidgets.QFrame()
        container.setObjectName("loadingContainer")
        container.setStyleSheet("""
            QFrame#loadingContainer {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(14, 20, 56, 0.95), stop:1 rgba(20, 28, 68, 0.95));
                border: 2px solid rgba(46, 199, 169, 0.3);
                border-radius: 20px;
                padding: 40px;
            }
        """)
        
        container_layout = QtWidgets.QVBoxLayout(container)
        container_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        container_layout.setSpacing(24)
        
        # Spinner
        self.spinner = LoadingSpinner(64, "#10B981")
        spinner_container = QtWidgets.QWidget()
        spinner_layout = QtWidgets.QHBoxLayout(spinner_container)
        spinner_layout.addStretch()
        spinner_layout.addWidget(self.spinner)
        spinner_layout.addStretch()
        container_layout.addWidget(spinner_container)
        
        # Mensagem
        self.message_label = QtWidgets.QLabel(self.message)
        self.message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.message_label.setStyleSheet("""
            font-size: 16px;
            font-weight: 600;
            color: #F6F7FF;
            padding: 0 20px;
        """)
        container_layout.addWidget(self.message_label)
        
        # Progress bar (opcional)
        self.progress_bar = QtWidgets.QProgressBar()
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setMaximum(0)  # Indeterminado
        self.progress_bar.setFixedHeight(4)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background: rgba(255, 255, 255, 0.1);
                border: none;
                border-radius: 2px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #10B981, stop:1 #059669);
                border-radius: 2px;
            }
        """)
        container_layout.addWidget(self.progress_bar)
        
        layout.addWidget(container)
    
    def _setup_animations(self):
        """Configura animações"""
        self._opacity_effect = QtWidgets.QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self._opacity_effect)
        
        self._fade_anim = QPropertyAnimation(self._opacity_effect, b"opacity", self)
        self._fade_anim.setDuration(300)
        self._fade_anim.setEasingCurve(QEasingCurve.Type.InOutCubic)
    
    def set_message(self, message: str):
        """Atualiza mensagem"""
        self.message = message
        self.message_label.setText(message)
    
    def show_animated(self):
        """Mostra overlay com animação"""
        self.show()
        self.raise_()
        
        self._fade_anim.setStartValue(0.0)
        self._fade_anim.setEndValue(1.0)
        self._fade_anim.start()
        
        self.spinner.start()
    
    def hide_animated(self):
        """Esconde overlay com animação"""
        self._fade_anim.setStartValue(1.0)
        self._fade_anim.setEndValue(0.0)
        self._fade_anim.finished.connect(self._on_fade_finished)
        self._fade_anim.start()
        
        self.spinner.stop()
    
    def _on_fade_finished(self):
        """Callback quando fade termina"""
        self.hide()
        self._fade_anim.finished.disconnect(self._on_fade_finished)
    
    def resizeEvent(self, event):
        """Redimensiona para cobrir parent"""
        if self.parent():
            self.setGeometry(self.parent().rect())
        super().resizeEvent(event)


class ProgressDialog(QtWidgets.QDialog):
    """Diálogo de progresso profissional"""
    
    def __init__(self, title: str = "Processando", message: str = "Aguarde...", parent=None):
        super().__init__(parent)
        
        self.setWindowTitle(title)
        self.setModal(True)
        self.setFixedSize(450, 220)
        
        # Remove botões de janela
        self.setWindowFlags(
            Qt.WindowType.Dialog |
            Qt.WindowType.CustomizeWindowHint |
            Qt.WindowType.WindowTitleHint
        )
        
        self._setup_ui(message)
    
    def _setup_ui(self, message: str):
        """Configura interface"""
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(24)
        
        # Spinner
        spinner_container = QtWidgets.QWidget()
        spinner_layout = QtWidgets.QHBoxLayout(spinner_container)
        spinner_layout.setContentsMargins(0, 0, 0, 0)
        
        self.spinner = LoadingSpinner(48, "#10B981")
        spinner_layout.addStretch()
        spinner_layout.addWidget(self.spinner)
        spinner_layout.addStretch()
        
        layout.addWidget(spinner_container)
        
        # Mensagem
        self.message_label = QtWidgets.QLabel(message)
        self.message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.message_label.setWordWrap(True)
        self.message_label.setStyleSheet("""
            font-size: 15px;
            font-weight: 600;
            color: #F6F7FF;
        """)
        layout.addWidget(self.message_label)
        
        # Progress bar
        self.progress_bar = QtWidgets.QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFixedHeight(24)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background: rgba(20, 28, 68, 0.8);
                border: 1px solid rgba(46, 199, 169, 0.3);
                border-radius: 12px;
                text-align: center;
                color: #F6F7FF;
                font-weight: 600;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #10B981, stop:1 #059669);
                border-radius: 10px;
            }
        """)
        layout.addWidget(self.progress_bar)
        
        # Detalhes (oculto inicialmente)
        self.details_label = QtWidgets.QLabel("")
        self.details_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.details_label.setStyleSheet("""
            font-size: 12px;
            color: #9CA3AF;
        """)
        self.details_label.hide()
        layout.addWidget(self.details_label)
        
        layout.addStretch()
    
    def set_progress(self, value: int, message: str = None):
        """Atualiza progresso"""
        self.progress_bar.setValue(value)
        if message:
            self.message_label.setText(message)
    
    def set_details(self, details: str):
        """Define texto de detalhes"""
        if details:
            self.details_label.setText(details)
            self.details_label.show()
        else:
            self.details_label.hide()
    
    def showEvent(self, event):
        """Evento de exibição"""
        super().showEvent(event)
        self.spinner.start()
    
    def closeEvent(self, event):
        """Evento de fechamento"""
        self.spinner.stop()
        super().closeEvent(event)
