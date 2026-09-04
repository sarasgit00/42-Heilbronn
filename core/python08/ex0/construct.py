# built in dependecncies(packages)
import sys
import os  # operating system
import site

# print(sys.prefix) aktuelles python (evtl. venv = virtual environment)
# print(sys.base_prefix) originales system

if sys.prefix != sys.base_prefix:  # ..prefix = aktueller pythonordner
    print()
    print("MATRIX STATUS: Welcome to the construct")
    venv_name = os.path.basename(sys.prefix)  # um den namen von venv zu kriegn
    print()
    print(f"Current Python: {sys.executable}")
    print(
        f"Virtual Environment: {venv_name}"
    )  # der pfad zur python-executable(python3),
    # die gerade läuft: {sys.executable}
    env_path = sys.prefix
    print(f"Environment Path: {env_path}")
    print()
    print("SUCCESS: You're in an isolated environment!")
    print("Safe to install packages without affecting the global system.")
    print()
    print(f"Package installation path:\n{site.getsitepackages()[0]}")
else:
    print()
    print("MATRIX STATUS: You're still plugged in")
    venv_name = "None detected"  # falls es kein venv gibt
    print()
    print(f"Current Python: {sys.executable}")  # path of python in my pc
    print(f"Virtual Environment: {venv_name}")
    print()
    print("WARNING: You're in the global environment!")
    print("The machines can see everything you install.")
    print()
    print("To enter the construct, run:")
    print("python -m venv matrix_env")  # create venv in terminal
    print("source matrix_env/bin/activate  # On Unix")
    print("matrix_env\\Scripts\\activate   # On Windows")
    print()
    print("Then run this program again.")
