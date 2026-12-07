from ..SVD import runTask
from .. import PARAMS

data_file = PARAMS.root / "Chen2020" / "data1C.data"

taskDFN = {
    "model_name": "DFN",
    "data_file": data_file,
    "default_params": PARAMS.paramsDFN,
    "current_f": "constant",
    "rel_step": 1e-2,
    "log_step": 1e-2,
    "mid": (0.1, 0.9),
    "n_pts": 50,
}

taskDC = {
    "model_name": "DC1",
    "data_file": data_file,
    "default_params": PARAMS.paramsDC1,
    "current_f": "constant",
    "rel_step": 1e-2,
    "log_step": 1e-2,
    "mid": (0.1, 0.9),
    "n_pts": 50,
}

output_folder = PARAMS.root / "Chen2020" / "sensitivity_results"

runTask({**taskDFN, "mid" : (0.2, 0.5), "name" : "02-05_soc_DFN"}, output_folder)
runTask({**taskDFN, "mid" : (0.5, 0.8), "name" : "05-08_soc_DFN"}, output_folder)