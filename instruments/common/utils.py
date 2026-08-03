import os
import time
import platform
import subprocess
from backend.logging.logger import *





'TIME DELAY'
def sleep(duration):
    time.sleep(duration)


'PING SERVER'
def ping_server():

    # data = load_config()
    # SERVER_TYPE = data['TESTING_CONFIGURATIONS']['SERVER_TYPE']
    # SERVER_NUMBER = data['TESTING_CONFIGURATIONS']['SERVER_NUMBER']

    SERVER_TYPE = "MES"
    SERVER_NUMBER = "107"
    if SERVER_TYPE == "MES":
        ip = "172.17.192.237"
    else:
        ip = f"172.17.194.{SERVER_NUMBER}"

    if platform.system() == "Linux":
        cmd = f"ping -c 4 {ip}"
    else:
        cmd = f"ping {ip}"
    
    try:
        cmd_data = subprocess.check_output(cmd, timeout=20, shell=True).decode()
        log("INFO",  cmd_data)

        if "0% packet loss" in cmd_data or "Lost = 0" in cmd_data:
            return "CONNECTED"
        else:
            return "DISCONNECTED"

    except subprocess.CalledProcessError as e:
        # take_screenshot("ping_error")
        return "Not Connected"



'MD5SUM'
def md5sum_check():
    try:

        base_dir = os.path.dirname(os.path.abspath(__file__))
        parent_dir = os.path.dirname(base_dir)

        FILE_NAMES = ['credentials','project']
        match_status = []
        md5sum = ["880ede37360c8760313d1cde1814030c","7d558356717451816804c1819f976925"]

        for i in range(len(FILE_NAMES)):

            file_path = os.path.join(parent_dir, 'configuration', f'{FILE_NAMES[i]}.json')
            
            if platform.system() == "Linux":
                md5sum_check = subprocess.getoutput(f"md5sum {file_path}")
                md5sum_check = md5sum_check.split(" ")
                md5sum_check = md5sum_check[0]

            else:
                md5sum_check = subprocess.getoutput(f"certutil -hashfile {file_path} MD5")
                md5sum_check = md5sum_check.split("\n")
                md5sum_check = md5sum_check[1]
                pass

            if md5sum_check == md5sum[i]:
                match_status.append(True)

            else:
                match_status.append(False)
                log("FAIL", "MD5SUM is changed")
    

        if False in match_status:
            status = "md5sum not matched"
        else:
            status = "md5sum matched"

        return status

    except subprocess.CalledProcessError as e:
        status = "md5sum not matched"
        return status


