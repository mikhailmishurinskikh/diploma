from ..metropolis import runPool
from .. import PARAMS


def taskDFN(param_names, nsteps=1000, **kwargs):
    task = dict(
        param_names=param_names,
        model_name="DFN",
        data_file=PARAMS.root / "Chen2020" / "1C.data",
        default_params=PARAMS.paramsDFN,
        current_f="constant",
        n_steps=nsteps,
        accept_th=1.5,
        seed=10
    )
    task.update(kwargs)
    return task


def taskDC(param_names, nsteps=1000, **kwargs):
    task = dict(
        param_names=param_names,
        model_name="DC1",
        data_file=PARAMS.root / "Chen2020" / "1C.data",
        default_params=PARAMS.paramsDC1,
        current_f="constant",
        n_steps=nsteps,
        accept_th=1.5,
        seed=10,
        w_start=0
    )
    task.update(kwargs)
    return task


if __name__ == "__main__":
    tasks = {
        "walk": [
            # taskDFN(("D_s_anode", "D_s_cathode", "R_p_anode", "R_p_cathode"), nsteps=10000),
            # taskDC(("s_anode", "s_cathode", "a_anode", "a_cathode"), nsteps=10000)
        ],
        "pairs": [
            # taskDFN(("Fk_cathode", "D_s_cathode")),
            # taskDFN(("Fk_anode", "D_s_anode")),
            # taskDFN(("Fk_cathode", "Fk_anode")),
            # taskDFN(("D_s_cathode", "D_s_anode")),
            # taskDFN(("R_p_cathode", "D_s_cathode")),
            # taskDFN(("R_p_anode", "D_s_anode")),
            # taskDFN(("R_p_anode", "R_p_cathode")),
            # taskDFN(("R_p_cathode", "Fk_cathode")),
            # taskDFN(("R_p_anode", "Fk_anode")),

            # taskDC(("s_cathode", "a_cathode")),
            # taskDC(("s_anode", "a_anode")),
            # taskDC(("s_cathode", "s_anode")),
            # taskDC(("a_cathode", "a_anode")),
            # taskDC(("s_cathode", "a_anode")),
            # taskDC(("s_anode", "a_cathode")),
        ],
        "init": [
            # taskDFN(("theta_anode", "theta_cathode"), w_time=1, w_voltage=0, w_start=0, accept_th=0.5),
            # taskDFN(("C_max_anode", "C_max_cathode"), w_time=1, w_voltage=0, w_start=0, accept_th=0.5),
            # taskDFN(("theta_cathode", "C_max_cathode"), w_time=1, w_voltage=0, w_start=0, accept_th=0.5),
            # taskDFN(("theta_anode", "C_max_anode"), w_time=1, w_voltage=0, w_start=0, accept_th=0.5),
            
            # taskDFN(("theta_anode", "theta_cathode"), w_time=0, w_voltage=0, w_start=1, accept_th=0.5),
            # taskDFN(("C_max_anode", "C_max_cathode"), w_time=0, w_voltage=0, w_start=1, accept_th=0.5),
            # taskDFN(("theta_cathode", "C_max_cathode"), w_time=0, w_voltage=0, w_start=1, accept_th=0.5),
            # taskDFN(("theta_anode", "C_max_anode"), w_time=0, w_voltage=0, w_start=1, accept_th=0.5),
            
            # taskDFN(("theta_anode", "theta_cathode"), w_time=1, w_voltage=0, w_start=1, accept_th=0.5),
            # taskDFN(("C_max_anode", "C_max_cathode"), w_time=1, w_voltage=0, w_start=1, accept_th=0.5),
            # taskDFN(("theta_cathode", "C_max_cathode"), w_time=1, w_voltage=0, w_start=1, accept_th=0.5),
            # taskDFN(("theta_anode", "C_max_anode"), w_time=1, w_voltage=0, w_start=1, accept_th=0.5),
        ],
        # "time": [
        #     taskDFN(("R_p_cathode", "D_s_cathode"), accept_th=0.5, w_voltage=0, w_time=1, w_start=0),
        #     taskDFN(("R_p_anode", "D_s_anode"), accept_th=0.5, w_voltage=0, w_time=1, w_start=0),
        #     taskDFN(("R_p_cathode", "R_p_anode"), accept_th=0.5, w_voltage=0, w_time=1, w_start=0),
        #     taskDFN(("D_s_cathode", "D_s_anode"), accept_th=0.5, w_voltage=0, w_time=1, w_start=0),

        #     taskDC(("s_cathode", "a_cathode"), accept_th=0.5, w_voltage=0, w_time=1, w_start=0),
        #     taskDC(("s_anode", "a_anode"), accept_th=0.5, w_voltage=0, w_time=1, w_start=0),
        #     taskDC(("s_cathode", "s_anode"), accept_th=0.5, w_voltage=0, w_time=1, w_start=0),
        #     taskDC(("a_cathode", "a_anode"), accept_th=0.5, w_voltage=0, w_time=1, w_start=0),
        # ],
        # "start": [
        #     taskDFN(("R_p_cathode", "D_s_cathode"), accept_th=0.5, w_voltage=0, w_time=0, w_start=1),
        #     taskDFN(("R_p_anode", "D_s_anode"), accept_th=0.5, w_voltage=0, w_time=0, w_start=1),
        #     taskDFN(("R_p_cathode", "R_p_anode"), accept_th=0.5, w_voltage=0, w_time=0, w_start=1),
        #     taskDFN(("D_s_cathode", "D_s_anode"), accept_th=0.5, w_voltage=0, w_time=0, w_start=1),
        # ],
        "extra": [
            taskDFN(("theta_cathode", "Fk_anode"), accept_th=0.5, w_voltage=0, w_time=0, w_start=1),
            taskDFN(("theta_anode", "eps_s_anode", "C_max_anode"), accept_th=0.5, w_voltage=0, w_time=1, w_start=0),
        ]
    }

    runPool(tasks, PARAMS.root / "Chen2020" / "results")