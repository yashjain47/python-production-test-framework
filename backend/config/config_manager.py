import json
from pathlib import Path
from backend.logging.logger import *
from backend.execution.runtime.runtime_context import RuntimeContext


REQUIRED_FILES = [
    "general",
    "station",
    "test_execution",
    "limits",
    "firmware",
    "instruments",
    "server",
    "reports",
    "about",
    "helpers"
]


class ConfigManager:
    """ CONFIGURATION MANAGER"""

    def __init__(self):

        self._configs = {}

        self.config_path = (
            Path(__file__)
            .resolve()
            .parents[2]
            / "config"
        )


    # LOAD ALL CONFIG FILES
    def load(self):

        self._configs.clear()
        for file in self.config_path.glob("*.json"):

            try:
                with open(file, "r", encoding="utf-8") as f:
                    self._configs[file.stem] = json.load(f)

                # log("INFO", f"Loaded Config : {file.name}")

            except Exception as e:
                log("ERROR", f"Unable to load {file.name}")
                raise e

        self.validate()


    # SAVE ANY CONFIG FILE
    def save(self, config_name, data):

        # Existing configuration
        config = self._configs.get(config_name, {}).copy()

        # Update only provided keys
        config.update(data)

        # Update memory
        self._configs[config_name] = config

        path = self.config_path / f"{config_name}.json"
        with open(path, "w", encoding="utf-8") as file:
            json.dump(config, file, indent=4)

        log("INFO",  f"{config_name}.json updated successfully.")
        self.load()


    # UPDATE ANY CONFIG FILE
    def update(self, config_name, data):
        # Pre_Loading
        self.load()
        
        # Existing configuration
        config = self._configs.get(config_name, {}).copy()
        # print(">> Old Config:", config)
        
        if config_name == "station":
            
            # Safely fetch existing values with fallback to 0
            pass_ = int(config.get('pass', 0))
            fail_ = int(config.get('fail', 0))
            total_ = int(config.get('total', 0))
            
            # Extract incoming updates (default to 0 if missing)
            incoming_pass = int(data.get('pass', 0))
            incoming_fail = int(data.get('fail', 0))
            
            # Accumulate metrics
            if incoming_pass > 0:
                pass_ += incoming_pass
                total_ += incoming_pass  
                
            if incoming_fail > 0:
                fail_ += incoming_fail
                total_ += incoming_fail  
                
            # Calculate yield percentage safely
            yield_ = (pass_ / total_ * 100) if total_ > 0 else 0.0
            
            # Prepare the payload to update config
            update_payload = {
                "pass": pass_,
                "fail": fail_,
                "total": total_,
                "yield": round(yield_, 2)
            }
            
            config.update(update_payload)
        
        else:
            # For non-station configs, just update provided keys
            config.update(data)
            
        # print(">> New Config:", config)
        
        # Update memory and disk
        self._configs[config_name] = config
        path = self.config_path / f"{config_name}.json"
        
        with open(path, "w", encoding="utf-8") as file:
            json.dump(config, file, indent=4)
            
        log("INFO", f"{config_name}.json updated successfully.")
        self.load()



    def get(self, config_name):
        return self._configs.get(config_name, {})


    def value(self, config_name, key, default=None):
        return self.get(config_name).get(key, default)


    def __getitem__(self, key):
        return self._configs.get(key, {})
    

    def general(self):
        return self.get("general")


    def station(self):
        return self.get("station")


    def test_execution(self):
        return self.get("test_execution")


    def limits(self):
        return self.get("limits")


    def firmware(self):
        return self.get("firmware")


    def instruments(self):
        return self.get("instruments")


    def server(self):
        return self.get("server")


    def reports(self):
        return self.get("reports")


    def about(self):
        return self.get("about")


    def helpers(self):
        return self.get("helpers")


    def validate(self):

        missing = [
            name
            for name in REQUIRED_FILES
            if name not in self._configs
        ]

        if missing:

            raise RuntimeError(
                "Missing configuration files : "
                + ", ".join(missing)
            )


    def create_runtime_context(self):

        context = RuntimeContext()

        context.general = self.general()
        context.station = self.station()
        context.execution = self.test_execution()
        context.limits = self.limits()
        context.firmware = self.firmware()
        context.instruments = self.instruments()
        context.server = self.server()
        context.report = self.reports()

        return context




    # STATION KEYS
    def station_id(self):
        return self.station()["station_id"]
    
    def station_name(self):
        return self.station()["station_name"]
    
    def target_cycle_time(self):
        return self.station()["target_cycle_time"]

    def offline_mode(self):
        return self.station()["allow_offline_mode"]

    def operator_required(self):
        return self.station()["operator_login_required"]
    
    
    # REPORT KEYS
    def csv_enabled(self):
        return self.reports()["csv"]

    def excel_enabled(self):
        return self.reports()["excel"]
    
    def output_folder(self):
        return self.reports()["output_folder"]
    
    def archive_days(self):
        return self.reports()["archive_days"]
    

    # TEST EXECUTION KEYS
    def cycle_time(self):
        return self.reports()["cycle_time"]

    def timeout(self):
        return self.reports()["timeout"]
    
    def delay_before_start(self):
        return self.reports()["delay_before_start"]
    
    def delay_between_testcases(self):
        return self.reports()["delay_between_testcases"]
   
    def maximum_retry(self):
        return self.reports()["maximum_retry"]
    
    def tp_retry(self):
        return self.reports()["tp_retry"]

    def retry_delay(self):
        return self.reports()["retry_delay"]

    def stop_on_failure(self):
        return self.reports()["stop_on_failure"]
    
    def allow_retest(self):
        return self.reports()["allow_retest"]
    
    def reset_ui(self):
        return self.reports()["reset_ui"]
    
    def enable_stop_button(self):
        return self.reports()["enable_stop_button"]
    
    def enable_pause(self):
        return self.reports()["enable_pause"]
    
    def run_disabled_testcases(self):
        return self.reports()["run_disabled_testcases"]
    
    def stop_on_instrument_error(self):
        return self.reports()["stop_on_instrument_error"]

    def ignore_optional_testcases(self):
        return self.reports()["ignore_optional_testcases"]



    # INSTRUMENTS
    def instrument_names(self):
        return self.instruments()["instruments"]


    # SERVER KEYS
    def server_url(self):
        return self.server()["url"]

    def server_timeout(self):
        return self.server()["timeout"]




config_manager = ConfigManager()


