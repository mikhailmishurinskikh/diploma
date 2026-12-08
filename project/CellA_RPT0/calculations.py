from ..SVD import runTask
from .. import PARAMS

data_01C = PARAMS.root / "CellA_RPT0" / "01C.data"
data_05C = PARAMS.root / "CellA_RPT0" / "05C.data"

taskDFN = {
    "model_name": "DFN",
    "data_file": data_01C,
    "default_params": PARAMS.paramsDFN,
    "current_f": "constant",
    "rel_step": 1e-2,
    "log_step": 1e-2,
    "mid": (0.1, 0.9),
    "n_pts": 50,
}

taskDC = {
    "model_name": "DC1",
    "data_file": data_01C,
    "default_params": PARAMS.paramsDC1,
    "current_f": "constant",
    "rel_step": 1e-2,
    "log_step": 1e-2,
    "mid": (0.1, 0.9),
    "n_pts": 50,
}

output_folder = PARAMS.root / "CellA_RPT0" / "sensitivity_results"

runTask({**taskDFN, "mid" : (0.2, 0.8)}, output_folder)