
# import time
# import pyvisa   
# import serial
# from telnetlib import X3PAD
# from serial.tools import list_ports


# class BasePSU:
#     pass


# class Kikusui(BasePSU):

#     def __init__(self, type):
        
#         try:
#             self.obj = ''
#             self.type = type
#         except serial.SerialException as e:
#             print('Unable to open connection on serial port')
#             return -1

#     def connect(self, p_supply_id):
#         try:
#             self.obj = None
#             while 1:
#                 if self.type == "serial":
#                     if self.obj is None:
#                         print("\nAvailable serial connections:\n")
#                         for port, desc, hwid in sorted(list_ports.comports()):
#                             print("{}: {} [{}]".format(port, desc, hwid) + "\n")

#                             self.obj = serial.Serial(port, 115200)
#                             self.obj.timeout = 1    
#                             self.obj.write(b"*IDN?\n")
#                             data = self.obj.readline().decode()
#                             print(data)

#                             if p_supply_id in data:
#                                 print("Kikusui Power Supply Found, connection initialized\n")
#                                 return self.obj
#                             else:
#                                 self.obj = None
                        
#                         break
#                     else:

#                         self.obj = None
#                         continue
#                 else:
#                     if self.obj is None:
#                         rm = pyvisa.ResourceManager()
#                         ivi_port_list = rm.list_resources()
#                         print(ivi_port_list)
#                         for i in ivi_port_list:
#                             # port = unicodedata.normalize('NFKD', i).encode('ascii','ignore')
#                             self.obj  = rm.open_resource(i)
#                             self.obj.write(b"*IDN?\n")
#                             data = self.obj.readline().decode()
#                             print(data)
#                             if "Owon" in data:
#                                 print("OWON Power Supply Found, connection initialized\n")
#                                 return self.obj
#                             else:
#                                 self.obj = None
#                         break
#                     else: 
#                         self.obj = None
#                         continue

#         except Exception as e:
#             print(e)
#             return -1
#         return self.obj
    
    
#     def disconnect(self):
#         try:
#             self.obj = ""
#             return 0
#         except:
#             return -1
        
        
#     def identity(self):
#             try:
#                 data = None
#                 self.obj.write(b"*IDN?\n")
#                 data = self.obj.readline().decode()
#                 print(data)
#                 if len(data)!=0:
#                     return data                     
#                 else:
#                     return -1
                   
#             except Exception as e:
#                 print(e)
#                 return -1
    
#     def status(self):
#         try:
#             if self.obj is None or self.obj == "": 
#                 return -1
#             else:
#                 return 0
#         except:
#             return -1
        
        
#     def write_command_PS(self, command):
#         try:
#             if not isinstance(command, str):
#                 return "Please send command in string format"
#             cmd = command+"\n"
#             print("Writting the command\n")
#             print(cmd)
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return "ERROR"
#             else:
#                 print("\nCommand writing done")
#                 return 0
#         except:
#             return -1

#     def setREMOTE_PS(self):
#         try:
#             cmd = "SYST:REM\n"
#             print("Writting the command\n")
#             print(cmd)
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 return 0
#         except:
#             return -1

#     def reset_PS(self):
#         try:
#             cmd = "*RST\n"
#             print("Writting the command\n")
#             print(cmd)
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 return 0
#         except:
#             return -1

#     def outputON_PS(self):
#         try:
#             cmd = "OUTPut ON\n"
#             print("Writting the command\n")
#             print(cmd)
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 return 0
#         except:
#             return -1


#     def outputOFF_PS(self):
#         try:
#             cmd = "OUTPut OFF\n"
#             print("Writting the command\n")
#             print(cmd)
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 return 0
#         except:
#             return -1


#     def setVOL_limit_PS(self,limit):
#         try:
#             if not isinstance(limit, int) and not isinstance(limit, float):
#                  return "Please set limit in Integer or Float format"
#             if limit >= 62:
#                 return "Please set limit below 62V"
#             if limit <= 0:
#                 return "Please set limit greater than 0V"

#             cmd = "VOLTage:LIMit "+str(limit)+"\n"
#             print("Writting the command\n")
#             comm = self.obj.write(cmd.encode())
#             print(cmd)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"VOLT:LIM?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all()
#                 print("val",val)
#                 val = round(float(val), 2)
#                 print(val)
#                 if val == float(limit):
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1

