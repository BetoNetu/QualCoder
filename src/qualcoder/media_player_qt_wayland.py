# -*- coding: utf-8 -*-

"""
This file is part of QualCoder.

QualCoder is free software: you can redistribute it and/or modify it under the
terms of the GNU Lesser General Public License as published by the Free Software
Foundation, either version 3 of the License, or (at your option) any later version.

QualCoder is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY;
without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
See the GNU General Public License for more details.

You should have received a copy of the GNU Lesser General Public License along with QualCoder.
If not, see <https://www.gnu.org/licenses/>.

Author: Alberto Antonio Rebonatto Neto
https://github.com/ccbogel/QualCoder
https://qualcoder-org.github.io
https://qualcoder.wordpress.com/
https://qualcoder.org/
"""

import logging

from PyQt6.QtCore import QSizeF, Qt, pyqtSignal
from PyQt6.QtGui import QBrush, QColor
from PyQt6.QtMultimediaWidgets import QGraphicsVideoItem
from PyQt6.QtWidgets import QGraphicsScene, QGraphicsView

logger = logging.getLogger(__name__)


class NativeWaylandVideoWidget(QGraphicsView):
    """Drop-in replacement for QVideoWidget that works natively on Wayland."""

    fullScreenChanged = pyqtSignal(bool)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._scene = QGraphicsScene(self)
        self.setScene(self._scene)

        self.video_item = QGraphicsVideoItem()
        self.video_item.setAspectRatioMode(Qt.AspectRatioMode.KeepAspectRatio)
        self._scene.addItem(self.video_item)

        # Match QVideoWidget's clean black letterbox styling
        self.setBackgroundBrush(QBrush(QColor(0, 0, 0)))
        self.setFrameShape(QGraphicsView.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

    def videoSink(self):
        return self.video_item.videoSink()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        size = QSizeF(self.viewport().size())
        self._scene.setSceneRect(0, 0, size.width(), size.height())
        self.video_item.setSize(size)

    def setFullScreen(self, fullscreen: bool) -> None:
        if fullscreen and not self.isFullScreen():
            self.setWindowFlags(self.windowFlags() | Qt.WindowType.Window)
            self.showFullScreen()
            self.fullScreenChanged.emit(True)
        elif not fullscreen and self.isFullScreen():
            self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.Window)
            self.showNormal()
            self.fullScreenChanged.emit(False)
