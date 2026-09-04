# external dependencies (outside from pc, not installed in pc)
# import numpy  -> bib fuer numerische berechnungen
# import pandas
# import matplotlib  -> plottet, also zeichnet grafiken
# import requests
# importlib is built in
import importlib  # manager that imports and deimports libraries
from types import ModuleType
from typing import Optional

module_name: dict = {
    "pandas": "Data manipulation ready",
    "numpy": "Numerical computation ready",
    "requests": "Network access ready",
    "matplotlib": "Visualization ready",
}


# import module means to load e.g. pandas when the programm runs
def check_package(
    name: str, desc: str
) -> Optional[ModuleType]:  # name + name of module/libr
    try:
        module = importlib.import_module(name)
        version = getattr(module, "__version__", "unknown")
        print(f"[OK] {name} ({version}) - {desc}")
        return module
    except ImportError:
        print(f"[MISSING] {name} - install with: pip install {name}")
        return None


print()
print("LOADING STATUS: Loading programs...")
print()
print("Checking dependencies:")

modules = {}  # to save modules

for library in module_name:
    modules[library] = check_package(library, module_name[library])

np = modules.get("numpy")  # gute abkuerz. fuer numpy
pd = modules.get("pandas")
mpl = modules.get("matplotlib")

if np and pd and mpl:
    print()
    print("Analyzing Matrix data...")

    data = np.random.rand(1000)
    df = pd.DataFrame(data, columns=["values"])
    # random is a moudel in np & rand is a funct. that generats 1000random nbrs

    print(f"Processing {len(data)} data points...")
    print("Generating visualization...")

    import matplotlib.pyplot as plt

    file_name = "matrix_analysis.png"
    plt.plot(df["values"])
    plt.savefig(file_name)
    plt.close()

    print()
    print("Analysis complete!")
    print(f"Results saved to: {file_name}")
else:
    print()
    print("Cannot run analysis. Missing required dependencies.")
    print("Install them with:")
    print("pip install -r requirements.txt")
    print("or")
    print("poetry install")