#     def setCURR_limit_PS(self,limit):
#         try:
#             if not isinstance(limit, int) and not isinstance(limit, float):
#                  return "Please set limit in Integer or Float format"
#             if limit >= 10.2:
#                 return "Please set limit below 10.2amp"
#             if limit <= 0:
#                 return "Please set limit greater than 0amp"

#             cmd = "CURRent:LIMit "+str(limit)+"\n"
#             print("Writting the command\n")
#             comm = self.obj.write(cmd.encode())
#             print(cmd)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"CURR:LIM?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all()
#                 print("val",val)
#                 val = round(float(val), 2)
#                 print(val)
#                 if val == float(limit):
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1

#     def setCURR_PS(self,curr):
#         try:
#             if not isinstance(curr, int) and not isinstance(curr, float):
#                  return "Please set limit in Integer or Float format"
#             if curr >= 7.8:
#                 return "Please set current below 7.8amp"
#             if curr <= 0:
#                 return "Please set current greater than 0amp"

#             cmd = "CURR "+str(curr)+"\n"
#             print("Writting the command\n")
#             comm = self.obj.write(cmd.encode())
#             print(cmd)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"CURR?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all()
#                 print("val",val)
#                 val = round(float(val), 2)
#                 print(val)
#                 if val == float(curr):
#                     return 0
#                 else:
#                     return -1
                
#         except:
#             return -1

#     def setVOL_PS(self,vol):
#         try:
#             if not isinstance(vol, int):
#                 return "Please set value in Integer format"
#             if vol > 51:
#                 return "Please set value below 51V"
#             if vol < 0:
#                 return "Please set value greater than 0V"

#             cmd = "VOLT "+str(vol)+"\n"
#             print("Writting the command\n")
#             comm = self.obj.write(cmd.encode())
#             print(cmd)
#             if len(cmd) != comm:
#                 return 0
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"VOLT?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all()
#                 print("val",val)
#                 val = round(float(val), 2)
#                 print(val)
#                 if val == float(vol):
#                     return 0
#                 else:
#                     return -1
                
#         except:
#             return -1
            
#     def measVOL_PS(self):
#         try:
#             val = None
#             cmd = "MEAS:VOLT?\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 return round(float(val), 2)
#         except:
#             return -1

#     def measCURR_PS(self):
#         try:
#             val = None
#             cmd = "MEAS:CURR?\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 return round(float(val), 2)
#         except:
#             return -1

#     def measPOW_PS(self):
#         try:
#             val = None
#             cmd = "MEAS:POW?\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 return round(float(val), 2)
#         except:
#             return -1

#     def measVOL_CURR_PS(self):
#         try:
#             val = None
#             cmd = "MEAS:ALL?\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 val = val.split(",")
#                 print(val)
#                 val = "VOL: "+str(round(float(val[0]), 2))+", CURR: "+str(round(float(val[1]), 2))
#                 return val
#         except:
#             return -1

#     def measALL_PS(self):
#         try:
#             val = None
#             cmd = "MEAS:ALL:INFO?\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 val = val.split(",")
#                 print(val)
#                 val = "VOL: "+str(round(float(val[0]), 2))+", CURR: "+str(round(float(val[1]), 2))+\
#                     ", POW: "+str(round(float(val[2]), 2))+", OVER VOL: "+str(val[3])+", OVER CURR: "+\
#                         str(val[4])+", OVER TEMP: "+str(val[5])+", MODE: "+str(val[6])
#                 return val
#         except:
#             return -1


# class Chroma(BasePSU):

#     def __init__(self,type):
        
#         try:
#             self.obj = ''
#             self.type = type
#         except serial.SerialException as e:
#             print('Unable to open connection on serial port')
  
#     def connect(self,p_supply_id):
#         try:
#             self.obj = None
#             while 1:
#                 if self.type == "serial":
#                     if self.obj is None:
#                         print("\nAvailable serial connections:\n")
#                         for port, desc, hwid in sorted(list_ports.comports()):
#                             print("{}: {} [{}]".format(port, desc, hwid) + "\n")

#                             self.obj = serial.Serial(port, 115200)
#                             self.obj.timeout = 1    
#                             self.obj.write(b"*IDN?\n")
#                             data = self.obj.readline().decode()
#                             print(data)

#                             if p_supply_id in data:
#                                 print("Chroma Power Supply Found, connection initialized\n")
#                                 return self.obj
#                             else:
#                                 self.obj = None
                        
