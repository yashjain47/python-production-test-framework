# import time
# import serial
# import pyvisa   
# from telnetlib import X3PAD
# from serial.tools import list_ports

# class BaseDMM:
#     """Common interface for all DMMs."""
#     pass


# class Owon_DMM(BaseDMM):

#     def __init__(self, type):
        
#             self.obj = ''
#             self.type = type
            
#     def connect(self,dmm_id):
#         self.obj = None
#         status = "NOT CONNECTED"
#         try:
            
#             while 1:
#                 if self.type == "serial":
#                     if self.obj is None:
#                         print("\nAvailable serial connections:\n")
#                         for port, desc, hwid in sorted(list_ports.comports()):
#                             try:
#                                 print("{}: {} [{}]".format(port, desc, hwid) + "\n")
#                                 self.obj = serial.Serial(port, 115200)
#                                 self.obj.timeout = 1    
#                                 self.obj.write(b"*IDN?\n")
#                                 data = self.obj.readline().decode()
#                                 print(data)

#                                 # if "USB2.0" in hwid or "SER=BJALb11A920" in hwid or "SER=AVCQb11A920" in hwid:
#                                 if dmm_id in data:
#                                     print("OWON DMM found, connection initialized\n")
#                                     status = "CONNECTED"
#                                     # print("DMM "+ status)
#                                     return status, self.obj
#                                 else:
#                                     self.obj = None
#                             except Exception as err:
#                                 print(err)
#                                 self.obj = None
#                         break
#                     else:

#                         self.obj = None
#                         continue                   
#                 else: 
#                     self.obj = None
#         except serial.SerialException as e:
#             print('Unable to open connection on serial port')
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
        
#     def setREMOTE_DMM(self):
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

#     def reset_DMM(self):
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

#     def write_DMM(self,command):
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

#     def setspeedHIGH_DMM(self):
#         try:
#             cmd = "RATE F\n"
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
    
#     def setspeedLOW_DMM(self):
#         try:
#             cmd = "RATE S\n"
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

#     def measRES_DMM(self):
#         try:
#             val = None
#             cmd = "MEAS:RES?\n"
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

#     def measVOL_DMM(self):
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
        

#     def measRES_inRANGE_DMM(self,range):
#         try:
#             val = None
#             cmd = f"MEAS:RES? {range}\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 return round(float(val), 2)
#         except Exception as ex:
#             print(ex)
#             return "ERROR"

#     def confRES_DMM(self):
#         try: 
#             cmd = "CONF:RES\n"
#             print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(.5)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"func?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 if "RES" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1

#     def confRES_inRANGE_DMM(self, rg):

#         try: 
#             cmd = f"CONF:RES {rg}\n"
#             print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(.5)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"func?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 if "RES" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1

#     def confVOL_DMM(self):
#         try: 
#             cmd = "CONF:VOLT:DC\n"
#             print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(.5)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"func?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 if "VOLT" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1

#     def confCURR_DMM(self):
#         try: 
#             cmd = "CONF:CURR:DC\n"  
#             print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(.5)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"func?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 if "CURR" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1


# class GDM_DMM(BaseDMM):

#     def __init__(self,type):
        
#             self.obj = ''
#             self.type = type
            
#     def connect(self,dmm_id):
#         self.obj = None
#         status = "NOT CONNECTED"
#         try:
#             while 1:
#                 if self.type == "serial":
#                     if self.obj is None:
#                         # print("\nAvailable serial connections:\n")
#                         for port, desc, hwid in sorted(list_ports.comports()):
#                             # print("{}: {} [{}]".format(port, desc, hwid) + "\n")
#                             if dmm_id in hwid:
#                                 self.obj = serial.Serial(port, 115200)
#                                 self.obj.timeout = 1000    
#                                 self.obj.write(b"*IDN?\n")
#                                 data = self.obj.readline().decode()
#                                 # print(data)

                            
#                                 # print("GWInstek DMM found, connection initialized\n")
#                                 status = "CONNECTED"
#                                 return status, self.obj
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
#                             if "GDM" in data:
#                                 print("GDM DMM Found, connection initialized\n")
#                                 return self.obj
#                             else:
#                                 self.obj = None
#                         break
#                     else: 
#                         self.obj = None
#                         continue

