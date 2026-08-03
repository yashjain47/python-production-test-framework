import importlib.util
from pathlib import Path


class StepDiscovery:

    ROOT = (
        Path(__file__).resolve().parents[2]
        / "scripts"
    )

    @classmethod
    def load(cls, test_name):

        # ----------------------------
        # Find file (case-insensitive)
        # ----------------------------
        file = None

        for f in cls.ROOT.glob("*.py"):
            if f.stem.lower() == test_name.lower():
                file = f
                break

        if file is None:
            raise FileNotFoundError(f"No script found for '{test_name}'")


        # ----------------------------
        # Import module from file
        # ----------------------------
        spec = importlib.util.spec_from_file_location(file.stem, file)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)


        # ----------------------------
        # Find function (case-insensitive)
        # ----------------------------
        for name in dir(module):

            obj = getattr(module, name)
            if callable(obj) and name.lower() == test_name.lower():
                return obj

        raise AttributeError(f"No function matching '{test_name}' found in {file.name}")