#                         break
#                     else:

#                         self.obj = None
#                         continue
#                 else:
#                     if self.obj is None:
#                         rm = pyvisa.ResourceManager()
#                         ivi_port_list = rm.list_resources()
#                         print(ivi_port_list)
#                         for i in ivi_port_list:
#                             # port = unicodedata.normalize('NFKD', i).encode('ascii','ignore')
#                             self.obj  = rm.open_resource(i)
#                             self.obj.write(b"*IDN?\n")
#                             data = self.obj.readline().decode()
#                             print(data)
#                             if "chroma" in data:
#                                 print("OWON Power Supply Found, connection initialized\n")
#                                 return self.obj
#                             else:
#                                 self.obj = None
#                         break
#                     else: 
#                         self.obj = None
#                         continue
#         except Exception as e:
#             print(e)
#             return -1
#         return self.obj
    
    
#     def disconnect(self):
#         try:
#             self.obj = ""
#             return 0
#         except:
#             return -1
        
        
#     def identity(self):
#             try:
#                 data = None
#                 self.obj.write(b"*IDN?\n")
#                 data = self.obj.readline().decode()
#                 print(data)
#                 if len(data)!=0:
#                     return data                     
#                 else:
#                     return -1
                   
#             except Exception as e:
#                 print(e)
#                 return -1
    
#     def status(self):
#         try:
#             if self.obj is None or self.obj == "": 
#                 return -1
#             else:
#                 return 0
#         except:
#             return -1


#     def write_command_PS(self,command):
#         try:
#             if not isinstance(command, str):
#                 return "Please send command in string format"
#             cmd = command+"\n"
#             print("Writting the command\n")
#             print(cmd)
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return "ERROR"
#             else:
#                 print("\nCommand writing done")
#                 return 0
#         except:
#             return -1

#     def setREMOTE_PS(self):
#         try:
#             cmd = "SYST:REM\n"
#             print("Writting the command\n")
#             print(cmd)
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 return 0
#         except:
#             return -1

#     def reset_PS(self):
#         try:
#             cmd = "*RST\n"
#             print("Writting the command\n")
#             print(cmd)
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 return 0
#         except:
#             return -1

#     def outputON_PS(self):
#         try:
#             cmd = "OUTPut ON\n"
#             print("Writting the command\n")
#             print(cmd)
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 return 0
#         except:
#             return -1


#     def outputOFF_PS(self):
#         try:
#             cmd = "OUTPut OFF\n"
#             print("Writting the command\n")
#             print(cmd)
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 return 0
#         except:
#             return -1


#     def setVOL_limit_PS(self,limit):
#         try:
#             if not isinstance(limit, int) and not isinstance(limit, float):
#                  return "Please set limit in Integer or Float format"
#             if limit >= 62:
#                 return "Please set limit below 62V"
#             if limit <= 0:
#                 return "Please set limit greater than 0V"

#             cmd = "VOLTage:LIMit "+str(limit)+"\n"
#             print("Writting the command\n")
#             comm = self.obj.write(cmd.encode())
#             print(cmd)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"VOLT:LIM?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all()
#                 print("val",val)
#                 val = round(float(val), 2)
#                 print(val)
#                 if val == float(limit):
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1

#     def setCURR_limit_PS(self,limit):
#         try:
#             if not isinstance(limit, int) and not isinstance(limit, float):
#                  return "Please set limit in Integer or Float format"
#             if limit >= 10.2:
#                 return "Please set limit below 10.2amp"
#             if limit <= 0:
#                 return "Please set limit greater than 0amp"

#             cmd = "CURRent:LIMit "+str(limit)+"\n"
#             print("Writting the command\n")
#             comm = self.obj.write(cmd.encode())
#             print(cmd)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"CURR:LIM?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all()
#                 print("val",val)
#                 val = round(float(val), 2)
#                 print(val)
#                 if val == float(limit):
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1

#     def setCURR_PS(self,curr):
#         try:
#             if not isinstance(curr, int) and not isinstance(curr, float):
#                  return "Please set limit in Integer or Float format"
#             if curr >= 7.8:
#                 return "Please set current below 7.8amp"
#             if curr <= 0:
#                 return "Please set current greater than 0amp"

