from ..SVD import runTask
from .. import PARAMS

data_file = PARAMS.root / "Chen2020" / "01C.data"

def taskDFN():
    return {
        "model_name": "DFN",
        "data_file": data_file,
        "default_params": PARAMS.paramsDFN,
        "current_f": "constant",
        "rel_step": 1e-2,
        "log_step": 1e-2,
        "mid": (0.1, 0.9),
        "n_pts": 50,
    }

def taskDC():
    return {
        "model_name": "DC1",
        "data_file": data_file,
        "default_params": PARAMS.paramsDC1,
        "current_f": "constant",
        "rel_step": 1e-2,
        "log_step": 1e-2,
        "mid": (0.1, 0.9),
        "n_pts": 50,
    }


if __name__ == "__main__":
    import os
    from multiprocessing import Pool
    
    output_folder = PARAMS.root / "Chen2020" / "sensitivity_results"
    
    jobs = [
        (
            {**taskDFN(), "mid": (0.05, 0.95), "data_file" : PARAMS.root / "Chen2020" / f"{C}.data", "name" : f"DFN_{C}"},
            output_folder
        )
        for C in ["01C", "05C", "1C", "1d5C"]
    ]
    
    n_proc = min(len(jobs), os.cpu_count())
    with Pool(processes=n_proc) as pool:
        pool.starmap(runTask, jobs, chunksize=1)