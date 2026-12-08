import os
from datetime import datetime
import numpy as np
import pybamm
from multiprocessing import Pool

from .DFN import DFN
from .DC1 import DC1
from . import ERRORS
from . import PARAMS

class Metropolis:
    def __init__(self, param_names, model_name, data_file, default_params, current_f,
                 n_steps=1000, accept_th=1.5, seed=0, w_voltage=1, w_time=1, w_start=1):
        self.param_names = param_names
        self.params_log = [True if PARAMS.BOUNDS[k][1] == "log" else False for k in param_names]
        self.params = default_params
        self.model_name = model_name
        
        self.data = np.loadtxt(data_file)
        self.t_eval = np.linspace(0, self.data[:, 0][-1] * 1.1, 1000)
        self.w_voltage = w_voltage
        self.w_time = w_time
        self.w_start = w_start
        
        self.model = self.init_model(model_name, current_f)
            
        self.n_steps = n_steps
        self.accept_th = accept_th
        self.step = np.array([PARAMS.BOUNDS[k][0][1] - PARAMS.BOUNDS[k][0][0] for k in self.param_names]) * 0.1
        self.rng = np.random.default_rng(seed)    
        
        self.signs = {k: np.sign(v) for k, v in self.inputs.items()}

        self.theta0 = np.array([
            np.log10(abs(self.inputs[k])) if lg else self.inputs[k]
            for k, lg in zip(self.param_names, self.params_log)
        ])
        self.lower = np.array([PARAMS.BOUNDS[k][0][0] for k in self.param_names])
        self.upper = np.array([PARAMS.BOUNDS[k][0][1] for k in self.param_names])

        self.chain = None
        self.history = None
        self.n_acc = 0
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
    
    
    def find_step(self, n_burn=50, window=25, target=0.25):
        theta = self.theta0.copy()
        n_win = 0

        for i in range(n_burn):
            prop = self.propose(theta)
            out = self.evaluate(prop)

            if out[3] < self.accept_th:
                theta = prop
                n_win += 1

            if (i + 1) % window == 0:
                rate = n_win / window
                self.step = self.step * np.exp(2 * (rate - target))
                self.log(f"adaptation {i + 1} of {n_burn}, rate = {rate:.2f}, step = {self.step}")
                n_win = 0
       
                
    def propose_one(self, theta, j):
        while True:
            prop = theta.copy()
            prop[j] += self.step[j] * self.rng.standard_normal()
            if self.lower[j] <= prop[j] <= self.upper[j]:
                return prop


    def find_step_single(self, n_burn=50, window=25, target=0.25):
        n = len(self.param_names)
        theta = self.theta0.copy()
        n_win = np.zeros(n)
        n_try = np.zeros(n)

        for i in range(n_burn * n):
            j = i % n
            prop = self.propose_one(theta, j)
            out = self.evaluate(prop)

            n_try[j] += 1
            if out[3] < self.accept_th:
                theta = prop
                n_win[j] += 1

            if n_try[j] == window:
                rate = n_win[j] / window
                self.step[j] = self.step[j] * np.exp(2 * (rate - target))
                self.log(f"adaptation {self.param_names[j]}, rate = {rate:.2f}, step = {self.step[j]:.4f}")
                n_win[j] = 0
                n_try[j] = 0


    def evaluate(self, theta):
        run_inputs = dict(self.inputs, **{
            k: self.signs[k] * 10 ** t if lg else t
            for k, t, lg in zip(self.param_names, theta, self.params_log)
        })

        try:
            sol = self.model.run(inputs=run_inputs, t_eval=self.t_eval)

        except Exception:
            return ERRORS.penalty()

        return ERRORS.calc_errors(self.data, np.column_stack([sol.t, sol["voltage"].entries]),
                                  w_voltage=self.w_voltage, w_time=self.w_time, w_start=self.w_start)


    def propose(self, theta):
        while True:
            prop = theta + self.step * self.rng.standard_normal(len(self.param_names))
            if np.all((prop >= self.lower) & (prop <= self.upper)):
                return prop
            
    
    def log(self, text):
        print(text)
        self.log_file.write(text + "\n")
        self.log_file.flush()


    def run(self, folder):
        os.makedirs(folder, exist_ok=True)
        
        path = f"{folder}/{'-'.join(self.param_names)}.log"
        base, ext = os.path.splitext(path)
        counter = 0
        while os.path.exists(path):
            counter += 1
            path = f"{base}({counter}){ext}"

        self.log_file = open(path, "w")
        self.start_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        self.find_step_single()
        self.find_step()        

        theta = self.theta0.copy()
        self.chain = [theta.copy()]
        self.history = [self.evaluate(theta)]
        self.n_acc = 1

        for i in range(self.n_steps):
            prop = self.propose(theta)
            out = self.evaluate(prop)

            if out[3] < self.accept_th:
                theta = prop
                self.n_acc += 1

            self.chain.append(prop.copy())
            self.history.append(out)

            self.log(f"{self.model_name} {'-'.join(self.param_names)} Step {i} of {self.n_steps}, theta = {theta}, accepted percentage: {self.n_acc / (i + 2) * 100:.2f}%")

        self.chain = np.array(self.chain)
        self.history = np.array(self.history)
        self.end_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        accepted = self.history[:, 3] < self.accept_th
        columns = ", ".join(f"log10 {k}" if lg else k for k, lg in zip(self.param_names, self.params_log))

        np.savetxt(f"{folder}/{'-'.join(self.param_names)}__{self.model_name}__W{self.w_voltage}-{self.w_time}-{self.w_start}_{self.n_steps}.data", np.column_stack((self.chain, self.history, accepted)),
            header=f"{columns}, voltage error, time error, start error, full error, accepted\n"
            f"model : {self.model_name}\n"
            f"n_steps = {self.n_steps}\n"
            f"accept_th = {self.accept_th}%\n"
            f"theta0 = {self.theta0}\n"
            f"accepted percentage = {self.n_acc / (self.n_steps + 1) * 100:.2f}%\n"
            f"weights: w_voltage = {self.w_voltage}, w_time = {self.w_time}, w_start = {self.w_start}\n"
            f"start time = {self.start_time}\n"
            f"end time = {self.end_time}"
        )
        
        self.log_file.close()
        
        
def runTask(task, folder):
    if callable(task["default_params"]):
        task = dict(task, default_params=task["default_params"]())
    
    Metropolis(**task).run(folder)


def runPool(tasks, root):
    jobs = [
        (task, os.path.join(root, folder))
        for folder, folder_tasks in tasks.items()
        for task in folder_tasks
    ]

    n_proc = min(len(jobs), os.cpu_count())

    with Pool(processes=n_proc) as pool:
        pool.starmap(runTask, jobs, chunksize=1)