#             cmd = "CURR "+str(curr)+"\n"
#             print("Writting the command\n")
#             comm = self.obj.write(cmd.encode())
#             print(cmd)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"CURR?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all()
#                 print("val",val)
#                 val = round(float(val), 2)
#                 print(val)
#                 if val == float(curr):
#                     return 0
#                 else:
#                     return -1
                
#         except:
#             return -1

#     def setVOL_PS(self,vol):
#         try:
#             if not isinstance(vol, int) and not isinstance(vol, float):
#                 return "Please set value in Integer or float format"
#             if vol > 51:
#                 return "Please set value below 51V"
#             if vol < 0:
#                 return "Please set value greater than 0V"

#             cmd = "VOLT "+str(vol)+"\n"
#             print("Writting the command\n")
#             comm = self.obj.write(cmd.encode())
#             print(cmd)
#             if len(cmd) != comm:
#                 return 0
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"VOLT?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all()
#                 print("val",val)
#                 val = round(float(val), 2)
#                 print(val)
#                 if val == float(vol):
#                     return 0
#                 else:
#                     return -1
                
#         except:
#             return -1
            
#     def measVOL_PS(self):
#         try:
#             val = None
#             cmd = "MEAS:VOLT?\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 return round(float(val), 2)
#         except:
#             return -1

#     def measCURR_PS(self):
#         try:
#             val = None
#             cmd = "MEAS:CURR?\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 return round(float(val), 2)
#         except:
#             return -1

#     def measPOW_PS(self):
#         try:
#             val = None
#             cmd = "MEAS:POW?\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 return round(float(val), 2)
#         except:
#             return -1

#     def measVOL_CURR_PS(self):
#         try:
#             val = None
#             cmd = "MEAS:ALL?\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 val = val.split(",")
#                 print(val)
#                 val = "VOL: "+str(round(float(val[0]), 2))+", CURR: "+str(round(float(val[1]), 2))
#                 return val
#         except:
#             return -1

#     def measALL_PS(self):
#         try:
#             val = None
#             cmd = "MEAS:ALL:INFO?\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 val = val.split(",")
#                 print(val)
#                 val = "VOL: "+str(round(float(val[0]), 2))+", CURR: "+str(round(float(val[1]), 2))+\
#                     ", POW: "+str(round(float(val[2]), 2))+", OVER VOL: "+str(val[3])+", OVER CURR: "+\
#                         str(val[4])+", OVER TEMP: "+str(val[5])+", MODE: "+str(val[6])
#                 return val
#         except:
#             return -1


# class Owon_PS(BasePSU):

#     def __init__(self, type):
        
#         try:
#             self.obj = ''
#             self.type = type
#         except serial.SerialException as e:
#             print('Unable to open connection on serial port')
#             return -1

#     def connect(self,p_supply_id):
#         try:
#             self.obj = None
#             status = "NOT CONNECTED"
#             while 1:
#                 if self.type == "serial":
#                     if self.obj is None:
#                         # print("\nAvailable serial connections:\n")
#                         for port, desc, hwid in sorted(list_ports.comports()):
#                             # print("{}: {} [{}]".format(port, desc, hwid) + "\n")
                            
#                             if "VID:PID=1A86:7523" in hwid:                              
#                                 self.obj = serial.Serial(port, 115200)
#                                 self.obj.timeout = 1    
#                                 self.obj.write(b"*IDN?\n")
#                                 data = self.obj.readline().decode()
#                                 # print(data)
                            
#                                 if p_supply_id in data:
#                                     # print("OWON Power Supply Found, connection initialized\n")
#                                     status = "CONNECTED"
#                                     # print("Power Supply "+ status)
#                                     return status, self.obj
#                                 else:
#                                     self.obj = None
                                    
#                             else:
#                                 pass    

                        
#                         break
#                     else:

#                         self.obj = None
#                         continue
#                 else:
#                     if self.obj is None:
#                         rm = pyvisa.ResourceManager()
#                         ivi_port_list = rm.list_resources()
#                         print(ivi_port_list)
#                         for i in ivi_port_list:
#                             # port = unicodedata.normalize('NFKD', i).encode('ascii','ignore')
#                             self.obj  = rm.open_resource(i)
#                             self.obj.write(b"*IDN?\n")
#                             data = self.obj.readline().decode()
#                             print(data)
#                             if "Owon" in data:
#                                 print("OWON Power Supply Found, connection initialized\n")
#                                 return self.obj
#                             else:
#                                 self.obj = None
#                         break
#                     else: 
#                         self.obj = None
#                         continue

