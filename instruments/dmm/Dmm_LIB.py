
import time
import serial
import pyvisa   
from telnetlib import X3PAD
from serial.tools import list_ports


class Owon_DMM:

    def __init__(self, type):
        
            self.obj = ''
            self.type = type
            
    def DMM_connect(self,dmm_id):
        self.obj = None
        status = "NOT CONNECTED"
        try:
            
            while 1:
                if self.type == "serial":
                    if self.obj is None:
                        print("\nAvailable serial connections:\n")
                        for port, desc, hwid in sorted(list_ports.comports()):
                            try:
                                print("{}: {} [{}]".format(port, desc, hwid) + "\n")
                                self.obj = serial.Serial(port, 115200)
                                self.obj.timeout = 1    
                                self.obj.write(b"*IDN?\n")
                                data = self.obj.readline().decode()
                                print(data)

                                # if "USB2.0" in hwid or "SER=BJALb11A920" in hwid or "SER=AVCQb11A920" in hwid:
                                if dmm_id in data:
                                    print("OWON DMM found, connection initialized\n")
                                    status = "CONNECTED"
                                    # print("DMM "+ status)
                                    return status, self.obj
                                else:
                                    self.obj = None
                            except Exception as err:
                                print(err)
                                self.obj = None
                        break
                    else:

                        self.obj = None
                        continue

                    
                
                    
                # else:
                #     if self.obj is None:
                #         rm = pyvisa.ResourceManager()
                #         ivi_port_list = rm.list_resources()
                #         print(ivi_port_list)
                #         for i in ivi_port_list:
                #             # port = unicodedata.normalize('NFKD', i).encode('ascii','ignore')
                #             self.obj  = rm.open_resource(i)
                #             self.obj.write(b"*IDN?\n")
                #             data = self.obj.readline().decode()
                #             print(data)
                #             if "Owon" in data:
                #                 print("OWON DMM Found, connection initialized\n")
                #                 return self.obj
                #             else:
                #                 self.obj = None
                    
                else: 
                    self.obj = None
        except serial.SerialException as e:
            print('Unable to open connection on serial port')
            return -1
        return status, self.obj

    def setREMOTE_DMM(self):
        try:
            cmd = "SYST:REM\n"  
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                return 0
        except:
            return -1

    def reset_DMM(self):
        try:
            cmd = "*RST\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                return 0
        except:
            return -1

    def write_DMM(self,command):
        try:
            if not isinstance(command, str):
                return "Please send command in string format"
            cmd = command+"\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return "ERROR"
            else:
                print("\nCommand writing done")
                return 0
        except:
            return -1

    def setspeedHIGH_DMM(self):
        try:
            cmd = "RATE F\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return "ERROR"
            else:
                print("\nCommand writing done")
                return 0
        except:
            return -1
    
    def setspeedLOW_DMM(self):
        try:
            cmd = "RATE S\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return "ERROR"
            else:
                print("\nCommand writing done")
                return 0
        except:
            return -1

    def measRES_DMM(self):
        try:
            val = None
            cmd = "MEAS:RES?\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                return round(float(val), 2)
        except:
            return -1

    def measVOL_DMM(self):
        try:
            val = None
            cmd = "MEAS:VOLT?\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                return round(float(val), 2)
        except:
            return -1
        

    def measRES_inRANGE_DMM(self,range):
        try:
            val = None
            cmd = f"MEAS:RES? {range}\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                return round(float(val), 2)
        except Exception as ex:
            print(ex)
            return "ERROR"

    def confRES_DMM(self):
        try: 
            cmd = "CONF:RES\n"
            print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(.5)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"func?\n")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                print("val",val)
                
                if "RES" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def confRES_inRANGE_DMM(self, rg):

        try: 
            cmd = f"CONF:RES {rg}\n"
            print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(.5)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"func?\n")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                print("val",val)
                
                if "RES" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def confVOL_DMM(self):
        try: 
            cmd = "CONF:VOLT:DC\n"
            print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(.5)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"func?\n")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                print("val",val)
                
                if "VOLT" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def confCURR_DMM(self):
        try: 
            cmd = "CONF:CURR:DC\n"  
            print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(.5)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"func?\n")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                print("val",val)
                
                if "CURR" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def logout_DMM(self):
        try:
            self.obj = ""
            return 0
        except:
            return -1

