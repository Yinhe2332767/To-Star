"""Boot curtain: black fade-in, split logo reveal, and reusable opacity overlay."""
import time

from PySide6.QtWidgets import (
    QApplication, QWidget, QGraphicsOpacityEffect
)
from PySide6.QtCore import (
    Qt, Signal, QTimer, QPropertyAnimation, QEasingCurve
)

from SupportiveComps.LogoLockup import LogoLockup


class StartupCurtain(QWidget):
    black_done = Signal()
    logo_done = Signal()

    def __init__(
        self,
        final_opacity=1.0,
        black_fade_ms=1000,
        star_delay_ms=0,
        star_fade_ms=500,
        title_delay_ms=200,
        title_fade_ms=800,
        logo_top_offset=34,
    ):
        super().__init__(None)
        self.final_opacity = max(0.0, min(float(final_opacity), 1.0))
        self.black_fade_ms = max(0, int(black_fade_ms))
        self.star_delay_ms = max(0, int(star_delay_ms))
        self.star_fade_ms = max(1, int(star_fade_ms))
        self.title_delay_ms = max(0, int(title_delay_ms))
        self.title_fade_ms = max(1, int(title_fade_ms))
        self.logo_top_offset = max(0, int(logo_top_offset))

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        self.setStyleSheet("background-color: #000000;")
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        screen = QApplication.primaryScreen()
        if screen is not None:
            self.setGeometry(screen.geometry())

        self._started = False
        self._logo_started = False
        self._logo_finished_count = 0
        self._logo_deadline = 0.0
        self._animations = []
        self._timers = []

        self.logo = LogoLockup(self)
        self.logo.hide()
        self.logo_star = self.logo.star_label
        self.logo_title = self.logo.title_label

        self.star_effect = QGraphicsOpacityEffect(self.logo_star)
        self.title_effect = QGraphicsOpacityEffect(self.logo_title)
        self.star_effect.setOpacity(0.0)
        self.title_effect.setOpacity(0.0)
        self.logo_star.setGraphicsEffect(self.star_effect)
        self.logo_title.setGraphicsEffect(self.title_effect)

        self.setWindowOpacity(0.0)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        margin = max(20, int(self.width() * 0.035))
        logo_w = max(180, int(self.width() * 0.30))
        self.logo.set_logo_width(logo_w)
        self.logo.move(margin, self.logo_top_offset + margin)

    def start(self):
        if self._started:
            return
        self._started = True
        self.setWindowOpacity(0.0)
        anim = QPropertyAnimation(self, b'windowOpacity', self)
        anim.setDuration(self.black_fade_ms)
        anim.setStartValue(0.0)
        anim.setEndValue(self.final_opacity)
        anim.setEasingCurve(QEasingCurve.Type.InOutSine)
        anim.finished.connect(self._black_finished)
        self._animations.append(anim)
        anim.start()

    def _black_finished(self):
        self.black_done.emit()
        self._start_logo()

    def _start_logo(self):
        if self._logo_started:
            return
        self._logo_started = True
        self.logo.show()
        self.logo_star.setVisible(True)
        self.logo_title.setVisible(True)
        self._logo_deadline = (
            time.monotonic()
            + max(
                self.star_delay_ms + self.star_fade_ms,
                self.star_delay_ms + self.title_delay_ms + self.title_fade_ms,
            ) / 1000.0
        )

        star_timer = QTimer(self)
        star_timer.setSingleShot(True)
        star_timer.timeout.connect(self._start_star)
        star_timer.start(self.star_delay_ms)
        self._timers.append(star_timer)

        title_timer = QTimer(self)
        title_timer.setSingleShot(True)
        title_timer.timeout.connect(self._start_title)
        title_timer.start(self.star_delay_ms + self.title_delay_ms)
        self._timers.append(title_timer)

    def _start_star(self):
        anim = QPropertyAnimation(self.star_effect, b'opacity', self)
        anim.setDuration(self.star_fade_ms)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QEasingCurve.Type.InOutSine)
        anim.finished.connect(self._logo_part_finished)
        self._animations.append(anim)
        anim.start()

    def _start_title(self):
        anim = QPropertyAnimation(self.title_effect, b'opacity', self)
        anim.setDuration(self.title_fade_ms)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QEasingCurve.Type.InOutSine)
        anim.finished.connect(self._logo_part_finished)
        self._animations.append(anim)
        anim.start()

    def _logo_part_finished(self):
        self._logo_finished_count += 1
        if self._logo_finished_count >= 2:
            self.logo_done.emit()

    def logo_finished(self):
        return self._logo_finished_count >= 2

    def finish(self):
        for timer in self._timers:
            timer.stop()
            timer.deleteLater()
        self._timers = []
        for anim in self._animations:
            anim.stop()
            anim.deleteLater()
        self._animations = []
