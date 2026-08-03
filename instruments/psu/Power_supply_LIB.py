
from telnetlib import X3PAD
import pyvisa   
import time
import serial
from serial.tools import list_ports


class Kikusui:

    def __init__(self, type):
        
        try:
            self.obj = ''
            self.type = type
        except serial.SerialException as e:
            print('Unable to open connection on serial port')
            return -1

    def PS_connect(self,p_supply_id):
        try:
            self.obj = None
            while 1:
                if self.type == "serial":
                    if self.obj is None:
                        print("\nAvailable serial connections:\n")
                        for port, desc, hwid in sorted(list_ports.comports()):
                            print("{}: {} [{}]".format(port, desc, hwid) + "\n")

                            self.obj = serial.Serial(port, 115200)
                            self.obj.timeout = 1    
                            self.obj.write(b"*IDN?\n")
                            data = self.obj.readline().decode()
                            print(data)

                            if p_supply_id in data:
                                print("Kikusui Power Supply Found, connection initialized\n")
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
                                print("OWON Power Supply Found, connection initialized\n")
                                return self.obj
                            else:
                                self.obj = None
                        break
                    else: 
                        self.obj = None
                        continue

        except Exception as e:
            print(e)
            return -1
        return self.obj

    def write_command_PS(self,command):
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

    def setREMOTE_PS(self):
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

    def reset_PS(self):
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

    def outputON_PS(self):
        try:
            cmd = "OUTPut ON\n"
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


    def outputOFF_PS(self):
        try:
            cmd = "OUTPut OFF\n"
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


    def setVOL_limit_PS(self,limit):
        try:
            if not isinstance(limit, int) and not isinstance(limit, float):
                 return "Please set limit in Integer or Float format"
            if limit >= 62:
                return "Please set limit below 62V"
            if limit <= 0:
                return "Please set limit greater than 0V"

            cmd = "VOLTage:LIMit "+str(limit)+"\n"
            print("Writting the command\n")
            comm = self.obj.write(cmd.encode())
            print(cmd)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"VOLT:LIM?\n")
                time.sleep(.5)
                val = self.obj.read_all()
                print("val",val)
                val = round(float(val), 2)
                print(val)
                if val == float(limit):
                    return 0
                else:
                    return -1
        except:
            return -1

    def setCURR_limit_PS(self,limit):
        try:
            if not isinstance(limit, int) and not isinstance(limit, float):
                 return "Please set limit in Integer or Float format"
            if limit >= 10.2:
                return "Please set limit below 10.2amp"
            if limit <= 0:
                return "Please set limit greater than 0amp"

            cmd = "CURRent:LIMit "+str(limit)+"\n"
            print("Writting the command\n")
            comm = self.obj.write(cmd.encode())
            print(cmd)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"CURR:LIM?\n")
                time.sleep(.5)
                val = self.obj.read_all()
                print("val",val)
                val = round(float(val), 2)
                print(val)
                if val == float(limit):
                    return 0
                else:
                    return -1
        except:
            return -1

    def setCURR_PS(self,curr):
        try:
            if not isinstance(curr, int) and not isinstance(curr, float):
                 return "Please set limit in Integer or Float format"
            if curr >= 7.8:
                return "Please set current below 7.8amp"
            if curr <= 0:
                return "Please set current greater than 0amp"

            cmd = "CURR "+str(curr)+"\n"
            print("Writting the command\n")
            comm = self.obj.write(cmd.encode())
            print(cmd)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"CURR?\n")
                time.sleep(.5)
                val = self.obj.read_all()
                print("val",val)
                val = round(float(val), 2)
                print(val)
                if val == float(curr):
                    return 0
                else:
                    return -1
                
        except:
            return -1

    def setVOL_PS(self,vol):
        try:
            if not isinstance(vol, int):
                return "Please set value in Integer format"
            if vol > 51:
                return "Please set value below 51V"
            if vol < 0:
                return "Please set value greater than 0V"

            cmd = "VOLT "+str(vol)+"\n"
            print("Writting the command\n")
            comm = self.obj.write(cmd.encode())
            print(cmd)
            if len(cmd) != comm:
                return 0
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"VOLT?\n")
                time.sleep(.5)
                val = self.obj.read_all()
                print("val",val)
                val = round(float(val), 2)
                print(val)
                if val == float(vol):
                    return 0
                else:
                    return -1
                
        except:
            return -1
            
    def measVOL_PS(self):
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

    def measCURR_PS(self):
        try:
            val = None
            cmd = "MEAS:CURR?\n"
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

    def measPOW_PS(self):
        try:
            val = None
            cmd = "MEAS:POW?\n"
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

    def measVOL_CURR_PS(self):
        try:
            val = None
            cmd = "MEAS:ALL?\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                val = val.split(",")
                print(val)
                val = "VOL: "+str(round(float(val[0]), 2))+", CURR: "+str(round(float(val[1]), 2))
                return val
        except:
            return -1

    def measALL_PS(self):
        try:
            val = None
            cmd = "MEAS:ALL:INFO?\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                val = val.split(",")
                print(val)
                val = "VOL: "+str(round(float(val[0]), 2))+", CURR: "+str(round(float(val[1]), 2))+\
                    ", POW: "+str(round(float(val[2]), 2))+", OVER VOL: "+str(val[3])+", OVER CURR: "+\
                        str(val[4])+", OVER TEMP: "+str(val[5])+", MODE: "+str(val[6])
                return val
        except:
            return -1

    def logout_PS(self):
        try:
            self.obj = ""
            
            return 0
        except:
            return -1