#         except serial.SerialException as e:
#             print('Unable to open connection on serial port')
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
        
#     def setREMOTE_DMM(self):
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

#     def reset_DMM(self):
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

#     def write_DMM(self,command):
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

#     def setspeedHIGH_DMM(self):
#         try:
#             cmd = "SENS:DET:RATE M\n"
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
    
#     def setspeedLOW_DMM(self):
#         try:
#             cmd = "SENS:DET:RATE S\n"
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

#     def measRES_DMM(self):
#         try:
#             val = None
#             i=0
#             # cmd = "MEAS:RES?\n"
#             cmd = "VAL1?\n"
#             comm = self.obj.write(cmd.encode())
#             # print(comm)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 # print("Command writing done")
#                 val = ''
#                 # print(time.time())
#                 while 1:
#                     time.sleep(.3)
#                     val = self.obj.read_all().decode()
#                     if '\n' in val:
#                         # print(time.time())
#                         break
#                     i=i+1
#                     if i>30:
#                         return -1
#                 # time.sleep(1)
#                 # val = self.obj.read_all().decode()
#                 # print("$$$$$ => ", round(float(val),4))
#                 return round(float(val), 4)
#         except Exception as er:
#             print(er)
#             return -1

#     def measVOL_DMM(self):
#         try:
#             val = None
#             # cmd = "MEAS:VOLT:DC?\n"
#             cmd = "VAL1?\n"
#             # cmd ="READ?\n"
#             comm = self.obj.write(cmd.encode())
#             i=0
#             # print(comm)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 # print("Command writing done")
#                 val1 = b""
                
#                 while 1:
#                     time.sleep(.3)
#                     val1 += self.obj.read_all()
#                     if b'\n' in val1:
#                         break
#                     i=i+1
#                     if i>30:
#                         return -1

#                 val = val1.decode()

#                 # time.sleep(1)
#                 # val = self.obj.read_all().decode()
#                 # print("$$$$$ => ", round(float(val),4))
#                 return round(float(val), 4)
#         except Exception as er:
#             print(er)
#             return -1
        

#     def measRES_inRANGE_DMM(self,range):
#         try:
#             val = None
#             cmd = f"MEAS:RES? {range}\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 return round(float(val), 2)
#         except Exception as ex:
#             print(ex)
#             return "ERROR"

#     def confRES_DMM(self):
#         try: 
#             cmd = "CONF:RES\n"
#             # print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(.5)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 # print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"func?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 if "RES" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1

#     def confRES_inRANGE_DMM(self, rg):

#         try: 
#             cmd = f"CONF:RES {rg}\n"
#             print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(.5)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"FUNC?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 if "RES" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1

#     def confVOL_DMM(self):
#         try: 
#             cmd = "CONF:VOLT:DC\n"
#             print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(1)
#             if len(cmd) != comm:
#                 print("DMM Volr conf err")
#                 return -1
#             else:
#                 print("Command writing done")
#                 self.obj.write(b"FUNC?\n")
#                 time.sleep(1)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 self.obj.write(b"SAMP:COUN 1\n")
                
#                 if "VOLT" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1

#     def confCURR_DMM(self):
#         try: 
#             cmd = "CONF:CURR:DC\n"  
#             print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(.5)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"FUNC?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 if "CURR" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1


# class KS_DMM(BaseDMM):

#     def __init__(self,type):
        
#             self.obj = ''
#             self.type = type
            
#     def connect(self,dmm_id):
#         self.obj = None
#         try:
#             while 1:
#                 if self.type == "serial":
#                     if self.obj is None:
#                         print("\nAvailable serial connections:\n")
#                         for port, desc, hwid in sorted(list_ports.comports()):
#                             # print("{}: {} [{}]".format(port, desc, hwid) + "\n")
#                             self.obj = serial.Serial(port, 115200)
#                             self.obj.timeout = 1    
#                             self.obj.write(b"*IDN?\n")
#                             data = self.obj.readline().decode()
#                             print(data)

