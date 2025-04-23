import warnings

import numpy as np

from double_pendulum.model.symbolic import (
    generate_diff_func,
    generate_polar_to_cartesian_funcs,
    generate_pos_to_theta_funcs,
)


class DoublePendulum:
    def __init__(
        self,
        mass1,
        mass2,
        length1,
        length2,
        gravity=9.81,
        initial_state=(0, 0, 0, 0),  # theta_1, dtheta_1, theta_2, dtheta_2
    ):
        self.params = {
            "mass1": mass1,
            "mass2": mass2,
            "length1": length1,
            "length2": length2,
            "gravity": gravity,
        }

        self.ddtheta_1_func, self.ddtheta_2_func = generate_diff_func(
            **self.params,
        )

        self.x_1_func, self.y_1_func, self.x_2_func, self.y_2_func = (
            generate_polar_to_cartesian_funcs(
                self.params["length1"],
                self.params["length2"],
            )
        )

        self.pendulum1_kine_sols, self.pendulum2_kine_sols = (
            generate_pos_to_theta_funcs(
                self.params["length1"],
                self.params["length2"],
            )
        )

        self.initial_state = initial_state
        self.state = np.array(self.initial_state)

    def change_params(self, **kwargs):
        for key, value in kwargs.items():
            self.params[key] = value
        self.ddtheta_1_func, self.ddtheta_2_func = generate_diff_func(
            **self.params,
        )
        self.x_1_func, self.y_1_func, self.x_2_func, self.y_2_func = (
            generate_polar_to_cartesian_funcs(
                self.params["length1"],
                self.params["length2"],
            )
        )

        self.pendulum1_kine_sols, self.pendulum2_kine_sols = (
            generate_pos_to_theta_funcs(
                self.params["length1"],
                self.params["length2"],
            )
        )

    def get_current_pos(self):
        return self.get_pos(self.state[0], self.state[2])

    def get_pos(self, theta_1, theta_2):
        x1 = self.x_1_func(theta_1, theta_2)
        y1 = self.y_1_func(theta_1, theta_2)
        x2 = self.x_2_func(theta_1, theta_2)
        y2 = self.y_2_func(theta_1, theta_2)
        return (x1, y1), (x2, y2)

    def update(self, dt):
        self.state = self.rk4_integrate(self.state, dt)

    def rk4_integrate(self, state, dt):
        k1 = self.rhs(*state)
        k2 = self.rhs(*(state + dt / 2 * k1))
        k3 = self.rhs(*(state + dt / 2 * k2))
        k4 = self.rhs(*(state + dt * k3))
        return state + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)

    def rhs(self, theta_1, dtheta_1, theta_2, dtheta_2):
        return np.array(
            (
                dtheta_1,
                self.ddtheta_1_func(theta_1, dtheta_1, theta_2, dtheta_2),
                dtheta_2,
                self.ddtheta_2_func(theta_1, dtheta_1, theta_2, dtheta_2),
            )
        )

    def set_pendulum1(self, new_x1, new_y1):
        self.state[0] = np.atan2(new_y1, new_x1) + np.pi / 2
        self.state[1] = 0

    def set_pendulum2(self, new_x2, new_y2):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", category=RuntimeWarning)
            new_thetas = [
                a for a in self.get_possible_angles_from_end_pos(new_x2, new_y2)
            ]

            new_pend1_points = [
                np.array((self.x_1_func(new_t1, new_t2), self.y_1_func(new_t1, new_t2)))
                for new_t1, new_t2 in new_thetas
            ]

            theta1, theta2 = self.state[0], self.state[2]
            current_pend1 = np.array(
                (
                    self.x_1_func(theta1, theta2),
                    self.y_1_func(theta1, theta2),
                )
            )
        diff = [
            np.linalg.norm(new_point - current_pend1) for new_point in new_pend1_points
        ]
        new_theta1, new_theta2 = new_thetas[np.argmin(diff)]

        if np.isnan(new_theta1) or np.isnan(new_theta2):
            new_theta1 = np.atan2(new_y2, new_x2) + np.pi / 2
            new_theta2 = np.atan2(new_y2, new_x2) + np.pi / 2
        self.state[0] = new_theta1
        self.state[1] = 0
        self.state[2] = new_theta2
        self.state[3] = 0

    def get_possible_angles_from_end_pos(self, x2, y2):
        return [(f[0](x2, y2), f[1](x2, y2)) for f in self.pendulum2_kine_sols]

    def reset(self):
        self.state = np.array(self.initial_state)


if __name__ == "__main__":
    # simulate
    step = 0.01  # seconds
    double_pendulum = DoublePendulum(1, 1, 1, 1, 9.81)
    t = 0

    data = []
    for i in range(int(100 / step)):
        double_pendulum.update(step)
        pos = double_pendulum.get_current_pos()
        data.append((t, *pos[0], *pos[1]))
        t += step
    data = np.array(data)