#         except Exception as e:
#             print(e)
#             return -1

#         return status, self.obj
    
    
#     def disconnect(self):
#         try:
#             self.obj = ""
#             return 0
#         except:
#             return -1
        
        
#     def identity(self):
#             try:
#                 data = None
#                 self.obj.write(b"*IDN?\n")
#                 data = self.obj.readline().decode()
#                 print(data)
#                 if len(data)!=0:
#                     return data                     
#                 else:
#                     return -1
                   
#             except Exception as e:
#                 print(e)
#                 return -1
    
#     def status(self):
#         try:
#             if self.obj is None or self.obj == "": 
#                 return -1
#             else:
#                 return 0
#         except:
#             return -1
        

#     def write_command_PS(self,command):
#         try:
#             if not isinstance(command, str):
#                 return "Please send command in string format"
#             cmd = command+"\n"
#             print("Writting the command\n")
#             print(cmd)
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return "ERROR"
#             else:
#                 print("\nCommand writing done")
#                 return 0
#         except Exception as e:
#             print(e)
#             return -1

#     def setREMOTE_PS(self):
#         try:
#             cmd = "SYST:REM\n"
#             # print("Writting the command\n")
#             # print(cmd)
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 # print("Command writing done")
#                 return 0
#         except Exception as e:
#             print(e)
#             return -1

#     def reset_PS(self):
#         try:
#             cmd = "*RST\n"
#             # print("Writting the command\n")
#             # print(cmd)
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 # print("Command writing done")
#                 return 0
#         except Exception as e:
#             print(e)
#             return -1

#     def outputON_PS(self):
#         try:
#             cmd = "OUTPut ON\n"
#             print("Writting the command\n")
#             print(cmd)
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 return 0
#         except Exception as e:
#             print(e)
#             return -1


#     def outputOFF_PS(self):
#         try:
            
#             cmd = "OUTPut OFF\n"
#             # print("Writting the command\n")
#             # print(cmd)
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 # print("Command writing done")
#                 return 0
#         except Exception as e:
#             print(e)
#             return -1


#     def setVOL_limit_PS(self,limit):
#         try:
#             if not isinstance(limit, int) and not isinstance(limit, float):
#                  return "Please set limit in Integer or Float format"
#             if limit >= 62:
#                 return "Please set limit below 62V"
#             if limit <= 0:
#                 return "Please set limit greater than 0V"

#             cmd = "VOLTage:LIMit "+str(limit)+"\n"
#             print("Writting the command\n")
#             comm = self.obj.write(cmd.encode())
#             print(cmd)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(1)
#                 self.obj.write(b"VOLT:LIM?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all()
#                 print("val",val)
#                 val = round(float(val), 2)
#                 print(val)
#                 if val == float(limit):
#                     return 0
#                 else:
#                     return -1
#         except Exception as e:
#             print(e)
#             return -1

#     def setCURR_limit_PS(self,limit):
#         try:
#             if not isinstance(limit, int) and not isinstance(limit, float):
#                  return "Please set limit in Integer or Float format"
#             if limit >= 10.2:
#                 return "Please set limit below 10.2amp"
#             if limit <= 0:
#                 return "Please set limit greater than 0amp"

#             cmd = "CURRent:LIMit "+str(limit)+"\n"
#             print("Writting the command\n")
#             comm = self.obj.write(cmd.encode())
#             print(cmd)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(1)
#                 self.obj.write(b"CURR:LIM?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all()
#                 print("val",val)
#                 val = round(float(val), 2)
#                 print(val)
#                 if val == float(limit):
#                     return 0
#                 else:
#                     return -1
#         except Exception as e:
#             print(e)
#             return -1

#     def setCURR_PS(self,curr):
#         try:
#             if not isinstance(curr, int) and not isinstance(curr, float):
#                  return "Please set limit in Integer or Float format"
#             if curr >= 7.8:
#                 return "Please set current below 7.8amp"
#             if curr <= 0:
#                 return "Please set current greater than 0amp"

#             cmd = "CURR "+str(curr)+"\n"
#             print("Writting the command\n")
#             comm = self.obj.write(cmd.encode())
#             print(cmd)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"CURR?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all()
#                 print("val",val)
#                 val = round(float(val), 2)
#                 print(val)
#                 if val == float(curr):
#                     return 0
#                 else:
#                     return -1
                
