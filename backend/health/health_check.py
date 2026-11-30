from pathlib import Path
from backend.startup.startup_models import CheckResult
from backend.config.config_manager import config_manager
from backend.server.server_manager import server_manager
from instruments.common.instrument_manager import instrument_manager


##################################
# Folder Check
##################################
class FolderCheck:

    REQUIRED_FOLDERS = [
        "Reports",
        "Reports/CSV",
        "Reports/excel",
        "Logs",
        "Logs/runtime",
        "Logs/test_logs",
    ]

    def run(self):

        try:
            created = []

            for folder in self.REQUIRED_FOLDERS:
                path = Path(folder)

                if not path.exists():
                    path.mkdir(parents=True)
                    created.append(folder)

            if created:
                return CheckResult(name="Folders", status=True, message="Created Missing Folders")

            return CheckResult(name="Folders", status=True, message="All Folders Available")

        except Exception as e:
            return CheckResult(name="Folders", status=False, message=str(e))
        
        

##################################
# Instrument Check
################################## 
class InstrumentCheck:
    
    def run(self):
        try:
            instrument_manager.connect_all()

            if instrument_manager.is_ready():
                return CheckResult("Instruments", True, "Ready")

            failed = [
                name for name, st in instrument_manager.statuses.items()
                if st == "Not Ready"
            ]
            return CheckResult("Instruments", False, f"Not Ready: {', '.join(failed)}")

        except Exception as e:
            return CheckResult("Instruments", False, str(e))
        
        
        
##################################
# Server Check
##################################
class ServerCheck:

    def run(self):
        try:
            server_manager.connect_all()

            if server_manager.is_ready():
                status_text = server_manager.status("MES Server")
                msg = "Skipped (Offline Mode)" if status_text == "Skipped (Ready)" else "Connected"
                return CheckResult(name="MES Server", status=True, message=msg)

            err = server_manager.error("MES Server") or "Disconnected"
            return CheckResult(name="MES Server", status=False, message=err)

        except Exception as e:
            return CheckResult(name="MES Server", status=False, message=str(e))
      
        
        
    
##################################
# Station Check
##################################  
class StationCheck:

    REQUIRED_FIELDS = [
        "station_id",
        "station_name",
        # "software_version"
    ]

    def run(self):

        try:
            data = config_manager.station()

            for field in self.REQUIRED_FIELDS:

                if field not in data:
                    return CheckResult(name="Station", status=False, message=f"Missing : {field}")

                if str(data[field]).strip() == "":
                    return CheckResult(name="Station", status=False, message=f"{field} Empty")

            return CheckResult(name="Station", status=True, message="Configuration OK")

        except Exception as e:
            return CheckResult(name="Station", status=False, message=str(e))
        
        
        
        
        
        
    