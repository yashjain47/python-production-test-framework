import time
import serial
from serial.tools import list_ports
from threading import Lock
from pymodbus.client.serial import ModbusSerialClient
# from pymodbus.constants import Defaults       
from instruments.common.msg_popup import msg_popup

lock_relay = Lock()


class BaseRelay:
    pass


class Denkovi_RELAY(BaseRelay):

    # Initializing Relay
    def __init__(self,relay_count,total_channel):
        
        self.output = b''
        self.port_name = ''
        self.obj = ''
        self.relay_count = relay_count
        self.relay_channel = total_channel
        

    def connect(self, relay_id):
        try:
            self.obj = None
            if self.relay_channel == 4:
                self.obj = dae_RelayBoard.DAE_RelayBoard(dae_RelayBoard.DAE_RELAYBOARD_TYPE_4)
            elif self.relay_channel == 8:
                self.obj = dae_RelayBoard.DAE_RelayBoard(dae_RelayBoard.DAE_RELAYBOARD_TYPE_8)
            elif self.relay_channel == 16:
                self.obj = dae_RelayBoard.DAE_RelayBoard(dae_RelayBoard.DAE_RELAYBOARD_TYPE_16)

            self.obj.initialise()
            return self.obj
            
            
        except serial.SerialException as e:
            print('Unable to open connection on serial port')
            return -1

    def disconnect(self):
        try:
            self.obj.disconnect()
            return 0
        except:
            return -1
        
        
    def identity(self):
            try:
                data = None
                self.obj.write(b"*IDN?\n")
                data = self.obj.readline().decode()
                print(data)
                if len(data)!=0:
                    return data                     
                else:
                    return -1
                   
            except Exception as e:
                print(e)
                return -1
    
    def status(self):
        try:
            if self.obj is None or self.obj == "": 
                return -1
            else:
                return 0
        except:
            return -1
        
    # ON paticular Relay
    def setState_ON(self,relay_num,com):
        try:

            self.obj.setState(int(relay_num), True) # relay_no,state,relay_count
        
            return f"RELAY:{relay_num} Set Successful"
            

        except Exception as err:
            print(err)
            return -1

    # OFF paticular Relay
    def setState_OFF(self,relay_num,com):
        try:

            self.obj.setState(int(relay_num), False) # relay_no,state,relay_count
        
            return f"RELAY:{relay_num} Set Successful"
            

        except Exception as err:
            print(err)
            return -1


    # Function to set all relay on
    def setAll_ON(self,com):
        try:
            self.obj.setAllStatesOn()
            return f"ALL Relay ON Successful"
            
        except Exception as e:
            print(e)
            return -1

    # Function to set all relay off
    def setAll_OFF(self,com):
        try:
            self.obj.setAllStatesOff()

            return f"ALL Relay ON Successful"
            
        except Exception as e:
            print(e)
            return -1

    # Function to set relay combination on
    def setState_ON_comb(self, relay_list, com_list):
        try:
            print(relay_list)
            for i in range(len(relay_list)):
                self.obj.setState(int(relay_list[i]), True)
                    
            return f"ALL Required Relay ON Successful"
                
        except Exception as e:
            print(e)
            return -1
        
    # Function to set relay combination off
    def setState_OFF_comb(self, relay_list, com_list):
        try:

            print(relay_list)
            for i in range(len(relay_list)):
                self.obj.setState(int(relay_list[i]), False)
                    
            return f"ALL Required Relay ON Successful"

        except Exception as e:
            print(e)
            return -1


