import time

import numpy as np
from PySide6 import QtCore

from double_pendulum.model import DoublePendulum


class SimulationWorker(QtCore.QObject):
    def __init__(
        self,
        interval_ms,
        mass1=1,
        mass2=1,
        length1=1,
        length2=1,
        gravity=9.81,
        initial_state=(0, 0, 0, 0),
        trajectory_time=3,
        parent=None,
    ):
        super().__init__(parent=parent)

        self.model = DoublePendulum(
            mass1, mass2, length1, length2, gravity, initial_state
        )

        self.interval_ms = interval_ms
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.run_task)
        self.prev_time = time.time()

        trajectory_length = int(trajectory_time / self.interval_ms * 1000)
        self.pend1_trajectory = np.full((trajectory_length, 2), np.nan)
        self.pend2_trajectory = np.full((trajectory_length, 2), np.nan)

    def change_trajectory_length(self, trajectory_time):
        trajectory_length = int(trajectory_time / self.interval_ms * 1000)

        temp = np.full((trajectory_length, 2), np.nan)
        if temp.shape[0] > self.pend1_trajectory.shape[0]:
            temp[-self.pend1_trajectory.shape[0] :, :] = self.pend1_trajectory
        else:
            temp = self.pend1_trajectory[-temp.shape[0] :, :]
        self.pend1_trajectory = temp

        temp = np.full((trajectory_length, 2), np.nan)
        if temp.shape[0] > self.pend2_trajectory.shape[0]:
            temp[-self.pend2_trajectory.shape[0] :, :] = self.pend2_trajectory
        else:
            temp = self.pend2_trajectory[-temp.shape[0] :, :]
        self.pend2_trajectory = temp

    def start_periodic_work(self):
        self.timer.start(self.interval_ms)
        self.prev_time = time.time()

    def pause_periodic_work(self):
        self.timer.stop()

    def get_current_pos(self):
        return self.model.get_current_pos()

    def get_pendulum_trajectories(self):
        return self.pend1_trajectory, self.pend2_trajectory

    def run_task(self):
        dt = time.time() - self.prev_time
        self.prev_time = time.time()
        self.model.update(dt)

        pend1, pend2 = self.model.get_current_pos()
        self.pend1_trajectory[:-1, :] = self.pend1_trajectory[1:, :]
        self.pend1_trajectory[-1:, :] = np.array(pend1)
        self.pend2_trajectory[:-1, :] = self.pend2_trajectory[1:, :]
        self.pend2_trajectory[-1:, :] = np.array(pend2)

    def reset(self):
        self.model.reset()
        self.pend1_trajectory.fill(np.nan)
        self.pend2_trajectory.fill(np.nan)
        self.run_task()
