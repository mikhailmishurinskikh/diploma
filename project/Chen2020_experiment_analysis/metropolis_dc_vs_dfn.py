from ..metropolis import *

if __name__ == "__main__":
    m = Metropolis(
        param_names=["D_s_anode", "D_s_cathode"],
        params_log=[True, True],
        step=[1, 1],
        model_name="DFN",
        data_file="data1C.data",
        default_params=PARAMS.paramsDFN(),
        current_f="constant",
        n_steps=10,
        accept_th=1.5,
        seed=10
    )
    
    m.run("ex")