class Modbus_RELAY(BaseRelay):
    
    # Initializing Relay
    
    def __init__(self, relay_count, total_channel):
        self.output = b''
        self.port_name = ''
        self.obj = ''
        self.relay_count = relay_count
        self.relay_channel = total_channel
        self.count = 0
        
        
    def connect(self, relay_id):
        try:
            status = "NOT CONNECTED"
            self.obj = None
            port, desc, hwid = "", "", ""
            # print("\nAvailable serial connections:\n")
            for port, desc, hwid in sorted(list_ports.comports()):
                # print("{}: {} [{}]".format(port, desc, hwid) + "\n")
               
                if relay_id in hwid:
                    Defaults.RetryOnEmpty = True
                    self.obj = ModbusSerialClient(method='rtu', port=port, baudrate=9600)
                    time.sleep(.5)
                    self.obj.connect()
                    status = "CONNECTED"
                    # print("Relay "+ status)
                    break
                    
            return status, self.obj

        except serial.SerialException as e:
            print('Unable to open connection on serial port')
            status, self.obj
            return -1
        
        finally:
            return status, self.obj
        
        
        
    def disconnect(self):
        try:
            self.obj = ""
            return 0
        except:
            return -1
        
        
    def identity(self):
            try:
                data = None
                self.obj.write(b"*IDN?\n")
                data = self.obj.readline().decode()
                print(data)
                if len(data)!=0:
                    return data                     
                else:
                    return -1
                   
            except Exception as e:
                print(e)
                return -1
    
    def status(self):
        try:
            if self.obj is None or self.obj == "": 
                return -1
            else:
                return 0
        except:
            return -1

    # ON paticular Relay
    def setState_ON(self,relay_num):
        try:
            # print("count",self.count)
            # print("~~~~~~~~~Self Count Started~~~~~~~~~~")
            self.count = self.count + 1
            print("Total relay on: ",self.count)
            if self.count <= 800:

                if 8 >= relay_num >= 1:
                    print(relay_num)
                    regs = self.obj.write_coil(int(relay_num)-1,1,1) # relay_no,state,relay_count
                    
                elif 16 >= relay_num >= 9:
                    relay_no = (relay_num - 8)
                    print(relay_no)
                    regs = self.obj.write_coil(int(relay_no)-1,1,2)
                elif 24 >= relay_num >= 17:
                    relay_no = (relay_num - 16) 
                    regs = self.obj.write_coil(int(relay_no)-1,1,3)
                elif 32 >= relay_num >= 25:
                    relay_no = (relay_num - 24) 
                    regs = self.obj.write_coil(int(relay_no)-1,1,4)
                elif 40 >= relay_num >= 33:
                    relay_no = (relay_num - 32) 
                    regs = self.obj.write_coil(int(relay_no)-1,1,5)
                elif 48 >= relay_num >= 41:
                    relay_no = (relay_num - 40) 
                    regs = self.obj.write_coil(int(relay_no)-1,1,6)
                elif 56 >= relay_num >= 49:
                    relay_no = (relay_num - 48) 
                    regs = self.obj.write_coil(int(relay_no)-1,1,7)
                elif 64 >= relay_num >= 57:
                    relay_no = (relay_num - 56) 
                    regs = self.obj.write_coil(int(relay_no)-1,1,8)
                elif 72 >= relay_num >= 65:
                    relay_no = (relay_num - 64) 
                    regs = self.obj.write_coil(int(relay_no)-1,1,9)
                elif 80 >= relay_num >= 73:
                    relay_no = (relay_num - 72) 
                    regs = self.obj.write_coil(int(relay_no)-1,1,10)
                elif 88 >= relay_num >= 81:
                    relay_no = (relay_num - 80) 
                    regs = self.obj.write_coil(int(relay_no)-1,1,11)
                elif 96 >= relay_num >= 89:
                    relay_no = (relay_num - 88)
                    print(relay_no) 
                    regs = self.obj.write_coil(int(relay_no)-1,1,12)
                elif 104 >= relay_num >= 97:
                    relay_no = (relay_num - 96)
                    print(relay_no) 
                    regs = self.obj.write_coil(int(relay_no)-1,1,13)

                # print(regs)
            
                return f"RELAY:{relay_num} Set Successful"
            else:
                print("count exceeded")
            

        except Exception as err:
            print(err)
            return -1

    # OFF paticular Relay
    def setState_OFF(self,relay_num):
        try:
            
            self.count = self.count - 1
            # print("Total relay on before 0: ",self.count)
            if self.count < 0:
                self.count = 0
            # print("Total relay on after OFF -> ",self.count)

            if 8 >= relay_num >= 1:

                regs = self.obj.write_coil(int(relay_num)-1,0,1) # relay_no,state,relay_count
            elif 16 >= relay_num >= 9:
                relay_no = (relay_num - 8)
                regs = self.obj.write_coil(int(relay_no)-1,0,2)
            elif 24 >= relay_num >= 17:
                relay_no = (relay_num - 16) 
                regs = self.obj.write_coil(int(relay_no)-1,0,3)
            elif 32 >= relay_num >= 25:
                relay_no = (relay_num - 24) 
                regs = self.obj.write_coil(int(relay_no)-1,0,4)
            elif 40 >= relay_num >= 33:
                relay_no = (relay_num - 32)
                regs = self.obj.write_coil(int(relay_no)-1,0,5)
            elif 48 >= relay_num >= 41:
                relay_no = (relay_num - 40) 
                regs = self.obj.write_coil(int(relay_no)-1,0,6)
            elif 56 >= relay_num >= 49:
                relay_no = (relay_num - 48) 
                regs = self.obj.write_coil(int(relay_no)-1,0,7)
            elif 64 >= relay_num >= 57:
                relay_no = (relay_num - 56) 
                regs = self.obj.write_coil(int(relay_no)-1,0,8)
            elif 72 >= relay_num >= 65:
                relay_no = (relay_num - 64) 
                regs = self.obj.write_coil(int(relay_no)-1,0,9)
            elif 80 >= relay_num >= 73:
                relay_no = (relay_num - 72) 
                regs = self.obj.write_coil(int(relay_no)-1,0,10)
            elif 88 >= relay_num >= 81:
                relay_no = (relay_num - 80) 
                regs = self.obj.write_coil(int(relay_no)-1,0,11)
            elif 96 >= relay_num >= 89:
                relay_no = (relay_num - 88) 
                regs = self.obj.write_coil(int(relay_no)-1,0,12)
            elif 104 >= relay_num >= 97:
                relay_no = (relay_num - 96)
                print(relay_no) 
                regs = self.obj.write_coil(int(relay_no)-1,0,13)
            
            # print(regs)

            return f"RELAY:{relay_num} Unset Successful"
            
        except Exception as err:
            print(err)
            return -1

    
    def setState_ON_OFF(self,relay_num,state):
        try:
            # print("count",self.count)
            # print("~~~~~~~~~Self Count Started~~~~~~~~~~")
            # lock here
            lock_status = lock_relay.acquire()
            if state == "ON":
                self.count = self.count + 1
                # print("Total relay on: ",self.count)
                if self.count <= 800:

                    if 8 >= relay_num >= 1:
                        # print(relay_num)
                        regs = self.obj.write_coil(int(relay_num)-1,1,1) # relay_no,state,relay_count
                        
                    elif 16 >= relay_num >= 9:
                        relay_no = (relay_num - 8)
                        # print(relay_no)
                        regs = self.obj.write_coil(int(relay_no)-1,1,2)
                    elif 24 >= relay_num >= 17:
                        relay_no = (relay_num - 16) 
                        regs = self.obj.write_coil(int(relay_no)-1,1,3)
                    elif 32 >= relay_num >= 25:
                        relay_no = (relay_num - 24) 
                        regs = self.obj.write_coil(int(relay_no)-1,1,4)
                    elif 40 >= relay_num >= 33:
                        relay_no = (relay_num - 32) 
                        regs = self.obj.write_coil(int(relay_no)-1,1,5)
                    elif 48 >= relay_num >= 41:
                        relay_no = (relay_num - 40) 
                        regs = self.obj.write_coil(int(relay_no)-1,1,6)
                    elif 56 >= relay_num >= 49:
                        relay_no = (relay_num - 48) 
                        regs = self.obj.write_coil(int(relay_no)-1,1,7)
                    elif 64 >= relay_num >= 57:
                        relay_no = (relay_num - 56) 
                        regs = self.obj.write_coil(int(relay_no)-1,1,8)
                    elif 72 >= relay_num >= 65:
                        relay_no = (relay_num - 64) 
                        regs = self.obj.write_coil(int(relay_no)-1,1,9)
                    elif 80 >= relay_num >= 73:
                        relay_no = (relay_num - 72) 
                        regs = self.obj.write_coil(int(relay_no)-1,1,10)
                    elif 88 >= relay_num >= 81:
                        relay_no = (relay_num - 80) 
                        regs = self.obj.write_coil(int(relay_no)-1,1,11)
                    elif 96 >= relay_num >= 89:
                        relay_no = (relay_num - 88)
                        # print(relay_no) 
                        regs = self.obj.write_coil(int(relay_no)-1,1,12)
                    elif 104 >= relay_num >= 97:
                        relay_no = (relay_num - 96)
                        # print(relay_no) 
                        regs = self.obj.write_coil(int(relay_no)-1,1,13)

                    # print(regs)
                
                    return f"RELAY:{relay_num} Set Successful"
                else:
                    print("count exceeded")
                

   
            if state == "OFF":
                self.count = self.count - 1
                # print("Total relay on before 0: ",self.count)
                if self.count < 0:
                    self.count = 0
                # print("Total relay on after OFF -> ",self.count)

                if 8 >= relay_num >= 1:

                    regs = self.obj.write_coil(int(relay_num)-1,0,1) # relay_no,state,relay_count
                elif 16 >= relay_num >= 9:
                    relay_no = (relay_num - 8)
                    regs = self.obj.write_coil(int(relay_no)-1,0,2)
                elif 24 >= relay_num >= 17:
                    relay_no = (relay_num - 16) 
                    regs = self.obj.write_coil(int(relay_no)-1,0,3)
                elif 32 >= relay_num >= 25:
                    relay_no = (relay_num - 24) 
                    regs = self.obj.write_coil(int(relay_no)-1,0,4)
                elif 40 >= relay_num >= 33:
                    relay_no = (relay_num - 32)
                    regs = self.obj.write_coil(int(relay_no)-1,0,5)
                elif 48 >= relay_num >= 41:
                    relay_no = (relay_num - 40) 
                    regs = self.obj.write_coil(int(relay_no)-1,0,6)
                elif 56 >= relay_num >= 49:
                    relay_no = (relay_num - 48) 
                    regs = self.obj.write_coil(int(relay_no)-1,0,7)
                elif 64 >= relay_num >= 57:
                    relay_no = (relay_num - 56) 
                    regs = self.obj.write_coil(int(relay_no)-1,0,8)
                elif 72 >= relay_num >= 65:
                    relay_no = (relay_num - 64) 
                    regs = self.obj.write_coil(int(relay_no)-1,0,9)
                elif 80 >= relay_num >= 73:
                    relay_no = (relay_num - 72) 
                    regs = self.obj.write_coil(int(relay_no)-1,0,10)
                elif 88 >= relay_num >= 81:
                    relay_no = (relay_num - 80) 
                    regs = self.obj.write_coil(int(relay_no)-1,0,11)
                elif 96 >= relay_num >= 89:
                    relay_no = (relay_num - 88) 
                    regs = self.obj.write_coil(int(relay_no)-1,0,12)
                elif 104 >= relay_num >= 97:
                    relay_no = (relay_num - 96)
                    print(relay_no) 
                    regs = self.obj.write_coil(int(relay_no)-1,0,13)
                
                # print(regs)

                return f"RELAY:{relay_num} Unset Successful"
            
        except Exception as err:
            print(err)
            return -1

        finally:
            time.sleep(.2)
            # lock rel
            if lock_status == True:
                lock_relay.release()


    # Function to set all relay on
    def setAll_ON(self):
        try:
            for i in range(1,self.relay_count+1):
                print(i)
                for j in range(8):
                        
                    print("R=",j+1)
                    regs = self.obj.write_coil(j+1,1, i)
                    time.sleep(.2)
            
                    # print(regs)

            return f"ALL Relay OFF Successful"
            
        except Exception as e:
            print(e)
            return -1

    # Function to set all relay off
    def setAll_OFF(self):
        try:
            for i in range(1,self.relay_count+1):
                print(i)
                for j in range(8):
                        
                    print("RELAY BOARD ",j+1)
                    regs = self.obj.write_coil(j,0, i)
                    time.sleep(.2)
            
                    # print(regs)

            return f"ALL Relay OFF Successful"
            
        except Exception as e:
            print(e)
            return -1

    # Function to set all relay on
    def setAllON_anyRelayBoard(self,relay_address):
        try:
            
            regs = self.obj.write_coils(0,[1]*8, relay_address)
            # print(regs)
            return f"ALL Relay ON Successful"
            
        except Exception as e:
            print(e)
            return -1

    # Function to set all relay off
    def setAllOFF_anyRelayBoard(self,relay_address):
        try:
            time.sleep(.2)
            regs = self.obj.write_coils(0,[0]*8, relay_address)
            # print("A Relay")
            # print(regs)
            time.sleep(.2)
            regs = self.obj.write_coils(0,[0]*8, relay_address)
            # print("B Relay")
            # print(regs)
            self.count=0
            return f"ALL Relay OFF Successful"
            
        except Exception as e:
            print("Exception ", e)
            return -1

    # Function to set relay combination on
    def setState_ON_comb(self, relay_list):
        try:
            print(relay_list)
            for i in range(len(relay_list)):
                if 8 >= int(relay_list[i]) >= 1:
                    self.obj.write_coil(relay_list[i]-1,1,1)
            
                elif 16 >= int(relay_list[i]) >= 9:
                    relay_num = (int(relay_list[i]) - 8)
                    self.obj.write_coil(int(relay_num)-1,1,2)

                elif 24 >= int(relay_list[i]) >= 17:
                    relay_num = (int(relay_list[i]) - 16) 
                    self.obj.write_coil(int(relay_num)-1,1,3)

                elif 32 >= int(relay_list[i]) >= 25:
                    relay_num = (int(relay_list[i]) - 24) 
                    self.obj.write_coil(int(relay_num)-1,1,4)

                elif 40 >= int(relay_list[i]) >= 33:
                    relay_num = (int(relay_list[i]) - 32) 
                    self.obj.write_coil(int(relay_num)-1,1,5)

                elif 48 >= int(relay_list[i]) >= 41:
                    relay_num = (int(relay_list[i]) - 40) 
                    self.obj.write_coil(int(relay_num)-1,1,6)

                elif 56 >= int(relay_list[i]) >= 49:
                    relay_num = (int(relay_list[i]) - 48) 
                    self.obj.write_coil(int(relay_num)-1,1,7)

                elif 64 >= int(relay_list[i]) >= 57:
                    relay_num = (int(relay_list[i]) - 56) 
                    self.obj.write_coil(int(relay_num)-1,1,8)

                elif 72 >= int(relay_list[i]) >= 65:
                    relay_num = (int(relay_list[i]) - 64) 
                    self.obj.write_coil(int(relay_num)-1,1,9)

                elif 80 >= int(relay_list[i]) >= 73:
                    relay_num = (int(relay_list[i]) - 72) 
                    self.obj.write_coil(int(relay_num)-1,1,10)
                
                elif 88 >= int(relay_list[i]) >= 81:
                    relay_num = (int(relay_list[i]) - 80) 
                    self.obj.write_coil(int(relay_num)-1,1,11)

                elif 96 >= int(relay_list[i]) >= 89:
                    relay_num = (int(relay_list[i]) - 88) 
                    self.obj.write_coil(int(relay_num)-1,1,12)
                
                
                    
            return f"ALL Required Relay ON Successful"
                
        except Exception as e:
            print(e)
            return -1
        
    # Function to set relay combination off
    def setState_OFF_comb(self, relay_list, com_list):
        try:
            for i in range(len(relay_list)):
                if 8 >= int(relay_list[i]) >= 1:
                    self.obj.write_coil(relay_list[i]-1,0,1)
                    
                elif 16 >= int(relay_list[i]) >= 9:
                    relay_num = (int(relay_list[i]) - 8) 
                    self.obj.write_coil(int(relay_num)-1,0,2)
                    
                elif 24 >= int(relay_list[i]) >= 17:
                    relay_num = (int(relay_list[i]) - 16) 
                    self.obj.write_coil(int(relay_num)-1,0,3)
                    
                elif 32 >= int(relay_list[i]) >= 25:
                    relay_num = (int(relay_list[i]) - 24) 
                    self.obj.write_coil(int(relay_num)-1,0,4)
                    
                elif 40 >= int(relay_list[i]) >= 33:
                    relay_num = (int(relay_list[i]) - 32) 
                    self.obj.write_coil(int(relay_num)-1,0,5)

                elif 48 >= int(relay_list[i]) >= 41:
                    relay_num = (int(relay_list[i]) - 40) 
                    self.obj.write_coil(int(relay_num)-1,0,6)
                                        
                elif 56 >= int(relay_list[i]) >= 49:
                    relay_num = (int(relay_list[i]) - 48) 
                    self.obj.write_coil(int(relay_num)-1,0,7)

                elif 64 >= int(relay_list[i]) >= 57:
                    relay_num = (int(relay_list[i]) - 56) 
                    self.obj.write_coil(int(relay_num)-1,0,8)

                elif 72 >= int(relay_list[i]) >= 65:
                    relay_num = (int(relay_list[i]) - 64) 
                    self.obj.write_coil(int(relay_num)-1,0,9)

                elif 80 >= int(relay_list[i]) >= 73:
                    relay_num = (int(relay_list[i]) - 72) 
                    self.obj.write_coil(int(relay_num)-1,0,10)
                
                elif 88 >= int(relay_list[i]) >= 81:
                    relay_num = (int(relay_list[i]) - 80) 
                    self.obj.write_coil(int(relay_num)-1,0,11)

                elif 96 >= int(relay_list[i]) >= 89:
                    relay_num = (int(relay_list[i]) - 88) 
                    self.obj.write_coil(int(relay_num)-1,0,12)
                    
            return f"ALL Required Relay OFF Successful"
                
        except Exception as e:
            print(e)
            return -1


    def all_relay_off(self, count):
        try:
            for i in range(count):
                print(i+1, " Relay")
                relay_address = i+1
                regs = self.obj.write_coils(0,[0]*8, relay_address)
                # print("A Relay")
                # print(regs)
                time.sleep(.3)
                regs = self.obj.write_coils(0,[0]*8, relay_address)
                # print("B Relay")
                # print(regs)

                # self.setAllOFF_anyRelayBoard(i+1)
                time.sleep(.3)
            self.count=0
        except Exception as e:
            print("Exception: ", e)
            pass

    def tr(self):

        rl_Ad = 13
        rr = self.obj.read_discrete_inputs(0, 8, rl_Ad)
        res = rr.bits
        print("response: ",res)
        return res

    def close_num(self):
        try:
            dut = 1 
            rl_Ad = 13
            r1 = 89
            r2 = 90

            rr = self.obj.read_discrete_inputs(0, 8, rl_Ad)
            print("rrrr",rr)
            res = rr.bits
            print("response: ",res)
            
            # res = self.tr() 
            
            if res[0] == False:
                status = "Closed"
            
            else:
                status = "Opened"
                msg_popup("\tDUT : Jack is closing, After closure please connect ethernet cable.".format(dut), "\tDUT-{} : Note".format(dut))
                # rr = self.setState_ON_OFF(r2, "ON")
                # time.sleep(10)
                rr = self.setState_ON_OFF(r2, "OFF")
                rr = self.setState_ON_OFF(r1, "ON")
                time.sleep(4)
                rr = self.setState_ON_OFF(r1, "OFF")
                # time.sleep(4)
                re = self.obj.read_discrete_inputs(0, 8, rl_Ad)
                res = re.bits
                # print("response: ",res)
                if res[0] == False:
                    print("Closed")
                    status = "Closed"
                else:
                    print("Fail")
                    status = "Still Opened"
            
            return status

        except Exception as e:
            print(e)
            return -1
    
    def open_num(self):
        try: 
            dut = 1
            rl_Ad = 13
            r1 = 89
            r2 = 90
            
            rr = self.obj.read_discrete_inputs(0, 8, rl_Ad)
            res = rr.bits
            print("response: ",res)
            
            if res[0] == True:
                status = "Opened"
            
            else:  
                status = "Closed"
                time.sleep(.5)
                # print("dut off status: ", r)
                # r = str(r)
                msg_popup("\tDUT-{} : Jack is opening, make sure both ethernet cable not be connected.".format(dut), "\tDUT-{} : Note".format(dut))
                # if "False" in r or "Unset" in r:
                
                rr = self.setState_ON_OFF(r1, "OFF")
                rr = self.setState_ON_OFF(r2, "ON")
                time.sleep(4)
                rr = self.setState_ON_OFF(r2, "OFF")
                # time.sleep(4)
                re = self.obj.read_discrete_inputs(0, 8, rl_Ad)
                res = re.bits
                # print("response: ",res)
                if res[0] == True: # and res[1] == False:
                    print("Opened")
                    status = "Opened."
                else:
                    print("Fail")
                    status = "Still Closed"
            
                
            return status

        except Exception as e:
            print(e)
            return -1
  

RELAY_REGISTRY = {
    "Modbus_RELAY": Modbus_RELAY,
    "Denkovi_RELAY": Denkovi_RELAY,
}