class GDM_DMM:

    def __init__(self,type):
        
            self.obj = ''
            self.type = type
            
    def DMM_connect(self,dmm_id):
        self.obj = None
        status = "NOT CONNECTED"
        try:
            while 1:
                if self.type == "serial":
                    if self.obj is None:
                        # print("\nAvailable serial connections:\n")
                        for port, desc, hwid in sorted(list_ports.comports()):
                            # print("{}: {} [{}]".format(port, desc, hwid) + "\n")
                            if dmm_id in hwid:
                                self.obj = serial.Serial(port, 115200)
                                self.obj.timeout = 1000    
                                self.obj.write(b"*IDN?\n")
                                data = self.obj.readline().decode()
                                # print(data)

                            
                                # print("GWInstek DMM found, connection initialized\n")
                                status = "CONNECTED"
                                return status, self.obj
                            else:
                                self.obj = None
                        
                        break
                    else:

                        self.obj = None
                        continue
                else:
                    if self.obj is None:
                        rm = pyvisa.ResourceManager()
                        ivi_port_list = rm.list_resources()
                        print(ivi_port_list)
                        for i in ivi_port_list:
                            # port = unicodedata.normalize('NFKD', i).encode('ascii','ignore')
                            self.obj  = rm.open_resource(i)
                            self.obj.write(b"*IDN?\n")
                            data = self.obj.readline().decode()
                            print(data)
                            if "GDM" in data:
                                print("GDM DMM Found, connection initialized\n")
                                return self.obj
                            else:
                                self.obj = None
                        break
                    else: 
                        self.obj = None
                        continue

        except serial.SerialException as e:
            print('Unable to open connection on serial port')
            return -1
        return status, self.obj

    def setREMOTE_DMM(self):
        try:
            cmd = "SYST:REM\n"  
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                return 0
        except:
            return -1

    def reset_DMM(self):
        try:
            cmd = "*RST\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                return 0
        except:
            return -1

    def write_DMM(self,command):
        try:
            if not isinstance(command, str):
                return "Please send command in string format"
            cmd = command+"\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return "ERROR"
            else:
                print("\nCommand writing done")
                return 0
        except:
            return -1

    def setspeedHIGH_DMM(self):
        try:
            cmd = "SENS:DET:RATE M\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return "ERROR"
            else:
                print("\nCommand writing done")
                return 0
        except:
            return -1
    
    def setspeedLOW_DMM(self):
        try:
            cmd = "SENS:DET:RATE S\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return "ERROR"
            else:
                print("\nCommand writing done")
                return 0
        except:
            return -1

    def measRES_DMM(self):
        try:
            val = None
            i=0
            # cmd = "MEAS:RES?\n"
            cmd = "VAL1?\n"
            comm = self.obj.write(cmd.encode())
            # print(comm)
            if len(cmd) != comm:
                return -1
            else:
                # print("Command writing done")
                val = ''
                # print(time.time())
                while 1:
                    time.sleep(.3)
                    val = self.obj.read_all().decode()
                    if '\n' in val:
                        # print(time.time())
                        break
                    i=i+1
                    if i>30:
                        return -1
                # time.sleep(1)
                # val = self.obj.read_all().decode()
                # print("$$$$$ => ", round(float(val),4))
                return round(float(val), 4)
        except Exception as er:
            print(er)
            return -1

    def measVOL_DMM(self):
        try:
            val = None
            # cmd = "MEAS:VOLT:DC?\n"
            cmd = "VAL1?\n"
            # cmd ="READ?\n"
            comm = self.obj.write(cmd.encode())
            i=0
            # print(comm)
            if len(cmd) != comm:
                return -1
            else:
                # print("Command writing done")
                val1 = b""
                
                while 1:
                    time.sleep(.3)
                    val1 += self.obj.read_all()
                    if b'\n' in val1:
                        break
                    i=i+1
                    if i>30:
                        return -1

                val = val1.decode()

                # time.sleep(1)
                # val = self.obj.read_all().decode()
                # print("$$$$$ => ", round(float(val),4))
                return round(float(val), 4)
        except Exception as er:
            print(er)
            return -1
        

    def measRES_inRANGE_DMM(self,range):
        try:
            val = None
            cmd = f"MEAS:RES? {range}\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                return round(float(val), 2)
        except Exception as ex:
            print(ex)
            return "ERROR"

    def confRES_DMM(self):
        try: 
            cmd = "CONF:RES\n"
            # print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(.5)
            if len(cmd) != comm:
                return -1
            else:
                # print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"func?\n")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                print("val",val)
                
                if "RES" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def confRES_inRANGE_DMM(self, rg):

        try: 
            cmd = f"CONF:RES {rg}\n"
            print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(.5)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"FUNC?\n")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                print("val",val)
                
                if "RES" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def confVOL_DMM(self):
        try: 
            cmd = "CONF:VOLT:DC\n"
            print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(1)
            if len(cmd) != comm:
                print("DMM Volr conf err")
                return -1
            else:
                print("Command writing done")
                self.obj.write(b"FUNC?\n")
                time.sleep(1)
                val = self.obj.read_all().decode()
                print("val",val)
                
                self.obj.write(b"SAMP:COUN 1\n")
                
                if "VOLT" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def confCURR_DMM(self):
        try: 
            cmd = "CONF:CURR:DC\n"  
            print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(.5)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"FUNC?\n")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                print("val",val)
                
                if "CURR" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def logout_DMM(self):
        try:
            self.obj = ""
            return 0
        except:
            return -1

