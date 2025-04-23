import pyqtgraph as pg
from PySide6 import QtCore, QtWidgets

tab10_rgb = {
    "blue": (31, 119, 180),
    "orange": (255, 127, 14),
    "green": (44, 160, 44),
    "red": (214, 39, 40),
    "purple": (148, 103, 189),
    "brown": (140, 86, 75),
    "pink": (227, 119, 194),
    "gray": (127, 127, 127),
    "olive": (188, 189, 34),
    "cyan": (23, 190, 207),
}


class DisplayWidget(QtWidgets.QWidget):
    pendulum1_dragged = QtCore.Signal(float, float)
    pendulum2_dragged = QtCore.Signal(float, float)
    pendulum1_finished = QtCore.Signal()
    pendulum2_finished = QtCore.Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        pg.setConfigOptions(
            background=None,
            foreground=self.palette().color(self.foregroundRole()),
            antialias=True,
        )

        self.main_layout = QtWidgets.QVBoxLayout(self)
        self.plot_widget = pg.PlotWidget()
        self.fig = self.plot_widget.getPlotItem()
        self.main_layout.addWidget(self.plot_widget)
        self.fig.setMenuEnabled(False)
        self.fig.setAspectLocked()

        self.centre = QtWidgets.QGraphicsEllipseItem(
            -4, -4, 8, 8
        )  # x, y, width, height
        self.centre.setPen(pg.mkPen(None))
        self.centre.setBrush(pg.mkBrush(tab10_rgb["gray"]))
        self.centre.setFlag(QtWidgets.QGraphicsItem.ItemIgnoresTransformations, True)
        self.fig.addItem(self.centre)

        self.pole = self.fig.plot(pen=pg.mkPen((100, 100, 100, 100), width=3))
        self.pendulum1_trajectory = self.fig.plot(
            pen=pg.mkPen([*tab10_rgb["blue"], 100], width=2)
        )
        self.pendulum2_trajectory = self.fig.plot(
            pen=pg.mkPen([*tab10_rgb["green"], 100], width=2)
        )

        self.pendulum1 = pg.TargetItem(
            size=10,
            symbol="o",
            pen=pg.mkPen(None),
            hoverPen=pg.mkPen(tab10_rgb["red"], width=2),
            brush=pg.mkBrush(tab10_rgb["blue"]),
            hoverBrush=pg.mkBrush(tab10_rgb["blue"]),
        )
        self.pendulum1.sigPositionChanged.connect(self.pendulum1_position_changed)
        self.pendulum1.sigPositionChangeFinished.connect(
            lambda _: self.pendulum1_finished.emit()
        )
        self.pendulum2 = pg.TargetItem(
            size=10,
            symbol="o",
            pen=pg.mkPen(None),
            hoverPen=pg.mkPen(tab10_rgb["red"], width=2),
            brush=pg.mkBrush(tab10_rgb["green"]),
            hoverBrush=pg.mkBrush(tab10_rgb["green"]),
        )
        self.pendulum2.sigPositionChanged.connect(self.pendulum2_position_changed)
        self.pendulum2.sigPositionChangeFinished.connect(
            lambda _: self.pendulum2_finished.emit()
        )

        self.fig.addItem(self.pendulum1)
        self.fig.addItem(self.pendulum2)

    def update_pos(self, pos1, pos2):
        self.pendulum1.blockSignals(True)
        self.pendulum1.setPos((pos1[0], pos1[1]))
        self.pendulum1.blockSignals(False)
        self.pendulum2.blockSignals(True)
        self.pendulum2.setPos((pos2[0], pos2[1]))
        self.pendulum2.blockSignals(False)
        self.pole.setData([0, pos1[0], pos2[0]], [0, pos1[1], pos2[1]])

    def update_trajectory(self, pend1_traj, pend2_traj):
        self.pendulum1_trajectory.setData(pend1_traj)
        self.pendulum2_trajectory.setData(pend2_traj)

    def pendulum1_position_changed(self):
        self.pendulum1_dragged.emit(self.pendulum1.pos().x(), self.pendulum1.pos().y())

    def pendulum2_position_changed(self):
        self.pendulum2_dragged.emit(self.pendulum2.pos().x(), self.pendulum2.pos().y())

    def change_pendulum1_size(self, size):
        self.fig.removeItem(self.pendulum1)

        self.pendulum1 = pg.TargetItem(
            size=size,
            symbol="o",
            pen=pg.mkPen(None),
            hoverPen=pg.mkPen(tab10_rgb["red"], width=2),
            brush=pg.mkBrush(tab10_rgb["blue"]),
            hoverBrush=pg.mkBrush(tab10_rgb["blue"]),
        )
        self.pendulum1.sigPositionChanged.connect(self.pendulum1_position_changed)
        self.pendulum1.sigPositionChangeFinished.connect(
            lambda _: self.pendulum1_finished.emit()
        )
        self.fig.addItem(self.pendulum1)

    def change_pendulum2_size(self, size):
        self.fig.removeItem(self.pendulum2)

        self.pendulum2 = pg.TargetItem(
            size=size,
            symbol="o",
            pen=pg.mkPen(None),
            hoverPen=pg.mkPen(tab10_rgb["red"], width=2),
            brush=pg.mkBrush(tab10_rgb["green"]),
            hoverBrush=pg.mkBrush(tab10_rgb["green"]),
        )
        self.pendulum2.sigPositionChanged.connect(self.pendulum2_position_changed)
        self.pendulum2.sigPositionChangeFinished.connect(
            lambda _: self.pendulum2_finished.emit()
        )
        self.fig.addItem(self.pendulum2)


if __name__ == "__main__":
    app = QtWidgets.QApplication([])
    widget = DisplayWidget()
    widget.show()

    app.exec()