#                             if dmm_id in data:
#                                 print("OWON DMM found, connection initialized\n")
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
#                                 print("OWON DMM Found, connection initialized\n")
#                                 return self.obj
#                             else:
#                                 self.obj = None
#                         break
#                     else: 
#                         self.obj = None
#                         continue

#         except serial.SerialException as e:
#             print('Unable to open connection on serial port')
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
        
#     def setREMOTE_DMM(self):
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

#     def reset_DMM(self):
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

#     def write_DMM(self,command):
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

#     def setspeedHIGH_DMM(self):
#         try:
#             cmd = "RATE F\n"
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
    
#     def setspeedLOW_DMM(self):
#         try:
#             cmd = "RATE S\n"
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

#     def measRES_DMM(self):
#         try:
#             val = None
#             cmd = "MEAS:RES?\n"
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

#     def measVOL_DMM(self):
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
        

#     def measRES_inRANGE_DMM(self,range):
#         try:
#             val = None
#             cmd = f"MEAS:RES? {range}\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 return round(float(val), 2)
#         except Exception as ex:
#             print(ex)
#             return "ERROR"

#     def confRES_DMM(self):
#         try: 
#             cmd = "CONF:RES\n"
#             print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(.5)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"func?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 if "RES" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1

#     def confRES_inRANGE_DMM(self, rg):

#         try: 
#             cmd = f"CONF:RES {rg}\n"
#             print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(.5)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"func?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 if "RES" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1

#     def confVOL_DMM(self):
#         try: 
#             cmd = "CONF:VOLT:DC\n"
#             print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(.5)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"func?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 if "VOLT" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1

#     def confCURR_DMM(self):
#         try: 
#             cmd = "CONF:CURR:DC\n"  
#             print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(.5)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"func?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 if "CURR" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1


# class BK_DMM(BaseDMM):

#     def __init__(self,type):
        
#             self.obj = ''
#             self.type = type
            
#     def connect(self,dmm_id):
#         self.obj = None
#         try:
#             while 1:
#                 if self.type == "serial":
#                     if self.obj is None:
#                         print("\nAvailable serial connections:\n")
#                         for port, desc, hwid in sorted(list_ports.comports()):
#                             # print("{}: {} [{}]".format(port, desc, hwid) + "\n")
#                             self.obj = serial.Serial(port, 115200)
#                             self.obj.timeout = 1    
#                             self.obj.write(b"*IDN?\n")
#                             data = self.obj.readline().decode()
#                             print(data)

#                             if dmm_id in data:
#                                 print("BK DMM found, connection initialized\n")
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
#                             if "BK" in data:
#                                 print("BK DMM Found, connection initialized\n")
#                                 return self.obj
#                             else:
#                                 self.obj = None
#                         break
#                     else: 
#                         self.obj = None
#                         continue
#         except serial.SerialException as e:
#             print('Unable to open connection on serial port')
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
        
        
#     def setREMOTE_DMM(self):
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

#     def reset_DMM(self):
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

#     def write_DMM(self,command):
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

#     def setspeedHIGH_DMM(self):
#         try:
#             cmd = "RATE F\n"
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
    
#     def setspeedLOW_DMM(self):
#         try:
#             cmd = "RATE S\n"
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

#     def measRES_DMM(self):
#         try:
#             val = None
#             cmd = "MEAS:RES?\n"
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

#     def measVOL_DMM(self):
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
        

#     def measRES_inRANGE_DMM(self,range):
#         try:
#             val = None
#             cmd = f"MEAS:RES? {range}\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 return round(float(val), 2)
#         except Exception as ex:
#             print(ex)
#             return "ERROR"

#     def confRES_DMM(self):
#         try: 
#             cmd = "CONF:RES\n"
#             print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(.5)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"func?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 if "RES" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1

#     def confRES_inRANGE_DMM(self, rg):

#         try: 
#             cmd = f"CONF:RES {rg}\n"
#             print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(.5)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"func?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 if "RES" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1