class KS_DMM:

    def __init__(self,type):
        
            self.obj = ''
            self.type = type
            
    def DMM_connect(self,dmm_id):
        self.obj = None
        try:
            while 1:
                if self.type == "serial":
                    if self.obj is None:
                        print("\nAvailable serial connections:\n")
                        for port, desc, hwid in sorted(list_ports.comports()):
                            # print("{}: {} [{}]".format(port, desc, hwid) + "\n")
                            self.obj = serial.Serial(port, 115200)
                            self.obj.timeout = 1    
                            self.obj.write(b"*IDN?\n")
                            data = self.obj.readline().decode()
                            print(data)

                            if dmm_id in data:
                                print("OWON DMM found, connection initialized\n")
                                return self.obj
                            else:
                                self.obj = None
                        
                        break
                    else:

                        self.obj = None
                        continue

                else:
                    if self.obj is None:
                        rm = pyvisa.ResourceManager()
                        ivi_port_list = rm.list_resources()
                        print(ivi_port_list)
                        for i in ivi_port_list:
                            # port = unicodedata.normalize('NFKD', i).encode('ascii','ignore')
                            self.obj  = rm.open_resource(i)
                            self.obj.write(b"*IDN?\n")
                            data = self.obj.readline().decode()
                            print(data)
                            if "Owon" in data:
                                print("OWON DMM Found, connection initialized\n")
                                return self.obj
                            else:
                                self.obj = None
                        break
                    else: 
                        self.obj = None
                        continue

        except serial.SerialException as e:
            print('Unable to open connection on serial port')
        return self.obj

    def setREMOTE_DMM(self):
        try:
            cmd = "SYST:REM\n"  
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                return 0
        except:
            return -1

    def reset_DMM(self):
        try:
            cmd = "*RST\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                return 0
        except:
            return -1

    def write_DMM(self,command):
        try:
            if not isinstance(command, str):
                return "Please send command in string format"
            cmd = command+"\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return "ERROR"
            else:
                print("\nCommand writing done")
                return 0
        except:
            return -1

    def setspeedHIGH_DMM(self):
        try:
            cmd = "RATE F\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return "ERROR"
            else:
                print("\nCommand writing done")
                return 0
        except:
            return -1
    
    def setspeedLOW_DMM(self):
        try:
            cmd = "RATE S\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return "ERROR"
            else:
                print("\nCommand writing done")
                return 0
        except:
            return -1

    def measRES_DMM(self):
        try:
            val = None
            cmd = "MEAS:RES?\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                return round(float(val), 2)
        except:
            return -1

    def measVOL_DMM(self):
        try:
            val = None
            cmd = "MEAS:VOLT?\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                return round(float(val), 2)
        except:
            return -1
        

    def measRES_inRANGE_DMM(self,range):
        try:
            val = None
            cmd = f"MEAS:RES? {range}\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                return round(float(val), 2)
        except Exception as ex:
            print(ex)
            return "ERROR"

    def confRES_DMM(self):
        try: 
            cmd = "CONF:RES\n"
            print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(.5)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"func?\n")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                print("val",val)
                
                if "RES" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def confRES_inRANGE_DMM(self, rg):

        try: 
            cmd = f"CONF:RES {rg}\n"
            print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(.5)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"func?\n")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                print("val",val)
                
                if "RES" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def confVOL_DMM(self):
        try: 
            cmd = "CONF:VOLT:DC\n"
            print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(.5)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"func?\n")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                print("val",val)
                
                if "VOLT" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def confCURR_DMM(self):
        try: 
            cmd = "CONF:CURR:DC\n"  
            print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(.5)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"func?\n")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                print("val",val)
                
                if "CURR" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def logout_DMM(self):
        try:
            self.obj = ""
            return 0
        except:
            return -1

