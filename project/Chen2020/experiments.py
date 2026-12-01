from ..metropolis import runPool
from .. import PARAMS


def taskDFN(param_names, nsteps=1000):
    return dict(
        param_names=param_names,
        params_log=[True] * len(param_names),
        step=[1] * len(param_names),
        model_name="DFN",
        data_file=PARAMS.root / "Chen2020" / "data1C.data",
        default_params=PARAMS.paramsDFN,
        current_f="constant",
        n_steps=nsteps,
        accept_th=1.5,
        seed=10
    )


def taskDC(param_names, nsteps=1000):
    return dict(
        param_names=param_names,
        params_log=[True] * len(param_names),
        step=[1] * len(param_names),
        model_name="DC1",
        data_file=PARAMS.root / "Chen2020" / "data1C.data",
        default_params=PARAMS.paramsDC1,
        current_f="constant",
        n_steps=nsteps,
        accept_th=1.5,
        seed=10,
        w_start=0
    )


if __name__ == "__main__":
    tasks = {
        "walk": [
            taskDFN(("D_s_anode", "D_s_cathode", "R_p_anode", "R_p_cathode"), nsteps=10000),
            taskDC(("s_anode", "s_cathode", "a_anode", "a_cathode"), nsteps=10000),
        ],
        "pairs": [
            taskDFN(("Fk_cathode", "D_s_cathode")),
            taskDFN(("Fk_anode", "D_s_anode")),
            taskDFN(("Fk_cathode", "Fk_anode")),
            taskDFN(("D_s_cathode", "D_s_anode")),
            taskDFN(("R_p_cathode", "D_s_cathode")),
            taskDFN(("R_p_anode", "D_s_anode")),
            taskDFN(("R_p_cathode", "Fk_cathode")),
            taskDFN(("R_p_anode", "Fk_anode")),

            taskDC(("s_cathode", "a_cathode")),
            taskDC(("s_anode", "a_anode")),
            taskDC(("s_cathode", "s_anode")),
            taskDC(("a_cathode", "a_anode")),
            taskDC(("s_cathode", "a_anode")),
            taskDC(("s_anode", "a_cathode")),
        ],
    }

    runPool(tasks, PARAMS.root / "Chen2020" / "results")