#         except Exception as e:
#             print(e)
#             return -1

#     def setVOL_PS(self,vol):
#         try:
#             if not isinstance(vol, float):
#                 return "Please set value in Float format"
#             if vol > 51:
#                 return "Please set value below 51V"
#             if vol < 0:
#                 return "Please set value greater than 0V"

#             cmd = "VOLT "+str(vol)+"\n"
#             print("Writting the command\n")
#             comm = self.obj.write(cmd.encode())
#             print(cmd)
#             if len(cmd) != comm:
#                 return 0
#             else:
#                 print("Command writing done")
#                 time.sleep(2.5)                     # Ramp time delay ie Voltage ramp 
#                 self.obj.write(b"VOLT?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all()
#                 print("val",val)
#                 val = round(float(val), 2)
#                 print(val)
#                 if val == float(vol):
#                     return 0
#                 else:
#                     return -1
                
#         except Exception as e:
#             print(e)
#             return -1
            
#     def measVOL_PS(self):
#         try:
#             val = None
#             cmd = "MEAS:VOLT?\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 return round(float(val), 2)
#         except Exception as e:
#             print(e)
#             return -1

#     def measCURR_PS(self):
#         try:
#             val = None
#             cmd = "MEAS:CURR?\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 return round(float(val), 2)
#         except Exception as e:
#             print(e)
#             return -1

#     def measPOW_PS(self):
#         try:
#             val = None
#             cmd = "MEAS:POW?\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 return round(float(val), 2)
#         except Exception as e:
#             print(e)
#             return -1

#     def measVOL_CURR_PS(self):
#         try:
#             val = None
#             cmd = "MEAS:ALL?\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 val = val.split(",")
#                 print(val)
#                 val = "VOL: "+str(round(float(val[0]), 2))+", CURR: "+str(round(float(val[1]), 2))
#                 return val
#         except Exception as e:
#             print(e)
#             return -1

#     def measALL_PS(self):
#         try:
#             val = None
#             cmd = "MEAS:ALL:INFO?\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 val = val.split(",")
#                 print(val)
#                 val = "VOL: "+str(round(float(val[0]), 2))+", CURR: "+str(round(float(val[1]), 2))+\
#                     ", POW: "+str(round(float(val[2]), 2))+", OVER VOL: "+str(val[3])+", OVER CURR: "+\
#                         str(val[4])+", OVER TEMP: "+str(val[5])+", MODE: "+str(val[6])
#                 return val
#         except Exception as e:
#             print(e)
#             return -1





# PSU_REGISTRY = {
#     "Chroma": Chroma,
#     "Kikusui": Kikusui,
#     "Owon_PS": Owon_PS
# }






# # PS_obj = Owon_PS("serial")
# # status = PS_obj.PS_connect("SPE6103")
# # print("---------------------------------------")
# # status = PS_obj.setREMOTE_PS()
# # print("---------------------------------------")
# # status = PS_obj.setVOL_PS(3.8)
# # print("---------------------------------------")
# # time.sleep(.5)
# # PS_obj.outputON_PS()
# # PS_obj.setVOL_limit_PS(4.8)
# # time.sleep(.5)
# # time.sleep(2)
# # print("---------------------------------------")

# # status = PS_obj.measVOL_PS()
# # print("---------------------------------------")
# # PS_obj.outputOFF_PS()
# # PS_obj.obj.close()












import time
import pyvisa
import serial
from serial.tools import list_ports


