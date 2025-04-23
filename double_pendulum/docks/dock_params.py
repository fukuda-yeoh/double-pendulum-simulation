from PySide6 import QtWidgets, QtCore

from double_pendulum.custom_components import SpinBoxSlider


class ParamsDock(QtWidgets.QDockWidget):
    model_params_changed = QtCore.Signal(str, float)
    display_params_changed = QtCore.Signal(str, float)

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Parameters")
        self.dock_contents = QtWidgets.QFrame(parent=self)
        self.setWidget(self.dock_contents)
        self.dock_layout = QtWidgets.QHBoxLayout(self.dock_contents)

        self.model_groupbox = QtWidgets.QGroupBox("Model Parameters")
        self.dock_layout.addWidget(self.model_groupbox)
        self.model_layout = QtWidgets.QVBoxLayout(self.model_groupbox)

        self.model_form_layout = QtWidgets.QFormLayout()
        self.model_layout.addLayout(self.model_form_layout)

        self.setFeatures(
            self.DockWidgetFeature.DockWidgetMovable
            | self.DockWidgetFeature.DockWidgetFloatable
        )

        self.model_sliders = []

        self.add_model_slider(
            label="Mass 1",
            param="mass1",
            decimals=2,
            step=0.01,
            slider_range=(1, 10),
            default_value=1,
        )
        self.add_model_slider(
            label="Mass 2",
            param="mass2",
            decimals=2,
            step=0.01,
            slider_range=(1, 10),
            default_value=1,
        )
        self.add_model_slider(
            label="Length 1",
            param="length1",
            decimals=2,
            step=0.01,
            slider_range=(1, 10),
            default_value=1,
        )
        self.add_model_slider(
            label="Length 2",
            param="length2",
            decimals=2,
            step=0.01,
            slider_range=(1, 10),
            default_value=1,
        )

        self.display_groupbox = QtWidgets.QGroupBox("Display Parameters")
        self.dock_layout.addWidget(self.display_groupbox)
        self.display_layout = QtWidgets.QVBoxLayout(self.display_groupbox)

        self.display_form_layout = QtWidgets.QFormLayout()
        self.display_layout.addLayout(self.display_form_layout)

        self.trajectory_length_slider = SpinBoxSlider(
            decimals=2,
            orientation=QtCore.Qt.Horizontal,
            parent=self,
        )
        self.trajectory_length_slider.setSingleStep(0.01)
        self.trajectory_length_slider.setRange(0.01, 10)
        self.trajectory_length_slider.setValue(3)
        self.trajectory_length_slider.spinbox.setSuffix("s")
        self.trajectory_length_slider.valueChanged.connect(
            lambda a: self.display_params_changed.emit("trajectory", a)
        )
        self.display_form_layout.addRow("Trajectory", self.trajectory_length_slider)

        self.pendulum1_size_slider = SpinBoxSlider(
            decimals=0,
            orientation=QtCore.Qt.Horizontal,
            parent=self,
        )
        self.pendulum1_size_slider.setSingleStep(1)
        self.pendulum1_size_slider.setRange(1, 30)
        self.pendulum1_size_slider.setValue(10)
        self.pendulum1_size_slider.valueChanged.connect(
            lambda a: self.display_params_changed.emit("pendulum1_size", a)
        )
        self.display_form_layout.addRow("Pendulum 1 Size", self.pendulum1_size_slider)

        self.pendulum2_size_slider = SpinBoxSlider(
            decimals=0,
            orientation=QtCore.Qt.Horizontal,
            parent=self,
        )
        self.pendulum2_size_slider.setSingleStep(1)
        self.pendulum2_size_slider.setRange(0, 30)
        self.pendulum2_size_slider.setValue(10)
        self.pendulum2_size_slider.valueChanged.connect(
            lambda a: self.display_params_changed.emit("pendulum2_size", a)
        )
        self.display_form_layout.addRow("Pendulum 2 Size", self.pendulum2_size_slider)

    def init_params(self):
        for slider in self.model_sliders:
            self.model_params_changed.emit(slider.objectName(), slider.value())
        self.display_params_changed.emit(
            "trajectory", self.trajectory_length_slider.value()
        )
        self.display_params_changed.emit(
            "pendulum1_size", self.pendulum1_size_slider.value()
        )
        self.display_params_changed.emit(
            "pendulum2_size", self.pendulum2_size_slider.value()
        )

    def add_model_slider(
        self,
        label: str,
        param: str,
        decimals: int = 2,
        step: float = 0.01,
        slider_range: tuple = (1, 10),
        default_value: float = 1,
        unit="",
        orientation=QtCore.Qt.Horizontal,
    ):

        slider = SpinBoxSlider(
            decimals=decimals,
            orientation=orientation,
            parent=self,
        )
        slider.setSingleStep(step)
        slider.setRange(*slider_range)
        slider.setValue(default_value)
        slider.spinbox.setSuffix(unit)
        slider.setObjectName(param)
        slider.valueChanged.connect(lambda a: self.model_params_changed.emit(param, a))
        self.model_form_layout.addRow(label, slider)
        self.model_sliders.append(slider)


if __name__ == "__main__":
    app = QtWidgets.QApplication([])
    widget = ParamsDock()
    widget.show()

    app.exec()
