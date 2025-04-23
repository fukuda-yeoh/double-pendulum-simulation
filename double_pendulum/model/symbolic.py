import sympy as sp

# Creates symbolic variables
t, g, m_1, m_2, l_1, l_2 = sp.symbols("t, g, m_1, m_2, l_1, l_2")

theta_1 = sp.Function("theta_1")
theta_2 = sp.Function("theta_2")

# position equation
x_1 = l_1 * sp.sin(theta_1(t))
y_1 = -l_1 * sp.cos(theta_1(t))
x_2 = x_1 + l_2 * sp.sin(theta_2(t))
y_2 = y_1 - l_2 * sp.cos(theta_2(t))

# velocity equations
dx_1 = x_1.diff(t)
dx_2 = x_2.diff(t)
dy_1 = y_1.diff(t)
dy_2 = y_2.diff(t)

# kinetic energy
T = 1 / 2 * m_1 * (dx_1**2 + dy_1**2) + 1 / 2 * m_2 * (dx_2**2 + dy_2**2)

# potential energy
V = m_1 * g * y_1 + m_2 * g * y_2

# Lagrangian
L = T - V

# Lagrange Terms:
dL_dtheta_1 = L.diff(theta_1(t))
dL_dtheta_1_dt = L.diff(theta_1(t).diff(t)).diff(t)
dL_dtheta_2 = L.diff(theta_2(t))
dL_dtheta_2_dt = L.diff(theta_2(t).diff(t)).diff(t)

# Euler-Lagrange Equations: dL/dq - d/dt(dL/ddq) = 0
theta_1_eqn = sp.Eq(dL_dtheta_1 - dL_dtheta_1_dt, 0)
theta_2_eqn = sp.Eq(dL_dtheta_2 - dL_dtheta_2_dt, 0)

# Simplify
theta_1_eqn = sp.simplify(theta_1_eqn)
theta_2_eqn = sp.simplify(theta_2_eqn)

soln = sp.solve(
    [theta_1_eqn, theta_2_eqn],
    (
        theta_1(t).diff(t).diff(t),
        theta_2(t).diff(t).diff(t),
    ),
)


def generate_diff_func(gravity, mass1, mass2, length1, length2):
    subs = dict(
        g=gravity,
        m_1=mass1,
        m_2=mass2,
        l_1=length1,
        l_2=length2,
    )
    ddtheta_1 = soln[theta_1(t).diff(t).diff(t)].subs(subs)
    ddtheta_2 = soln[theta_2(t).diff(t).diff(t)].subs(subs)
    function_input = (theta_1(t), theta_1(t).diff(t), theta_2(t), theta_2(t).diff(t))
    ddtheta_1_func = sp.lambdify(function_input, ddtheta_1, "numpy")
    ddtheta_2_func = sp.lambdify(function_input, ddtheta_2, "numpy")
    return ddtheta_1_func, ddtheta_2_func


# kinematic model
x_1_symbol, y_1_symbol, x_2_symbol, y_2_symbol = sp.symbols("x_1, y_1, x_2,y_2")
theta_3 = theta_2(t) - theta_1(t)


# relationship between theta2 and distance from arm base
distance_eqn = sp.Eq(
    y_2_symbol**2 + x_2_symbol**2,
    (l_1**2 + l_2**2) - 2 * l_1 * l_2 * sp.cos(sp.pi - theta_3),
)

# relationship between among theta_1, theta_2, and resultant angle
angle_eqn = sp.Eq(
    sp.atan2(x_2_symbol, -y_2_symbol),
    sp.atan2(l_2 * sp.sin(theta_3), l_1 + l_2 * sp.cos(theta_3)) + theta_1(t),
)

pendulum2_kine_soln = sp.solve(
    [
        distance_eqn,
        angle_eqn,
    ],
    [theta_1(t), theta_2(t)],
    simplify=True,
)
pendulum1_kine_soln = sp.solve(
    [
        sp.Eq(x_1_symbol, x_1),
        sp.Eq(y_1_symbol, y_1),
    ],
    [theta_1(t)],
)


def generate_polar_to_cartesian_funcs(length1, length2):
    subs = dict(
        l_1=length1,
        l_2=length2,
    )
    function_input = (theta_1(t), theta_2(t))
    x_1_func = sp.lambdify(function_input, x_1.subs(subs), "numpy")
    y_1_func = sp.lambdify(function_input, y_1.subs(subs), "numpy")
    x_2_func = sp.lambdify(function_input, x_2.subs(subs), "numpy")
    y_2_func = sp.lambdify(function_input, y_2.subs(subs), "numpy")

    return x_1_func, y_1_func, x_2_func, y_2_func


def generate_pos_to_theta_funcs(length1, length2):
    subs = dict(
        l_1=length1,
        l_2=length2,
    )
    pendulum1_func = [
        sp.lambdify(y_1_symbol, pendulum1_kine_soln[0][0].subs(subs), "numpy"),
        sp.lambdify(y_1_symbol, pendulum1_kine_soln[1][0].subs(subs), "numpy"),
    ]

    pendulum2_function_input = (x_2_symbol, y_2_symbol)
    pendulum2_funcs = []
    for single_sol in pendulum2_kine_soln:
        pair_func = [
            sp.lambdify(pendulum2_function_input, single_sol[0].subs(subs), "numpy"),
            sp.lambdify(pendulum2_function_input, single_sol[1].subs(subs), "numpy"),
        ]
        pendulum2_funcs.append(pair_func)

    return pendulum1_func, pendulum2_funcs
