import json
import requests
from backend.logging.logger import *
from communication.signals import signals
from backend.config.config_manager import config_manager
from backend.execution.test_context import test_context

class ServerClient:

    def __init__(self):
        pass


    def server_load(self):

        server_data = config_manager.server()

        self.timeout = server_data['timeout']
        self.retry_count = server_data['retry_count']
        self.server_type = server_data['server_type']
        self.server_number = server_data['server_number']

        self.url = server_data['url']
        self.username = server_data['username']
        self.password = server_data['password']
        self.stage_id = server_data['stage_id']
        self.stage_name = server_data['stage_name']
        self.product_id = ""
        self.product_name = ""


    def connect(self):
        
        if not self.url:
            signals.message_error.emit("Validation", "URL is empty.")
            return

        try:

            requests.get(self.url, timeout=int(self.timeout))
            signals.message_info.emit("Ping", "Server Reachable" )
            return True 

        except Exception:

            signals.message_error.emit("Ping", "Server Unreachable")
            return False


    def Login(self):
        """ Login to Server for Fetching Token """

        Status, res, token = "FAIL", "", ""

        try:
            section("LOGIN TO SERVER")

            url = f"{self.url}/user/user_login/"
            log("INFO",  f"URL : {url}")

            data = {"username": self.username, "password": self.password, "stage_name": self.stage_name}
            log("INFO",  f"Data : {data}")
            
            headers = {'Referer':f'{self.url}/login','User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36','Content-type': 'application/json'}

            # RETIRES
            for attempt in range(1, int(self.retry_count)+1):
                log("INFO",  f"Attempt : {attempt}/{int(self.retry_count)+1}")

                response = requests.post(url, data=json.dumps(data), headers=headers, verify=False, timeout=self.timeout)        
                
                log("INFO",  f"Response Code : {response.status_code}")
                log("INFO",  f"Response : {response.text}")

                if response.status_code in [200, 201]:

                    if "Authorization" in response.headers:
                        token = response.headers['Authorization']
                        log("PASS", f"Token : {token}")
                        Status = "PASS"
                        break

                else:
                    res = response.text
                    log("ERROR", f"Error : {res}\n")
            

        except Exception as res:
            Status = "FAIL"
            log("ERROR", f"Exception Error [LOGIN] : {res}\n")   
    
        return Status, res, token


    def Serial_Validate(self, serial_num:str, token:str):
        """ Serial Number Validation """
        
        Status, res, product_name, product_id, Mac, line_name = "FAIL", "", None, None, None, None

        try:
            section("SERIAL NUMBER VALIDATION")

            url = f"{self.url}/api/StageReport/previous_stage_result_pts/" + f"{str(serial_num)}/{str(self.stage_id)}"
            log("INFO",  f"URL : {url}")

            data = {"serial_number": [serial_num], "stage_id": self.stage_id}
            log("INFO",  f"Data : {data}")
            
            headers = {"Authorization" : f"Bearer {token}", "Content-Type" : "application/json"}   

            # RETIRES
            for attempt in range(1, int(self.retry_count)+1):
                log("INFO",  f"Attempt : {attempt}/{int(self.retry_count)+1}")

                response = requests.get(url, data=json.dumps(data), headers=headers, timeout=self.timeout)
                log("INFO",  f"Response Code : {response.status_code}")
                
                if response.status_code in [200, 201]:
                    res = response.content.decode()
                    log("INFO",  f"Result : {res}")

                    response_json = json.loads(res)
                    res = response_json['msg']

                    status = response_json.get("data", {}).get("status", None)
                    self.product_id = response_json.get("data", {}).get("product_id", None)
                    self.product_name = response_json.get("data", {}).get("product_name", None)
                    self.line_name = response_json.get("data", {}).get("line_name", None)
                    self.Mac = response_json.get("data", {}).get("pts_data", {}).get("details",{}).get('mac', None)

                    log("INFO",  f"Product ID   : {product_id}")
                    log("INFO",  f"Product Name : {product_name}")
                    log("INFO",  f"MAC Address  : {Mac}")
                    log("INFO",  f"line Name    : {line_name}")

                    if status == True and self.product_id and self.product_name:
                        if Mac:
                            Status = "PASS"
                            log("PASS", f"Status value: {status}")
                            break
                        else:
                            Status = "FAIL"
                            log("FAIL", f"Status value: {status}")
                            
                    else:
                        Status = "FAIL"
                        log("FAIL", f"Serial Number Validation : {status}")
                
                else:
                    res = response.text
                    log("FAIL", f"Error : {res}\n")
            
        except Exception as res:
            Status = "FAIL"
            log("ERROR", f"Exception Error [SERIAL VALIDATE] : {res}\n")   

        return Status, res


    def Fetching_Workorder(self, serial_number:str, token:str):
        """ Getting Work Order """

        Status, res = "FAIL", ""
        
        try:
            section("FETCHING WORK ORDER")

            url = f"{self.url}/api/StageReport/check_serial_no"
            log("INFO",  f"URL : {url}")
            
            headers = {"Content_Type" : "application/json", "Authorization" : f"Bearer {token}"}

            data = {"serial_no" : serial_number, "product_id" : self.product_id}
            log("INFO",  f"Data: {data}")


            # RETIRES
            for attempt in range(1, int(self.retry_count)+1):
                log("INFO",  f"Attempt : {attempt}/{int(self.retry_count)+1}")

                response = requests.post(url, headers=headers, data=data, timeout=self.timeout)        
                log("INFO",  f"Response Code : {response.status_code}")
                res = response.json()
                log("INFO",  f"Result : {res}")

                if response.status_code in [200, 201]:
                    if serial_number == res['serial_number']:
                        self.work_order = res['order']
                        log("PASS", f"Work Order: {self.work_order}\n")
                        Status = "PASS"
                        break

                else:
                    res = response.text
                    log("FAIL", f"Error : {res}\n")
            
        except Exception as res:
            Status = "FAIL"
            log("ERROR", f"Exception Error [Fetching Work order] : {res}\n")     
        
        return Status, res


    def Upload_Files(self, serial_num:str, file_name:str, file_path:str):
        """ Upload Files API """
        
        Status, res, link = "FAIL", "", ""

        try:
            section("UPLOADING FILE TO SERVER")

            url = f"{self.url}/uploads/files"
            log("INFO",  f"URL : {url}")

            log("INFO",  f"File Name : {file_name}")
            log("INFO",  f"File Path : {file_path}")

            data = {"file": f"@{file_path}", "product_id": self.product_id, "serial_no": serial_num}
            log("INFO",  f"Data : {data}")

            file=[('file',(file_name,open(file_path,'rb'),'txt'))]
            header={}

            # RETIRES
            for attempt in range(1, int(self.retry_count)+1):
                log("INFO",  f"Attempt : {attempt}/{int(self.retry_count)+1}")

                response = requests.post(url, headers=header, data=data, files=file, timeout=self.timeout)
                log("INFO",  f"Response Code : {response.status_code}")

                if response.status_code in [200, 201]:
                    res = json.loads(response.content.decode())
                    log("INFO",  "*" * 80 )
                    log("INFO",  f"Response : {res}")
                    log("INFO",  "*" * 80 )
                    link = res['download_link']
                    if link:
                        Status = 'PASS'
                        log("INFO",  f"Download Link : {link}")
                        break

                else:
                    res = response.text
                    log("FAIL", f"Error : {res}\n")


        except Exception as res:
            Status = "FAIL"
            log("ERROR", f"Exception Error [UPLOAD FILES] : {res}\n")   
    
        return Status, res, link


    def Serial_Create(self, serial_num:str, operator_id:str, token:str, test_return:str, link:str, line_name:str, work_order:str, Mac:str, runtime):

        """ Serial Creation """

        Status, stat, res = "FAIL", False, ""
        defect, defect_type = "", ""


        if runtime.fail_testcase:
            defect = runtime.fail_log
            defect_type = runtime.fail_testcase


        try:
            section("SERIAL CREATION")

            if test_return == "PASSED": 
                stat = True

            url = f"{self.url}/api/StageReport/create_stageReport"
            log("INFO",  f"URL : {url}")

            data = {"stage_id": self.stage_id, "stage_name": self.stage_name, "product_id": self.product_id, "product_name": self.product_name, "serial_no": serial_num, "status": stat, "operator_id": operator_id, "created_by": self.username, "line_name": line_name, "work_order": work_order, "details": [{"defect": defect, "defectLocation": defect_type, "description": link }], "ct_label":"", "mac": Mac}
            log("INFO",  f"Data : {data}")

            headers= {"Authorization" : f"Bearer {token}", "Content-Type" : "application/json"}
            log("INFO",  f"Headers : {headers}")
            
            # RETIRES
            for attempt in range(1, int(self.retry_count)+1):
                log("INFO",  f"Attempt : {attempt}/{int(self.retry_count)+1}")


                response = requests.post(url, data=json.dumps(data), headers=headers, timeout=self.timeout)
                log("INFO",  f"Response Code : {response.status_code}")

                if response.status_code in [200, 201]:
                    Status = "PASS"
                    res = json.loads(response.content.decode())
                    log("INFO",  "*" * 80)
                    log("INFO",  f"Response : {res}")
                    log("INFO",  "*" * 80 )
                    break

                
                else:
                    res = response.text
                    log("FAIL", f"Error : {res}\n")


        except Exception as res:
            Status = "FAIL"
            log("ERROR", f"Exception Error [SERIAL CREATE] : {res}\n")   

        return Status, res


    def PRE_APIS(self):
        """ APIs --> Run Before starting the Test. """

        try:
            section("PRE APIs")

            # self.serial_number = test_context.dut.serial
            # # log("INFO",  f"Serial Number : {self.serial_number}")


            # # TOKEN
            # Status, res, self.token = self.Login()
            # if Status != "PASS":
            #     signals.message_error.emit("FAILED", f"FAILED.\n\nResponse : {res}")
            #     return False


            # # VALIDATION
            # Status, res = self.Serial_Validate(self.serial_number, self.token)
            # if Status != "PASS":
            #     signals.message_error.emit("FAILED", f"FAILED.\n\nResponse : {res}")
            #     return False
            

            # FINAL PASS 
            return True


        except Exception as res:
            log("ERROR", f"Exception Error [PRE-APIS] : {res}")
            return False


    def POST_APIS(self, runtime, report_manager):
        """ APIs --> Run After the Test gets completed. """

        try:
            section("POST APIs")


            # # GATHERING DATA
            # self.serial_number = test_context.dut.serial
            # self.operator_id = test_context.operator.id
            # test_return = runtime.overall_result
            
            # log("INFO",  f"Overall Result : {test_return}")


            # # GETTING FILE NAME AND PATH ()
            # if config_manager.excel_enabled:
            #     file_name = report_manager.excel_name
            #     file_path = report_manager.excel_path

            # if config_manager.csv_enabled:
            #     file_name = report_manager.csv_name
            #     file_path = report_manager.csv_path



            # # TOKEN
            # Status, res, self.token = self.Login()
            # if Status != "PASS":
            #     signals.message_error.emit("FAILED", f"FAILED.\n\nResponse : {res}")
            #     return "FAILED"


            # # FETCHING WORK ORDER
            # Status, res = self.Fetching_Workorder(self.serial_number, self.token)
            # if Status != "PASS":
            #     signals.message_error.emit("FAILED", f"FAILED.\n\nResponse : {res}")
            #     return "FAILED"
            


            # # UPLOADING FILE TO DATABSE
            # Status, res, self.link = self.Upload_Files(self.serial_number, file_name, file_path)
            # if Status != "PASS":
            #     signals.message_error.emit("FAILED", f"FAILED.\n\nResponse : {res}")
            #     return "FAILED"
            

            # # SERIAL NUMBER CREATION ON THE SERVER
            # Status, res = self.Serial_Create(self.serial_number, self.operator_id, self.token, test_return, self.link, self.line_name, self.work_order, self.Mac, runtime)
            # if Status != "PASS":
            #     signals.message_error.emit("FAILED", f"FAILED.\n\nResponse : {res}")
            #     return "FAILED"



            # FINAL PASS 
            return "SUCCESS"


        except Exception as res:
            log("ERROR", f"Exception Error [POST-APIS] : {res}")
            return "FAILED"





mes = ServerClient()