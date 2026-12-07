from scipy.optimize import least_squares
from .. import PARAMS, ERRORS
from ..DFN import DFN
import numpy as np
import matplotlib.pyplot as plt

def theta_optimize(d, params, w_voltage, w_time, w_start):
    data = np.loadtxt(d)
    dfn = DFN()
    
    theta0 = (
        params["theta_anode"],
        params["theta_cathode"]
    )
    
    params["I"] = lambda t: np.mean(data[:,2]) / 0.1027
    params["theta_anode"] = "[input]"
    params["theta_cathode"] = "[input]"
    
    t_eval = np.linspace(0, data[:,0][-1] * 1.1, 1000)
    
    dfn.init(params, 30, 30)
    
    def optimize(theta):
        try:
            sol = dfn.run({
                "theta_anode" : theta[0],
                "theta_cathode" : theta[1]
            }, t_eval=t_eval)
        
        except Exception as e:
            print("penalty")
            return ERRORS.penalty()
        
        errors = ERRORS.calc_errors(
            data, np.column_stack([sol.t, sol["voltage"].entries]),
            w_voltage=w_voltage, w_time=w_time, w_start=w_start
        )
        
        print(f"voltage error = {errors[0]}; time error = {errors[1]}; start error = {errors[2]}")
        return errors
    
    fit = least_squares(
        optimize,
        theta0,
        diff_step=1e-2
    )
    
    dfn = DFN()    
    theta = fit.x
    params["theta_anode"] = theta[0]
    params["theta_cathode"] = theta[1]
    
    dfn.init(params, 30, 30)
    sol = dfn.run({}, t_eval)
    
    plt.figure()
    plt.plot(sol.t, sol["voltage"].entries, label="model")
    plt.plot(data[:,0], data[:,1], label="experiment")
    plt.legend()
    
    return params, fit.status


def Ds_optimize(d, params, w_voltage, w_time, w_start):
    data = np.loadtxt(d)
    dfn = DFN()
    
    log_Ds0 = (
        np.log10(params["R_p_cathode"]),
        np.log10(params["D_s_cathode"])
    )
    
    params["I"] = lambda t: np.mean(data[:,2]) / 0.1027
    params["R_p_cathode"] = "[input]"
    params["D_s_cathode"] = "[input]"
    
    t_eval = np.linspace(0, data[:,0][-1] * 1.1, 1000)
    
    dfn.init(params, 30, 30)
    
    def optimize(log_Ds):
        try:
            sol = dfn.run({
                "R_p_cathode" : 10 ** log_Ds[0],
                "D_s_cathode" : 10 ** log_Ds[1]
            }, t_eval=t_eval)
        
        except Exception as e:
            print("penalty")
            return ERRORS.penalty()
        
        errors = ERRORS.calc_errors(
            data, np.column_stack([sol.t, sol["voltage"].entries]),
            w_voltage=w_voltage, w_time=w_time, w_start=w_start
        )
        
        print(f"voltage error = {errors[0]}; time error = {errors[1]}; start error = {errors[2]}")
        return errors
    
    fit = least_squares(
        optimize,
        log_Ds0,
        diff_step=1e-2
    )
    
    dfn = DFN()    
    log_Ds = fit.x
    params["R_p_cathode"] = 10 ** log_Ds[0]
    params["D_s_cathode"] = 10 ** log_Ds[1]
    
    dfn.init(params, 30, 30)
    sol = dfn.run({}, t_eval)
    
    plt.figure()
    plt.plot(sol.t, sol["voltage"].entries, label="model")
    plt.plot(data[:,0], data[:,1], label="experiment")
    plt.legend()
    
    return params, fit.status


if __name__ == "__main__":
    params, st = theta_optimize(PARAMS.root / "CellA_RPT0" / "01C.data", PARAMS.paramsDFN(), 0, 1, 1)
    params, st = Ds_optimize(PARAMS.root / "CellA_RPT0" / "05C.data", params, 1, 0, 0)
    plt.show()