#     def confVOL_DMM(self):
#         try: 
#             cmd = "CONF:VOLT:DC\n"
#             print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(.5)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"func?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 if "VOLT" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1

#     def confCURR_DMM(self):
#         try: 
#             cmd = "CONF:CURR:DC\n"  
#             print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(.5)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"func?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 if "CURR" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1


# class Gwenstek_DMM(BaseDMM):

#     def __init__(self,type):
        
#             self.obj = ''
#             self.type = type
            
#     def connect(self,dmm_id):
#         self.obj = None
#         try:
#             while 1:
#                 if self.type == "serial":
#                     if self.obj is None:
#                         # print("\nAvailable serial connections:\n")
#                         for port, desc, hwid in sorted(list_ports.comports()):
#                             # print("{}: {} [{}]".format(port, desc, hwid) + "\n")
#                             self.obj = serial.Serial(port, 115200)
#                             self.obj.timeout = 1    
#                             self.obj.write(b"*IDN?\n")
#                             data = self.obj.readline().decode()
#                             # print(data)

#                             if dmm_id in data:
#                                 # print("Gwenstek DMM found, connection initialized\n")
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
#                             if "Gwenstek" in data:
#                                 print("Gwenstek DMM Found, connection initialized\n")
#                                 return self.obj
#                             else:
#                                 self.obj = None
#                         break
#                     else: 
#                         self.obj = None
#                         continue
#         except serial.SerialException as e:
#             print('Unable to open connection on serial port')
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
        
#     def setREMOTE_DMM(self):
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

#     def reset_DMM(self):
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

#     def write_DMM(self,command):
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

#     def setspeedHIGH_DMM(self):
#         try:
#             cmd = "RATE F\n"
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
    
#     def setspeedLOW_DMM(self):
#         try:
#             cmd = "RATE S\n"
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

#     def measRES_DMM(self):
#         try:
#             val = None
#             cmd = "MEAS:RES?\n"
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

#     def measVOL_DMM(self):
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
        

#     def measRES_inRANGE_DMM(self,range):
#         try:
#             val = None
#             cmd = f"MEAS:RES? {range}\n"
#             comm = self.obj.write(cmd.encode())
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 return round(float(val), 2)
#         except Exception as ex:
#             print(ex)
#             return "ERROR"

#     def confRES_DMM(self):
#         try: 
#             cmd = "CONF:RES\n"
#             print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(.5)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"func?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 if "RES" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1

#     def confRES_inRANGE_DMM(self, rg):

#         try: 
#             cmd = f"CONF:RES {rg}\n"
#             print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(.5)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"func?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 if "RES" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1

#     def confVOL_DMM(self):
#         try: 
#             cmd = "CONF:VOLT:DC\n"
#             print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(.5)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"func?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 if "VOLT" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1

#     def confCURR_DMM(self):
#         try: 
#             cmd = "CONF:CURR:DC\n"  
#             print("Writting the command\n")
#             comm = self.obj.write(str(cmd).encode())
#             time.sleep(.5)
#             if len(cmd) != comm:
#                 return -1
#             else:
#                 print("Command writing done")
#                 time.sleep(.1)
#                 self.obj.write(b"func?\n")
#                 time.sleep(.5)
#                 val = self.obj.read_all().decode()
#                 print("val",val)
                
#                 if "CURR" in val:
#                     return 0
#                 else:
#                     return -1
#         except:
#             return -1





# # DMM models registered in this file
# DMM_REGISTRY = {
#     "GDM_DMM": GDM_DMM,
#     "Owon_DMM": Owon_DMM,
#     "KS_DMM": KS_DMM,
#     "BK_DMM": BK_DMM,
#     "Gwenstek_DMM": Gwenstek_DMM,
# }











import time
import serial
import pyvisa
from serial.tools import list_ports


