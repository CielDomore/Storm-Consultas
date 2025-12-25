"""
Sistema de animações profissionais para UI
"""
from PyQt6 import QtCore, QtWidgets
from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, QParallelAnimationGroup

from src.config import ANIMATION_DURATION


class AnimationMixin:
    """Mixin para adicionar animações a widgets"""
    
    def fade_in(self, duration: int = ANIMATION_DURATION):
        """Anima fade in"""
        if not hasattr(self, '_opacity_effect'):
            self._opacity_effect = QtWidgets.QGraphicsOpacityEffect(self)
            self.setGraphicsEffect(self._opacity_effect)
        
        self._opacity_anim = QPropertyAnimation(self._opacity_effect, b"opacity", self)
        self._opacity_anim.setDuration(duration)
        self._opacity_anim.setStartValue(0.0)
        self._opacity_anim.setEndValue(1.0)
        self._opacity_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._opacity_anim.start()
    
    def fade_out(self, duration: int = ANIMATION_DURATION):
        """Anima fade out"""
        if not hasattr(self, '_opacity_effect'):
            self._opacity_effect = QtWidgets.QGraphicsOpacityEffect(self)
            self.setGraphicsEffect(self._opacity_effect)
        
        self._opacity_anim = QPropertyAnimation(self._opacity_effect, b"opacity", self)
        self._opacity_anim.setDuration(duration)
        self._opacity_anim.setStartValue(1.0)
        self._opacity_anim.setEndValue(0.0)
        self._opacity_anim.setEasingCurve(QEasingCurve.Type.InCubic)
        self._opacity_anim.start()


class FadeWidget(QtWidgets.QWidget, AnimationMixin):
    """Widget com suporte a animações de fade"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_animations()
    
    def _setup_animations(self):
        """Configura sistema de animações"""
        # Opacity effect
        self._opacity_effect = QtWidgets.QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self._opacity_effect)
        
        # Animações
        self._opacity_anim = QPropertyAnimation(self._opacity_effect, b"opacity", self)
        self._slide_anim = QPropertyAnimation(self, b"pos", self)
        
        # Grupo de animações paralelas
        self._anim_group = QParallelAnimationGroup(self)
        self._anim_group.addAnimation(self._opacity_anim)
        self._anim_group.addAnimation(self._slide_anim)
    
    def slide_in_from_top(self, distance: int = 30, duration: int = ANIMATION_DURATION):
        """Anima slide entrando de cima"""
        self._anim_group.stop()
        
        start_pos = self.pos()
        slide_start = QtCore.QPoint(start_pos.x(), start_pos.y() - distance)
        
        self._opacity_anim.setDuration(duration)
        self._opacity_anim.setStartValue(0.0)
        self._opacity_anim.setEndValue(1.0)
        self._opacity_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        self._slide_anim.setDuration(duration)
        self._slide_anim.setStartValue(slide_start)
        self._slide_anim.setEndValue(start_pos)
        self._slide_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        self._anim_group.start()
    
    def slide_in_from_bottom(self, distance: int = 30, duration: int = ANIMATION_DURATION):
        """Anima slide entrando de baixo"""
        self._anim_group.stop()
        
        start_pos = self.pos()
        slide_start = QtCore.QPoint(start_pos.x(), start_pos.y() + distance)
        
        self._opacity_anim.setDuration(duration)
        self._opacity_anim.setStartValue(0.0)
        self._opacity_anim.setEndValue(1.0)
        self._opacity_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        self._slide_anim.setDuration(duration)
        self._slide_anim.setStartValue(slide_start)
        self._slide_anim.setEndValue(start_pos)
        self._slide_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        self._anim_group.start()


class ScaleAnimator:
    """Animador de escala para hover effects"""
    
    @staticmethod
    def pulse(widget: QtWidgets.QWidget, scale: float = 1.05, duration: int = 200):
        """Efeito pulse (aumenta e volta)"""
        anim = QPropertyAnimation(widget, b"geometry", widget)
        anim.setDuration(duration)
        
        current_geo = widget.geometry()
        center = current_geo.center()
        
        # Aumenta
        new_width = int(current_geo.width() * scale)
        new_height = int(current_geo.height() * scale)
        
        scaled_geo = QtCore.QRect(
            center.x() - new_width // 2,
            center.y() - new_height // 2,
            new_width,
            new_height
        )
        
        anim.setStartValue(current_geo)
        anim.setEndValue(scaled_geo)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.start()
        
        # Volta ao normal
        back_anim = QPropertyAnimation(widget, b"geometry", widget)
        back_anim.setDuration(duration)
        back_anim.setStartValue(scaled_geo)
        back_anim.setEndValue(current_geo)
        back_anim.setEasingCurve(QEasingCurve.Type.InCubic)
        
        anim.finished.connect(back_anim.start)


class SmoothScrollArea(QtWidgets.QScrollArea):
    """QScrollArea com scroll suave"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_smooth_scroll()
    
    def _setup_smooth_scroll(self):
        """Configura scroll suave"""
        self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setWidgetResizable(True)
        
        # Animação de scroll
        self._scroll_anim = QPropertyAnimation(
            self.verticalScrollBar(),
            b"value",
            self
        )
        self._scroll_anim.setDuration(300)
        self._scroll_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
    
    def smooth_scroll_to(self, value: int):
        """Scroll suave até valor"""
        self._scroll_anim.stop()
        self._scroll_anim.setStartValue(self.verticalScrollBar().value())
        self._scroll_anim.setEndValue(value)
        self._scroll_anim.start()
    
    def smooth_scroll_to_top(self):
        """Scroll suave para o topo"""
        self.smooth_scroll_to(0)
    
    def smooth_scroll_to_bottom(self):
        """Scroll suave para o final"""
        self.smooth_scroll_to(self.verticalScrollBar().maximum())