class Chroma:

    def __init__(self,type):
        
        try:
            self.obj = ''
            self.type = type
        except serial.SerialException as e:
            print('Unable to open connection on serial port')
  
    def PS_connect(self,p_supply_id):
        try:
            self.obj = None
            while 1:
                if self.type == "serial":
                    if self.obj is None:
                        print("\nAvailable serial connections:\n")
                        for port, desc, hwid in sorted(list_ports.comports()):
                            print("{}: {} [{}]".format(port, desc, hwid) + "\n")

                            self.obj = serial.Serial(port, 115200)
                            self.obj.timeout = 1    
                            self.obj.write(b"*IDN?\n")
                            data = self.obj.readline().decode()
                            print(data)

                            if p_supply_id in data:
                                print("Chroma Power Supply Found, connection initialized\n")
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
                            if "chroma" in data:
                                print("OWON Power Supply Found, connection initialized\n")
                                return self.obj
                            else:
                                self.obj = None
                        break
                    else: 
                        self.obj = None
                        continue
        except Exception as e:
            print(e)
            return -1
        return self.obj

    def write_command_PS(self,command):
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

    def setREMOTE_PS(self):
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

    def reset_PS(self):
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

    def outputON_PS(self):
        try:
            cmd = "OUTPut ON\n"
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


    def outputOFF_PS(self):
        try:
            cmd = "OUTPut OFF\n"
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


    def setVOL_limit_PS(self,limit):
        try:
            if not isinstance(limit, int) and not isinstance(limit, float):
                 return "Please set limit in Integer or Float format"
            if limit >= 62:
                return "Please set limit below 62V"
            if limit <= 0:
                return "Please set limit greater than 0V"

            cmd = "VOLTage:LIMit "+str(limit)+"\n"
            print("Writting the command\n")
            comm = self.obj.write(cmd.encode())
            print(cmd)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"VOLT:LIM?\n")
                time.sleep(.5)
                val = self.obj.read_all()
                print("val",val)
                val = round(float(val), 2)
                print(val)
                if val == float(limit):
                    return 0
                else:
                    return -1
        except:
            return -1

    def setCURR_limit_PS(self,limit):
        try:
            if not isinstance(limit, int) and not isinstance(limit, float):
                 return "Please set limit in Integer or Float format"
            if limit >= 10.2:
                return "Please set limit below 10.2amp"
            if limit <= 0:
                return "Please set limit greater than 0amp"

            cmd = "CURRent:LIMit "+str(limit)+"\n"
            print("Writting the command\n")
            comm = self.obj.write(cmd.encode())
            print(cmd)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"CURR:LIM?\n")
                time.sleep(.5)
                val = self.obj.read_all()
                print("val",val)
                val = round(float(val), 2)
                print(val)
                if val == float(limit):
                    return 0
                else:
                    return -1
        except:
            return -1

    def setCURR_PS(self,curr):
        try:
            if not isinstance(curr, int) and not isinstance(curr, float):
                 return "Please set limit in Integer or Float format"
            if curr >= 7.8:
                return "Please set current below 7.8amp"
            if curr <= 0:
                return "Please set current greater than 0amp"

            cmd = "CURR "+str(curr)+"\n"
            print("Writting the command\n")
            comm = self.obj.write(cmd.encode())
            print(cmd)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"CURR?\n")
                time.sleep(.5)
                val = self.obj.read_all()
                print("val",val)
                val = round(float(val), 2)
                print(val)
                if val == float(curr):
                    return 0
                else:
                    return -1
                
        except:
            return -1

    def setVOL_PS(self,vol):
        try:
            if not isinstance(vol, int) and not isinstance(vol, float):
                return "Please set value in Integer or float format"
            if vol > 51:
                return "Please set value below 51V"
            if vol < 0:
                return "Please set value greater than 0V"

            cmd = "VOLT "+str(vol)+"\n"
            print("Writting the command\n")
            comm = self.obj.write(cmd.encode())
            print(cmd)
            if len(cmd) != comm:
                return 0
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"VOLT?\n")
                time.sleep(.5)
                val = self.obj.read_all()
                print("val",val)
                val = round(float(val), 2)
                print(val)
                if val == float(vol):
                    return 0
                else:
                    return -1
                
        except:
            return -1
            
    def measVOL_PS(self):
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

    def measCURR_PS(self):
        try:
            val = None
            cmd = "MEAS:CURR?\n"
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

    def measPOW_PS(self):
        try:
            val = None
            cmd = "MEAS:POW?\n"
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

    def measVOL_CURR_PS(self):
        try:
            val = None
            cmd = "MEAS:ALL?\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                val = val.split(",")
                print(val)
                val = "VOL: "+str(round(float(val[0]), 2))+", CURR: "+str(round(float(val[1]), 2))
                return val
        except:
            return -1

    def measALL_PS(self):
        try:
            val = None
            cmd = "MEAS:ALL:INFO?\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                val = val.split(",")
                print(val)
                val = "VOL: "+str(round(float(val[0]), 2))+", CURR: "+str(round(float(val[1]), 2))+\
                    ", POW: "+str(round(float(val[2]), 2))+", OVER VOL: "+str(val[3])+", OVER CURR: "+\
                        str(val[4])+", OVER TEMP: "+str(val[5])+", MODE: "+str(val[6])
                return val
        except:
            return -1

    def logout_PS(self):
        try:
            self.obj = ""
            
            return 0
        except:
            return -1


