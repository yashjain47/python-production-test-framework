import json
from pathlib import Path
import platform
import subprocess
from urllib.parse import urlparse

from backend.logging.logger import log
from backend.startup.system_status_manager import system_status_manager

CONFIG_DIR = Path(__file__).resolve().parents[2] / "config"
STATION_CONFIG_PATH = CONFIG_DIR / "station.json"
SERVER_CONFIG_PATH = CONFIG_DIR / "server.json"


class ServerManager:
    INSTRUMENT_MAP = {
        "MES Server": "server",
    }

    ALIASES = {
        "server": "MES Server",
        "mes": "MES Server",
        "mes server": "MES Server",
    }

    def __init__(self):
        self.settings = {}
        self.server_config = {}
        self.statuses = {}
        self.errors = {}
        self.identities = {}

        # Active connection flag/client used by scripts if needed
        self.server = None

    def load_configuration(self):
        with STATION_CONFIG_PATH.open("r", encoding="utf-8") as file:
            self.settings = json.load(file)

        with SERVER_CONFIG_PATH.open("r", encoding="utf-8") as file:
            self.server_config = json.load(file)

        return self.settings, self.server_config

    def _save_status_to_json(self, name: str, status_text: str):
        for item in self.settings.get("instruments", []):
            if item.get("instrument") == name:
                item["status"] = status_text
                break
        try:
            with STATION_CONFIG_PATH.open("w", encoding="utf-8") as file:
                json.dump(self.settings, file, indent=4)
        except Exception as err:
            log("ERROR", f"Failed to update station.json: {err}")

    def _extract_host(self, url: str) -> str:
        if "://" not in url:
            url = f"http://{url}"
        return urlparse(url).hostname or url

    def _ping_server(self) -> str:
        raw_url = str(self.server_config.get("url", "")).strip()
        timeout = self.server_config.get("timeout", 5)

        if not raw_url:
            system_status_manager.disconnected("Server")
            raise RuntimeError("Server URL is empty in server.json.")

        host = self._extract_host(raw_url)
        count_flag = "-c" if platform.system().lower() == "linux" else "-n"
        cmd = ["ping", count_flag, "4", host]

        try:
            cmd_data = subprocess.check_output(
                cmd, timeout=timeout, stderr=subprocess.STDOUT
            ).decode(errors="replace")
            log("INFO", cmd_data)

            if "0% packet loss" in cmd_data or "Lost = 0" in cmd_data:
                self.server = True
                system_status_manager.connected("Server")
                return f"MES Server [{host}]"

            self.server = None
            system_status_manager.disconnected("Server")
            raise RuntimeError(f"Packet loss detected pinging '{host}'.")

        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as err:
            self.server = None
            system_status_manager.disconnected("Server")
            raise RuntimeError(f"Server '{host}' unreachable: {err}") from err

    def connect_instrument(self, name: str = "MES Server"):
        """
        Matches InstrumentManager.connect_instrument contract:
          True  -> Online Mode & Connected (Ready)
          False -> Online Mode & Failed (Not Ready)
          None  -> Offline Mode Enabled (Skipped (Ready))
        """
        if not self.settings or not self.server_config:
            self.load_configuration()

        name = self.ALIASES.get(name.strip().lower(), name)
        if name not in self.INSTRUMENT_MAP:
            return False

        # Offline Mode -> Skipped -> Ready
        if self.settings.get("allow_offline_mode", False):
            self.statuses[name] = "Skipped (Ready)"
            self.server = None
            self._save_status_to_json(name, "Skipped (Ready)")
            log("INFO", f"{name}: Offline mode enabled -> Skipped (Ready)")
            return None
        

        # Online Mode -> Ping Server -> Ready / Not Ready
        self.statuses[name] = "Checking"
        self.errors.pop(name, None)

        try:
            identity = self._ping_server()
            self.statuses[name] = "Ready"
            self.identities[name] = identity
            self._save_status_to_json(name, "Ready")
            log("INFO", f"{name}: Ready - {identity}")
            return True

        except Exception as err:
            self.statuses[name] = "Not Ready"
            self.errors[name] = str(err)
            self.server = None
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
        if not self.statuses:
            return False
        return all(
            status in ("Ready", "Skipped (Ready)")
            for status in self.statuses.values()
        )

    def is_available(self, name: str = "MES Server") -> bool:
        canonical = self.ALIASES.get(name.strip().lower(), name)
        if canonical not in self.INSTRUMENT_MAP:
            return False
        return self.server is True

    def disconnect_all(self):
        for name in self.INSTRUMENT_MAP:
            self.server = None
            self._save_status_to_json(name, "Disconnected")

        self.statuses.clear()
        self.errors.clear()
        self.identities.clear()
        system_status_manager.disconnected("Server")
        log("INFO", "MES Server disconnected.")
        return True

    def status(self, name: str = "MES Server") -> str:
        canonical = self.ALIASES.get(name.strip().lower(), name)
        return self.statuses.get(canonical, "Not Ready")

    def identify(self, name: str = "MES Server") -> str:
        canonical = self.ALIASES.get(name.strip().lower(), name)
        return self.identities.get(canonical, "No identity received.")

    def error(self, name: str = "MES Server"):
        canonical = self.ALIASES.get(name.strip().lower(), name)
        return self.errors.get(canonical)

    def self_test(self, name: str = "MES Server") -> bool:
        self.load_configuration()
        res = self.connect_instrument(name)
        return res is not False


server_manager = ServerManager()
