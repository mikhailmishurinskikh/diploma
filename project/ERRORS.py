import numpy as np

def calc_errors(data_exp, data_sim, mid=(0.1, 0.9), n_dots=200, w_voltage=1, w_time=1, w_start=1):
    """
    data is np.column_stack([t, voltage])
    
    voltage error, time error, start error, full error, %
    """
    
    t_exp = data_exp[:, 0][-1]
    t_sim = data_sim[:, 0][-1]
    time_error = (t_sim - t_exp) / t_exp


    def v_norm(data, m):
        tau = data[:,0] / data[:,0][-1]
        v = data[:,1]
        a = np.interp(m[0], tau, v)
        b = np.interp(m[1], tau, v)

        t = tau[(tau >= m[0]) & (tau <= m[1])]
        v = (np.interp(t, tau, v) - a) / (b - a)
        t_grid = np.linspace(m[0], m[1], n_dots)

        return np.column_stack((t_grid, np.interp(t_grid, t, v)))

    voltage_error = np.sqrt(np.sum((
        v_norm(data_exp, mid)[:,1] - v_norm(data_sim, mid)[:,1]
    )**2) / n_dots)

    
    start_error = (data_exp[:,1][0] - data_sim[:,1][0]) / data_exp[:,1][0]

    err = np.array([voltage_error * 100, time_error * 100, start_error * 100])
    w = np.array([w_voltage, w_time, w_start])
    
    return np.append(err, np.sqrt(np.sum((err * w) **2)))


def penalty():
    return np.append(np.full(3, np.inf), np.inf)