class Owon_PS:

    def __init__(self, type):
        
        try:
            self.obj = ''
            self.type = type
        except serial.SerialException as e:
            print('Unable to open connection on serial port')
            return -1

    def PS_connect(self,p_supply_id):
        try:
            self.obj = None
            status = "NOT CONNECTED"
            while 1:
                if self.type == "serial":
                    if self.obj is None:
                        # print("\nAvailable serial connections:\n")
                        for port, desc, hwid in sorted(list_ports.comports()):
                            # print("{}: {} [{}]".format(port, desc, hwid) + "\n")
                            
                            if "VID:PID=1A86:7523" in hwid:                              
                                self.obj = serial.Serial(port, 115200)
                                self.obj.timeout = 1    
                                self.obj.write(b"*IDN?\n")
                                data = self.obj.readline().decode()
                                # print(data)
                            
                                if p_supply_id in data:
                                    # print("OWON Power Supply Found, connection initialized\n")
                                    status = "CONNECTED"
                                    # print("Power Supply "+ status)
                                    return status, self.obj
                                else:
                                    self.obj = None
                                    
                            else:
                                pass    

                        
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
                                print("OWON Power Supply Found, connection initialized\n")
                                return self.obj
                            else:
                                self.obj = None
                        break
                    else: 
                        self.obj = None
                        continue

        except Exception as e:
            print(e)
            return -1


        return status, self.obj

    def write_command_PS(self,command):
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
        except Exception as e:
            print(e)
            return -1

    def setREMOTE_PS(self):
        try:
            cmd = "SYST:REM\n"
            # print("Writting the command\n")
            # print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                # print("Command writing done")
                return 0
        except Exception as e:
            print(e)
            return -1

    def reset_PS(self):
        try:
            cmd = "*RST\n"
            # print("Writting the command\n")
            # print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                # print("Command writing done")
                return 0
        except Exception as e:
            print(e)
            return -1

    def outputON_PS(self):
        try:
            cmd = "OUTPut ON\n"
            print("Writting the command\n")
            print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                return 0
        except Exception as e:
            print(e)
            return -1


    def outputOFF_PS(self):
        try:
            
            cmd = "OUTPut OFF\n"
            # print("Writting the command\n")
            # print(cmd)
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                # print("Command writing done")
                return 0
        except Exception as e:
            print(e)
            return -1


    def setVOL_limit_PS(self,limit):
        try:
            if not isinstance(limit, int) and not isinstance(limit, float):
                 return "Please set limit in Integer or Float format"
            if limit >= 62:
                return "Please set limit below 62V"
            if limit <= 0:
                return "Please set limit greater than 0V"

            cmd = "VOLTage:LIMit "+str(limit)+"\n"
            print("Writting the command\n")
            comm = self.obj.write(cmd.encode())
            print(cmd)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(1)
                self.obj.write(b"VOLT:LIM?\n")
                time.sleep(.5)
                val = self.obj.read_all()
                print("val",val)
                val = round(float(val), 2)
                print(val)
                if val == float(limit):
                    return 0
                else:
                    return -1
        except Exception as e:
            print(e)
            return -1

    def setCURR_limit_PS(self,limit):
        try:
            if not isinstance(limit, int) and not isinstance(limit, float):
                 return "Please set limit in Integer or Float format"
            if limit >= 10.2:
                return "Please set limit below 10.2amp"
            if limit <= 0:
                return "Please set limit greater than 0amp"

            cmd = "CURRent:LIMit "+str(limit)+"\n"
            print("Writting the command\n")
            comm = self.obj.write(cmd.encode())
            print(cmd)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(1)
                self.obj.write(b"CURR:LIM?\n")
                time.sleep(.5)
                val = self.obj.read_all()
                print("val",val)
                val = round(float(val), 2)
                print(val)
                if val == float(limit):
                    return 0
                else:
                    return -1
        except Exception as e:
            print(e)
            return -1

    def setCURR_PS(self,curr):
        try:
            if not isinstance(curr, int) and not isinstance(curr, float):
                 return "Please set limit in Integer or Float format"
            if curr >= 7.8:
                return "Please set current below 7.8amp"
            if curr <= 0:
                return "Please set current greater than 0amp"

            cmd = "CURR "+str(curr)+"\n"
            print("Writting the command\n")
            comm = self.obj.write(cmd.encode())
            print(cmd)
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.1)
                self.obj.write(b"CURR?\n")
                time.sleep(.5)
                val = self.obj.read_all()
                print("val",val)
                val = round(float(val), 2)
                print(val)
                if val == float(curr):
                    return 0
                else:
                    return -1
                
        except Exception as e:
            print(e)
            return -1

    def setVOL_PS(self,vol):
        try:
            if not isinstance(vol, float):
                return "Please set value in Float format"
            if vol > 51:
                return "Please set value below 51V"
            if vol < 0:
                return "Please set value greater than 0V"

            cmd = "VOLT "+str(vol)+"\n"
            print("Writting the command\n")
            comm = self.obj.write(cmd.encode())
            print(cmd)
            if len(cmd) != comm:
                return 0
            else:
                print("Command writing done")
                time.sleep(2.5)                     # Ramp time delay ie Voltage ramp 
                self.obj.write(b"VOLT?\n")
                time.sleep(.5)
                val = self.obj.read_all()
                print("val",val)
                val = round(float(val), 2)
                print(val)
                if val == float(vol):
                    return 0
                else:
                    return -1
                
        except Exception as e:
            print(e)
            return -1
            
    def measVOL_PS(self):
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
        except Exception as e:
            print(e)
            return -1

    def measCURR_PS(self):
        try:
            val = None
            cmd = "MEAS:CURR?\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                return round(float(val), 2)
        except Exception as e:
            print(e)
            return -1

    def measPOW_PS(self):
        try:
            val = None
            cmd = "MEAS:POW?\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                return round(float(val), 2)
        except Exception as e:
            print(e)
            return -1

    def measVOL_CURR_PS(self):
        try:
            val = None
            cmd = "MEAS:ALL?\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                val = val.split(",")
                print(val)
                val = "VOL: "+str(round(float(val[0]), 2))+", CURR: "+str(round(float(val[1]), 2))
                return val
        except Exception as e:
            print(e)
            return -1

    def measALL_PS(self):
        try:
            val = None
            cmd = "MEAS:ALL:INFO?\n"
            comm = self.obj.write(cmd.encode())
            if len(cmd) != comm:
                return -1
            else:
                print("Command writing done")
                time.sleep(.5)
                val = self.obj.read_all().decode()
                val = val.split(",")
                print(val)
                val = "VOL: "+str(round(float(val[0]), 2))+", CURR: "+str(round(float(val[1]), 2))+\
                    ", POW: "+str(round(float(val[2]), 2))+", OVER VOL: "+str(val[3])+", OVER CURR: "+\
                        str(val[4])+", OVER TEMP: "+str(val[5])+", MODE: "+str(val[6])
                return val
        except Exception as e:
            print(e)
            return -1

    def logout_PS(self):
        try:
            self.obj = ""
            
            return 0
        except:
            return -1



# PS_obj = Owon_PS("serial")
# status = PS_obj.PS_connect("SPE6103")
# print("---------------------------------------")
# status = PS_obj.setREMOTE_PS()
# print("---------------------------------------")
# status = PS_obj.setVOL_PS(3.8)
# print("---------------------------------------")
# time.sleep(.5)
# PS_obj.outputON_PS()
# PS_obj.setVOL_limit_PS(4.8)
# time.sleep(.5)
# time.sleep(2)
# print("---------------------------------------")

# status = PS_obj.measVOL_PS()
# print("---------------------------------------")
# PS_obj.outputOFF_PS()
# PS_obj.obj.close()