class BaseDMM:
    """Shared SCPI methods for all DMM drivers."""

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
        # return 0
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

    def _conf_and_verify(self, cmd: str, expected: str):
        if self._write(cmd) != 0:
            return -1
        time.sleep(0.5)
        self.obj.write(b"FUNC?\n")
        time.sleep(0.5)
        val = self.obj.read_all().decode()
        return 0 if expected in val else -1

    def setREMOTE_DMM(self):
        return self._write("SYST:REM")

    def reset_DMM(self):
        return self._write("*RST")

    def write_DMM(self, command: str):
        return self._write(command)

    def setspeedHIGH_DMM(self):
        return self._write("RATE F")

    def setspeedLOW_DMM(self):
        return self._write("RATE S")

    def confRES_DMM(self):
        return self._conf_and_verify("CONF:RES", "RES")

    def confRES_inRANGE_DMM(self, rg):
        return self._conf_and_verify(f"CONF:RES {rg}", "RES")

    def confVOL_DMM(self):
        return self._conf_and_verify("CONF:VOLT:DC", "VOLT")

    def confCURR_DMM(self):
        return self._conf_and_verify("CONF:CURR:DC", "CURR")

    def measRES_DMM(self):
        try:
            if self._write("MEAS:RES?") != 0:
                return -1
            time.sleep(0.5)
            return round(float(self.obj.read_all().decode()), 2)
        except Exception:
            return -1

    def measVOL_DMM(self):
        try:
            if self._write("MEAS:VOLT?") != 0:
                return -1
            time.sleep(0.5)
            return round(float(self.obj.read_all().decode()), 2)
        except Exception:
            return -1

    def measRES_inRANGE_DMM(self, rg):
        try:
            if self._write(f"MEAS:RES? {rg}") != 0:
                return -1
            time.sleep(0.5)
            return round(float(self.obj.read_all().decode()), 2)
        except Exception:
            return "ERROR"

    # Standard aliases for test scripts (e.g., voltage.py)
    def measure_voltage(self):
        self.confVOL_DMM()
        return self.measVOL_DMM()

    def measure_resistance(self):
        self.confRES_DMM()
        return self.measRES_DMM()

    def _connect_by_id(self, dmm_id: str, visa_keyword: str):
        self.obj = None
        try:
            if self.type == "serial":
                for port, _, _ in sorted(list_ports.comports()):
                    try:
                        dev = serial.Serial(port, 115200, timeout=1)
                        dev.write(b"*IDN?\n")
                        data = dev.readline().decode()
                        if dmm_id in data:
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
            print(f"DMM connection error: {e}")
        return None


class Gwenstek_DMM(BaseDMM):
    def connect(self, dmm_id: str):
        return self._connect_by_id(dmm_id, "Gwenstek")


class Owon_DMM(BaseDMM):
    def connect(self, dmm_id: str):
        return self._connect_by_id(dmm_id, "Owon")


class KS_DMM(BaseDMM):
    def connect(self, dmm_id: str):
        return self._connect_by_id(dmm_id, "Owon")


class BK_DMM(BaseDMM):
    def connect(self, dmm_id: str):
        return self._connect_by_id(dmm_id, "BK")


class GDM_DMM(BaseDMM):
    def connect(self, dmm_id: str):
        if self.type == "serial":
            for port, _, hwid in sorted(list_ports.comports()):
                if dmm_id in hwid:
                    self.obj = serial.Serial(port, 115200, timeout=1)
                    return self.obj
            return None
        return self._connect_by_id(dmm_id, "GDM")

    def setspeedHIGH_DMM(self):
        return self._write("SENS:DET:RATE M")

    def setspeedLOW_DMM(self):
        return self._write("SENS:DET:RATE S")

    def measVOL_DMM(self):
        try:
            if self._write("VAL1?") != 0:
                return -1
            val = b""
            for _ in range(30):
                time.sleep(0.3)
                val += self.obj.read_all()
                if b"\n" in val:
                    return round(float(val.decode()), 4)
            return -1
        except Exception:
            return -1

    def measRES_DMM(self):
        return self.measVOL_DMM()


DMM_REGISTRY = {
    "GDM_DMM": GDM_DMM,
    "Owon_DMM": Owon_DMM,
    "KS_DMM": KS_DMM,
    "BK_DMM": BK_DMM,
    "Gwenstek_DMM": Gwenstek_DMM,
}
