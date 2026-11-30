import json
from pathlib import Path

from backend.logging.logger import log
from instruments.dmm import DMM_REGISTRY
from instruments.psu import PSU_REGISTRY
from instruments.relay import RELAY_REGISTRY
from backend.startup.system_status_manager import system_status_manager

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config" / "instruments.json"


class InstrumentManager:
    INSTRUMENT_MAP = {
        "Digital Multimeter": "dmm",
        "Power Supply": "psu",
        "Relay": "relay",
    }

    # Accepts either short keys ("dmm") or display names ("Digital Multimeter")
    ALIASES = {
        "dmm": "Digital Multimeter",
        "digital multimeter": "Digital Multimeter",
        "psu": "Power Supply",
        "power supply": "Power Supply",
        "relay": "Relay",
    }

    def __init__(self):
        self.settings = {}
        self.configurations = {}
        self.statuses = {}
        self.errors = {}
        self.identities = {}

        # Active hardware driver objects used by test scripts via context.instruments
        self.dmm = None
        self.psu = None
        self.relay = None

    def load_configuration(self):
        with CONFIG_PATH.open("r", encoding="utf-8") as file:
            config = json.load(file)

        self.settings = config
        self.configurations = {
            item["instrument"]: item
            for item in config.get("instruments", [])
            if item.get("instrument") in self.INSTRUMENT_MAP
        }
        return config

    def _save_status_to_json(self, name: str, status_text: str):
        for item in self.settings.get("instruments", []):
            if item.get("instrument") == name:
                item["status"] = status_text
                break
        try:
            with CONFIG_PATH.open("w", encoding="utf-8") as file:
                json.dump(self.settings, file, indent=4)
        except Exception as err:
            log("ERROR", f"Failed to update instruments.json: {err}")

    def _create_and_connect(self, name: str, config: dict) -> str:
        driver_name = config.get("driver", "").strip()
        instrument_id = config.get("resource", "").strip()  # dmm_id / psu_id / relay_id
        conn_type = "visa" if "::" in instrument_id else "serial"

        if not instrument_id:
            raise RuntimeError("Resource ID is empty.")

        # 1. Digital Multimeter -> connect(dmm_id)
        if name == "Digital Multimeter":
            driver_cls = DMM_REGISTRY.get(driver_name)
            if not driver_cls:
                raise RuntimeError(f"Unknown DMM driver: {driver_name}")

            device = driver_cls(conn_type)
            device.connect(instrument_id)
            if device.status() != 0:
                system_status_manager.disconnected("DMM")
                raise RuntimeError(f"DMM '{instrument_id}' not found.")

            self.dmm = device
            system_status_manager.connected("DMM")
            return f"{driver_name} [{instrument_id}]"

        # 2. Power Supply -> connect(psu_id)
        elif name == "Power Supply":
            driver_cls = PSU_REGISTRY.get(driver_name)
            if not driver_cls:
                raise RuntimeError(f"Unknown PSU driver: {driver_name}")

            device = driver_cls(conn_type)
            res = device.connect(instrument_id)
            if device.status() != 0 or res == -1:
                system_status_manager.disconnected("Power Supply")
                raise RuntimeError(f"PSU '{instrument_id}' not found.")

            self.psu = device
            system_status_manager.connected("Power Supply")
            return f"{driver_name} [{instrument_id}]"

        # 3. Relay -> connect(relay_id)
        elif name == "Relay":
            registry_key = "Modbus_RELAY" if driver_name == "Modbus" else driver_name
            driver_cls = RELAY_REGISTRY.get(registry_key)
            if not driver_cls:
                raise RuntimeError(f"Unknown Relay driver: {driver_name}")

            device = driver_cls(relay_count=1, total_channel=8)
            status, _ = device.connect(instrument_id)
            if status != "CONNECTED" or device.status() != 0:
                system_status_manager.disconnected("Relay")
                raise RuntimeError(f"Relay '{instrument_id}' not found.")

            self.relay = device
            system_status_manager.connected("Relay")
            return f"{driver_name} [{instrument_id}]"

    def connect_instrument(self, name: str):
        """
        Returns:
          True  -> Enabled & Connected (Ready)
          False -> Enabled & Failed (Not Ready)
          None  -> Disabled (Skipped -> Ready)
        """
        if not self.configurations:
            self.load_configuration()

        name = self.ALIASES.get(name.strip().lower(), name)
        config = self.configurations.get(name)
        if not config:
            return False

        # Disabled -> Skipped -> Ready
        if not config.get("enabled", False):
            self.statuses[name] = "Skipped (Ready)"
            setattr(self, self.INSTRUMENT_MAP[name], None)
            self._save_status_to_json(name, "Skipped (Ready)")
            log("INFO", f"{name}: Disabled -> Skipped (Ready)")
            return None

        # Enabled -> Check Connection -> Ready / Not Ready
        self.statuses[name] = "Checking"
        self.errors.pop(name, None)

        try:
            identity = self._create_and_connect(name, config)
            self.statuses[name] = "Ready"
            self.identities[name] = identity
            self._save_status_to_json(name, "Ready")
            log("INFO", f"{name}: Ready - {identity}")
            return True

        except Exception as err:
            self.statuses[name] = "Not Ready"
            self.errors[name] = str(err)
            setattr(self, self.INSTRUMENT_MAP[name], None)
            self._save_status_to_json(name, "Not Ready")
            log("ERROR", f"{name}: Not Ready - {err}")
            return False

    def connect_all(self) -> dict:
        self.load_configuration()

        return {
            name: self.connect_instrument(name)
            for name in self.INSTRUMENT_MAP
        }

    def is_ready(self) -> bool:
        """System-level check: True if every instrument is Ready or Skipped (Ready)."""
        if not self.statuses:
            return False
        return all(
            status in ("Ready", "Skipped (Ready)")
            for status in self.statuses.values()
        )

    def is_available(self, name: str) -> bool:
        """Step-level check used by Executor: True only if the hardware object is connected."""
        canonical = self.ALIASES.get(name.strip().lower(), name)
        attr = self.INSTRUMENT_MAP.get(canonical)
        if not attr:
            return False
        device = getattr(self, attr, None)
        return device is not None and device.status() == 0

    def disconnect_all(self):
        for name, attr in self.INSTRUMENT_MAP.items():
            device = getattr(self, attr)
            if device:
                try:
                    device.disconnect()
                except Exception:
                    pass
                setattr(self, attr, None)
            self._save_status_to_json(name, "Disconnected")

        self.statuses.clear()
        self.errors.clear()
        self.identities.clear()
        log("INFO", "All instruments disconnected.")
        return True

    def status(self, name: str) -> str:
        canonical = self.ALIASES.get(name.strip().lower(), name)
        return self.statuses.get(canonical, "Not Ready")

    def identify(self, name: str) -> str:
        canonical = self.ALIASES.get(name.strip().lower(), name)
        return self.identities.get(canonical, "No identity received.")

    def error(self, name: str):
        canonical = self.ALIASES.get(name.strip().lower(), name)
        return self.errors.get(canonical)

    def self_test(self, name: str) -> bool:
        self.load_configuration()
        res = self.connect_instrument(name)
        return res is not False


instrument_manager = InstrumentManager()