class BK_DMM:

    def __init__(self,type):
        
            self.obj = ''
            self.type = type
            
    def DMM_connect(self,dmm_id):
        self.obj = None
        try:
            while 1:
                if self.type == "serial":
                    if self.obj is None:
                        print("\nAvailable serial connections:\n")
                        for port, desc, hwid in sorted(list_ports.comports()):
                            # print("{}: {} [{}]".format(port, desc, hwid) + "\n")
                            self.obj = serial.Serial(port, 115200)
                            self.obj.timeout = 1    
                            self.obj.write(b"*IDN?\n")
                            data = self.obj.readline().decode()
                            print(data)

                            if dmm_id in data:
                                print("BK DMM found, connection initialized\n")
                                return self.obj
                            else:
                                self.obj = None
                        
                        break
                    else:

                        self.obj = None
                        continue
                else:
                    if self.obj is None:
                        rm = pyvisa.ResourceManager()
                        ivi_port_list = rm.list_resources()
                        print(ivi_port_list)
                        for i in ivi_port_list:
                            # port = unicodedata.normalize('NFKD', i).encode('ascii','ignore')
                            self.obj  = rm.open_resource(i)
                            self.obj.write(b"*IDN?\n")
                            data = self.obj.readline().decode()
                            print(data)
                            if "BK" in data:
                                print("BK DMM Found, connection initialized\n")
                                return self.obj
                            else:
                                self.obj = None
                        break
                    else: 
                        self.obj = None
                        continue
        except serial.SerialException as e:
            print('Unable to open connection on serial port')
        return self.obj

    def setREMOTE_DMM(self):
        try:
            cmd = "SYST:REM\n"  
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                return 0
        except:
            return -1

    def reset_DMM(self):
        try:
            cmd = "*RST\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                return 0
        except:
            return -1

    def write_DMM(self,command):
        try:
            if not isinstance(command, str):
                return "Please send command in string format"
            cmd = command+"\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return "ERROR"
            else:
                print("\nCommand writing done")
                return 0
        except:
            return -1

    def setspeedHIGH_DMM(self):
        try:
            cmd = "RATE F\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return "ERROR"
            else:
                print("\nCommand writing done")
                return 0
        except:
            return -1
    
    def setspeedLOW_DMM(self):
        try:
            cmd = "RATE S\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return "ERROR"
            else:
                print("\nCommand writing done")
                return 0
        except:
            return -1

    def measRES_DMM(self):
        try:
            val = None
            cmd = "MEAS:RES?\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                return round(float(val), 2)
        except:
            return -1

    def measVOL_DMM(self):
        try:
            val = None
            cmd = "MEAS:VOLT?\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                return round(float(val), 2)
        except:
            return -1
        

    def measRES_inRANGE_DMM(self,range):
        try:
            val = None
            cmd = f"MEAS:RES? {range}\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                return round(float(val), 2)
        except Exception as ex:
            print(ex)
            return "ERROR"

    def confRES_DMM(self):
        try: 
            cmd = "CONF:RES\n"
            print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(.5)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"func?\n")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                print("val",val)
                
                if "RES" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def confRES_inRANGE_DMM(self, rg):

        try: 
            cmd = f"CONF:RES {rg}\n"
            print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(.5)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"func?\n")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                print("val",val)
                
                if "RES" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def confVOL_DMM(self):
        try: 
            cmd = "CONF:VOLT:DC\n"
            print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(.5)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"func?\n")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                print("val",val)
                
                if "VOLT" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def confCURR_DMM(self):
        try: 
            cmd = "CONF:CURR:DC\n"  
            print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(.5)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"func?\n")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                print("val",val)
                
                if "CURR" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def logout_DMM(self):
        try:
            self.obj = ""
            return 0
        except:
            return -1

