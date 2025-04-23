import qtawesome as qta
from PySide6 import QtGui, QtCore, QtWidgets

from double_pendulum.defs import resource_dir
from double_pendulum.display_widget import DisplayWidget
from double_pendulum.docks import ParamsDock
from double_pendulum.workers import SimulationWorker


class MainWidget(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        self.simulation_update_freq = 100  # Hz

        self.setWindowTitle("Double Pendulum Simulation")
        self.resize(600, 800)
        self.setWindowIcon(QtGui.QIcon(str(resource_dir() / "icon.svg")))

        self.main_widget = QtWidgets.QWidget(parent=self)
        self.main_layout = QtWidgets.QVBoxLayout(self.main_widget)
        self.setCentralWidget(self.main_widget)

        self.params_dock = ParamsDock()
        self.params_dock.model_params_changed.connect(self.model_params_changed)
        self.params_dock.display_params_changed.connect(self.display_params_changed)
        self.addDockWidget(
            QtCore.Qt.DockWidgetArea.BottomDockWidgetArea, self.params_dock
        )

        self.display_widget = DisplayWidget(self)
        self.display_widget.pendulum1_dragged.connect(self.pendulum1_dragged)
        self.display_widget.pendulum2_dragged.connect(self.pendulum2_dragged)
        self.display_widget.pendulum1_finished.connect(self.dragged_finished)
        self.display_widget.pendulum2_finished.connect(self.dragged_finished)
        self.main_layout.addWidget(self.display_widget)

        self.settings_layout = QtWidgets.QHBoxLayout()
        self.settings_layout.addStretch()
        self.main_layout.addLayout(self.settings_layout)

        self.play_button = QtWidgets.QPushButton(self)
        self.play_button.setCheckable(True)
        self.play_button.setChecked(True)
        self.play_button.setIcon(qta.icon("mdi6.play"))
        self.play_button.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Maximum,
            QtWidgets.QSizePolicy.Policy.Maximum,
        )
        self.play_button.clicked.connect(self.play_toggled)
        self.settings_layout.addWidget(self.play_button)

        self.reset_button = QtWidgets.QPushButton(self)
        self.reset_button.setIcon(qta.icon("mdi6.restart"))
        self.reset_button.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Maximum,
            QtWidgets.QSizePolicy.Policy.Maximum,
        )
        self.reset_button.clicked.connect(self.reset_clicked)
        self.settings_layout.addWidget(self.reset_button)

        self.simulation_thread = QtCore.QThread(parent=self)
        self.simulation_worker = SimulationWorker(
            int(1 / self.simulation_update_freq * 1000), parent=self
        )
        self.simulation_worker.moveToThread(self.simulation_thread)
        self.simulation_thread.started.connect(
            self.simulation_worker.start_periodic_work
        )
        self.simulation_thread.start()
        self.params_dock.init_params()

        # periodically update display widget
        self.display_update_timer = QtCore.QTimer()
        self.display_update_timer.timeout.connect(self.update_display)
        self.display_update_timer.start(30)

    def update_display(self):
        self.display_widget.update_pos(*self.simulation_worker.get_current_pos())
        self.display_widget.update_trajectory(
            *self.simulation_worker.get_pendulum_trajectories()
        )

    def pendulum1_dragged(self, x, y):
        self.simulation_worker.model.set_pendulum1(x, y)
        self.update_display()

    def pendulum2_dragged(self, x, y):
        self.simulation_worker.model.set_pendulum2(x, y)
        self.update_display()

    def dragged_finished(self):
        pass

    def play_toggled(self, checked):
        if checked:
            self.play_button.setIcon(qta.icon("mdi6.pause"))
            self.simulation_worker.start_periodic_work()
        else:
            self.play_button.setIcon(qta.icon("mdi6.play"))
            self.simulation_worker.pause_periodic_work()

    def reset_clicked(self):
        self.simulation_worker.reset()

    def model_params_changed(self, param, value):
        self.simulation_worker.model.change_params(**{param: value})

    def display_params_changed(self, param, value):
        if param == "trajectory":
            self.simulation_worker.change_trajectory_length(value)
        elif param == "pendulum1_size":
            self.display_widget.change_pendulum1_size(value)
        elif param == "pendulum2_size":
            self.display_widget.change_pendulum2_size(value)
        self.update_display()


def main():
    app = QtWidgets.QApplication([])
    win = MainWidget()
    win.show()

    app.exec()


if __name__ == "__main__":
    main()
