import numpy as np

def calc_errors(data_exp, data_sim, w_voltage=1, w_time=1, w_start=1):
    """
    data is np.column_stack([t, voltage])
    
    voltage error, time error, start error, full error, %
    """
    
    t_exp = data_exp[:, 0][-1]
    t_sim = data_sim[:, 0][-1]
    time_error = (t_sim - t_exp) / t_exp
    
    t_rmse = np.arange(0, int(t_exp * 0.9) + 1)
    voltage_error = np.sqrt(np.sum((
        np.interp(t_rmse, data_exp[:,0], data_exp[:,1]) -
        np.interp(t_rmse, data_sim[:,0], data_sim[:,1])
    )**2) / t_rmse.shape[0]) / np.mean(data_exp[:, 1])
    
    start_error = (data_exp[:,1][0] - data_sim[:,1][0]) / data_exp[:,1][0]

    err = np.array([voltage_error * 100, time_error * 100, start_error * 100])
    w = np.array([w_voltage, w_time, w_start])
    
    return np.append(err, np.sqrt(np.sum((err * w) **2)))


def penalty():
    return np.append(np.full(3, np.inf), np.inf)


BOUNDS = {
    "Fk_anode":    (-9, -2),
    "Fk_cathode":  (-9, -2),
    "D_s_anode":   (-17, -9),
    "D_s_cathode": (-17, -9),
    "R_p_anode":   (-7, -4),
    "R_p_cathode": (-7, -4),
    "s_anode":     (0, 5),
    "s_cathode":   (0, 5),
    "a_anode":     (3, 8),
    "a_cathode":   (3, 8),
}