class Gwenstek_DMM:

    def __init__(self,type):
        
            self.obj = ''
            self.type = type
            
    def DMM_connect(self,dmm_id):
        self.obj = None
        try:
            while 1:
                if self.type == "serial":
                    if self.obj is None:
                        # print("\nAvailable serial connections:\n")
                        for port, desc, hwid in sorted(list_ports.comports()):
                            # print("{}: {} [{}]".format(port, desc, hwid) + "\n")
                            self.obj = serial.Serial(port, 115200)
                            self.obj.timeout = 1    
                            self.obj.write(b"*IDN?\n")
                            data = self.obj.readline().decode()
                            # print(data)

                            if dmm_id in data:
                                # print("Gwenstek DMM found, connection initialized\n")
                                return self.obj
                            else:
                                self.obj = None
                        
                        break
                    else:

                        self.obj = None
                        continue
                else:
                    if self.obj is None:
                        rm = pyvisa.ResourceManager()
                        ivi_port_list = rm.list_resources()
                        print(ivi_port_list)
                        for i in ivi_port_list:
                            # port = unicodedata.normalize('NFKD', i).encode('ascii','ignore')
                            self.obj  = rm.open_resource(i)
                            self.obj.write(b"*IDN?\n")
                            data = self.obj.readline().decode()
                            print(data)
                            if "Gwenstek" in data:
                                print("Gwenstek DMM Found, connection initialized\n")
                                return self.obj
                            else:
                                self.obj = None
                        break
                    else: 
                        self.obj = None
                        continue
        except serial.SerialException as e:
            print('Unable to open connection on serial port')
        return self.obj

    def setREMOTE_DMM(self):
        try:
            cmd = "SYST:REM\n"  
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                return 0
        except:
            return -1

    def reset_DMM(self):
        try:
            cmd = "*RST\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                return 0
        except:
            return -1

    def write_DMM(self,command):
        try:
            if not isinstance(command, str):
                return "Please send command in string format"
            cmd = command+"\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return "ERROR"
            else:
                print("\nCommand writing done")
                return 0
        except:
            return -1

    def setspeedHIGH_DMM(self):
        try:
            cmd = "RATE F\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return "ERROR"
            else:
                print("\nCommand writing done")
                return 0
        except:
            return -1
    
    def setspeedLOW_DMM(self):
        try:
            cmd = "RATE S\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return "ERROR"
            else:
                print("\nCommand writing done")
                return 0
        except:
            return -1

    def measRES_DMM(self):
        try:
            val = None
            cmd = "MEAS:RES?\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                return round(float(val), 2)
        except:
            return -1

    def measVOL_DMM(self):
        try:
            val = None
            cmd = "MEAS:VOLT?\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                return round(float(val), 2)
        except:
            return -1
        

    def measRES_inRANGE_DMM(self,range):
        try:
            val = None
            cmd = f"MEAS:RES? {range}\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                return round(float(val), 2)
        except Exception as ex:
            print(ex)
            return "ERROR"

    def confRES_DMM(self):
        try: 
            cmd = "CONF:RES\n"
            print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(.5)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"func?\n")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                print("val",val)
                
                if "RES" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def confRES_inRANGE_DMM(self, rg):

        try: 
            cmd = f"CONF:RES {rg}\n"
            print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(.5)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"func?\n")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                print("val",val)
                
                if "RES" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def confVOL_DMM(self):
        try: 
            cmd = "CONF:VOLT:DC\n"
            print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(.5)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"func?\n")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                print("val",val)
                
                if "VOLT" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def confCURR_DMM(self):
        try: 
            cmd = "CONF:CURR:DC\n"  
            print("Writting the command\n")
            comm = self.obj.write(str(cmd).encode())
            time.sleep(.5)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"func?\n")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                print("val",val)
                
                if "CURR" in val:
                    return 0
                else:
                    return -1
        except:
            return -1

    def logout_DMM(self):
        try:
            self.obj = ""
            return 0
        except:
            return -1

