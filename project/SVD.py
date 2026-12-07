import os
from datetime import datetime
import numpy as np

from .DFN import DFN
from .DC1 import DC1
from . import PARAMS

class Sensitivity:
    def __init__(self, model_name, data_file, default_params, current_f,
                 rel_step=1e-2, log_step=1e-2, mid=(0.1, 0.9), n_pts=50, name=None):
        self.param_names = [k for k in default_params.keys() if k in PARAMS.BOUNDS]
        self.params_log = [True if PARAMS.BOUNDS[k][1] == "log" else False for k in self.param_names]
        self.params = default_params
        self.model_name = model_name

        self.data = np.loadtxt(data_file)
        self.t_eval = np.linspace(0, self.data[:, 0][-1] * 1.3, 2000)
        self.mid = mid
        self.n_pts = n_pts

        self.model = self.init_model(model_name, current_f)

        self.signs = {k: np.sign(v) for k, v in self.inputs.items()}

        self.theta0 = np.array([
            np.log10(abs(self.inputs[k])) if lg else self.inputs[k]
            for k, lg in zip(self.param_names, self.params_log)
        ])
        self.lower = np.array([PARAMS.BOUNDS[k][0][0] for k in self.param_names])
        self.upper = np.array([PARAMS.BOUNDS[k][0][1] for k in self.param_names])
        self.h = np.array([log_step if lg else rel_step * abs(t0) for lg, t0 in zip(self.params_log, self.theta0)])

        self.start_time = None
        self.end_time = None


    def init_model(self, model_name, current_f):
        if model_name == "DFN":
            model = DFN()
            grid = (30, 30)

        elif model_name == "DC1":
            model = DC1()
            grid = (30, )

        else:
            raise ValueError(f"unknown model: {model_name}")

        self.inputs = {name: self.params[name] for name in self.param_names}

        for name in self.param_names:
            self.params[name] = "[input]"

        if current_f == "constant":
            self.params["I"] = np.mean(self.data[:,2]) / 0.1027
        else:
            self.params["I"] = current_f

        model.init(self.params, *grid)
        return model


    def evaluate(self, theta):
        run_inputs = dict(self.inputs, **{
            k: self.signs[k] * 10 ** t if lg else self.signs[k] * t
            for k, t, lg in zip(self.param_names, theta, self.params_log)
        })

        return self.model.run(inputs=run_inputs, t_eval=self.t_eval)


    def log(self, text):
        print(text)
        self.log_file.write(text + "\n")
        self.log_file.flush()


    def run_model(self):
        sol0 = self.evaluate(self.theta0)
        self.log(f"base: V0 = {sol0["voltage"].entries[0]:.4f}, t_end = {sol0.t[-1]:.1f}")

        out = []
        for j, name in enumerate(self.param_names):
            e = np.zeros(len(self.param_names))
            e[j] = 1.0

            hp = self.h[j]
            hm = self.h[j]
            sp = self.evaluate(self.theta0 + hp * e)
            sm = self.evaluate(self.theta0 - hm * e)

            out.append((sp, hp, sm, hm))
            self.log(f"calculate {j + 1} of {len(self.param_names)}: {name}, h+ = {hp:.4g}, h- = {hm:.4g}")

        return sol0, out


    def derivative(self, q, out):
        d = np.array([(q(sp) - q(sm)) / (hp + hm) for sp, hp, sm, hm in out])
        return d * (self.upper - self.lower)


    def svd_middle(self, sol0, out):
        mid = np.linspace(self.mid[0], self.mid[1], self.n_pts)

        def v_norm(sol, t):
            tau = sol.t / sol.t[-1]
            v = sol["voltage"].entries
            a = np.interp(self.mid[0], tau, v)
            b = np.interp(self.mid[1], tau, v)
            return np.interp(t, tau, (v - a) / (b - a))

        J = np.array([
            self.derivative(
                lambda sol, t=t: v_norm(sol, t),
                out
            )
            for t in mid
        ])

        _, s, Wt = np.linalg.svd(J, full_matrices=False)
        return s, Wt


    def run(self, folder):
        os.makedirs(folder, exist_ok=True)
        
        path = f"{folder}/sensitivity.log"
        base, ext = os.path.splitext(path)
        counter = 0
        while os.path.exists(path):
            counter += 1
            path = f"{base}({counter}){ext}"

        self.log_file = open(path, "w")
        
        self.start_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        sol0, out = self.run_model()

        t_end_sens = self.derivative(lambda sol: sol.t[-1], out)
        start_sens = self.derivative(lambda sol: sol["voltage"].entries[0], out)
        s, Wt = self.svd_middle(sol0, out)

        self.save(folder, t_end_sens, start_sens, s, Wt)

        self.log_file.close()


    def save(self, folder, t_end_sens, start_sens, s, Wt):
        array = np.column_stack((t_end_sens, start_sens))

        header = (
            f"model : {self.model_name}\n"
            f"parameters (rows): {', '.join(self.param_names)}\n"
            f"columns: d(t_end)/dz, d(V0)/dz\n"
            f"steps = {self.h}\n"
            f"start time = {self.start_time}\n"
            f"end time = {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )

        np.savetxt(f"{folder}/sens_deriv__{self.name if self.name else self.model_name}.data", array, header=header)

        V = Wt.T

        header = (
            f"model : {self.model_name}\n"
            f"parameters (rows): {', '.join(self.param_names)}\n"
            f"columns: singular_values, v1..v{len(s)} (right singular vectors)\n"
            f"start time = {self.start_time}\n"
            f"end time = {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )

        np.savetxt(f"{folder}/sens_SVD__{self.name if self.name else self.model_name}.data", np.column_stack((s, V)), header=header)


def runTask(task, folder):
    if callable(task["default_params"]):
        task = dict(task, default_params=task["default_params"]())

    Sensitivity(**task).run(folder)