class BasePSU:
    """Shared SCPI methods for all PSU drivers."""

    def __init__(self, conn_type: str):
        self.obj = None
        self.type = conn_type

    def disconnect(self):
        try:
            if hasattr(self.obj, "close"):
                self.obj.close()
            self.obj = None
            return 0
        except Exception:
            return -1

    def status(self):
        return -1 if (self.obj is None or self.obj == "") else 0

    def identity(self):
        try:
            self.obj.write(b"*IDN?\n")
            data = self.obj.readline().decode().strip()
            return data if data else -1
        except Exception:
            return -1

    def _write(self, cmd: str):
        try:
            full_cmd = f"{cmd}\n"
            written = self.obj.write(full_cmd.encode())
            return 0 if written == len(full_cmd) else -1
        except Exception:
            return -1

    def write_command_PS(self, command: str):
        return self._write(command)

    def setREMOTE_PS(self):
        return self._write("SYST:REM")

    def reset_PS(self):
        return self._write("*RST")

    def outputON_PS(self):
        return self._write("OUTPut ON")

    def outputOFF_PS(self):
        return self._write("OUTPut OFF")

    def setVOL_limit_PS(self, limit):
        if not isinstance(limit, (int, float)) or not (0 < limit < 62):
            return -1
        if self._write(f"VOLTage:LIMit {limit}") != 0:
            return -1
        time.sleep(0.5)
        self.obj.write(b"VOLT:LIM?\n")
        time.sleep(0.5)
        return 0 if round(float(self.obj.read_all()), 2) == float(limit) else -1

    def setCURR_limit_PS(self, limit):
        if not isinstance(limit, (int, float)) or not (0 < limit < 10.2):
            return -1
        if self._write(f"CURRent:LIMit {limit}") != 0:
            return -1
        time.sleep(0.5)
        self.obj.write(b"CURR:LIM?\n")
        time.sleep(0.5)
        return 0 if round(float(self.obj.read_all()), 2) == float(limit) else -1

    def setCURR_PS(self, curr):
        if not isinstance(curr, (int, float)) or not (0 < curr < 7.8):
            return -1
        if self._write(f"CURR {curr}") != 0:
            return -1
        time.sleep(0.1)
        self.obj.write(b"CURR?\n")
        time.sleep(0.5)
        return 0 if round(float(self.obj.read_all()), 2) == float(curr) else -1

    def setVOL_PS(self, vol, ramp_delay=0.5):
        if not isinstance(vol, (int, float)) or not (0 <= vol <= 51):
            return -1
        if self._write(f"VOLT {vol}") != 0:
            return -1
        time.sleep(ramp_delay)
        self.obj.write(b"VOLT?\n")
        time.sleep(0.5)
        return 0 if round(float(self.obj.read_all()), 2) == float(vol) else -1

    def measVOL_PS(self):
        try:
            if self._write("MEAS:VOLT?") != 0:
                return -1
            time.sleep(0.5)
            return round(float(self.obj.read_all().decode()), 2)
        except Exception:
            return -1

    def measCURR_PS(self):
        try:
            if self._write("MEAS:CURR?") != 0:
                return -1
            time.sleep(0.5)
            return round(float(self.obj.read_all().decode()), 2)
        except Exception:
            return -1

    def measPOW_PS(self):
        try:
            if self._write("MEAS:POW?") != 0:
                return -1
            time.sleep(0.5)
            return round(float(self.obj.read_all().decode()), 2)
        except Exception:
            return -1

    # Standard aliases for test scripts
    measure_voltage = measVOL_PS
    measure_current = measCURR_PS

    def _connect_by_id(self, p_supply_id: str, visa_keyword: str, hwid_filter: str = ""):
        self.obj = None
        try:
            if self.type == "serial":
                for port, _, hwid in sorted(list_ports.comports()):
                    if hwid_filter and hwid_filter not in hwid:
                        continue
                    try:
                        dev = serial.Serial(port, 115200, timeout=1)
                        dev.write(b"*IDN?\n")
                        data = dev.readline().decode()
                        if p_supply_id in data:
                            self.obj = dev
                            return self.obj
                        dev.close()
                    except Exception:
                        pass
            else:
                rm = pyvisa.ResourceManager()
                for res in rm.list_resources():
                    try:
                        dev = rm.open_resource(res)
                        dev.write(b"*IDN?\n")
                        data = dev.readline().decode()
                        if visa_keyword in data:
                            self.obj = dev
                            return self.obj
                        dev.close()
                    except Exception:
                        pass
        except Exception as e:
            print(f"PSU connection error: {e}")
        return None


class Owon_PS(BasePSU):
    def connect(self, p_supply_id: str):
        return self._connect_by_id(p_supply_id, "Owon", hwid_filter="VID:PID=1A86:7523")

    def setVOL_PS(self, vol):
        return super().setVOL_PS(vol, ramp_delay=2.5)


class Kikusui(BasePSU):
    def connect(self, p_supply_id: str):
        return self._connect_by_id(p_supply_id, "Kikusui")


class Chroma(BasePSU):
    def connect(self, p_supply_id: str):
        return self._connect_by_id(p_supply_id, "chroma")


PSU_REGISTRY = {
    "Chroma": Chroma,
    "Kikusui": Kikusui,
    "Owon_PS": Owon_PS,
}
