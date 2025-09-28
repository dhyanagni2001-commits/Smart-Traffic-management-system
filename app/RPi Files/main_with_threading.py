#Main program file

#CONSTANTS / PARAMETERS

isTest = True

THRESHOLD_DIST = 15 #In cm

DEFAULT_TIME = 5    #In sec

SYNC_TIME = 1       #In sec

MIN_TIME = 2        #In sec
MAX_TIME = 10       #In sec

MAX_LIMIT = 30 # In cm --> Distance at which the sensor to be placed from the center of the circle

'''Needed to avoid large green LED ON time due to error in distance
measurement by Ultrasonic sensor during demonstration
NOT NEEDED IN ACTUAL PROTOTYPE'''

#LANE ENUMERATIONS

LANE_1 = 1
LANE_2 = 2
LANE_3 = 3
LANE_4 = 4

#Value counted by system in 1 sec (ASSUMPTION)

COUNT_PER_SEC = 1765    #Approx 1.76 crore

currentLane = LANE_1
prevLane = LANE_4
isResetSwitchPressed = False
isToggleSwitchPressed = False
isLane1Overridden = False
isLane2Overridden = False
isLane3Overridden = False
isLane4Overridden = False

#IMPORT libraries

import RPi.GPIO as GPIO
import time
from ubidots import ApiClient
from threading import Thread

print "Library imported successfully..."
#Initial SETUP of libraries

c = threading.Condition()

GPIO.setmode(GPIO.BOARD)
GPIO.setwarnings(False)

test_token = "BBFF-ILIGBuuNnKrhMLwpyzOQnns6A3vojv"
test_s1_token = "5f29d2721d847228beb32fd6"
test_s2_token = "5f29d27b1d8472278b6e71a1"
test_s3_token = "5f29d29c1d84722926f99e85"
test_s4_token = "5f29d2a41d84722959e429fc"

token = "BBFF-qCO3dRc0lxWeRXB4nQNL8tARDTKl19"
s1_token = "5f4b41671d84725f0b25894b"
s2_token = "5f4b42ad1d8472651ba86ee9"
s3_token = "5f4b42b31d84726523a5d68c"
s4_token = "5f4b4b8a1d847208f1020eb7"

if(isTest):
    api = ApiClient(token = test_token) #Update Token when needed

    S1 = api.get_variable(test_s1_token)
    S2 = api.get_variable(test_s2_token)
    S3 = api.get_variable(test_s3_token)
    S4 = api.get_variable(test_s4_token)
else:
    api = ApiClient(token = token) #Update Token when needed

    S1 = api.get_variable(s1_token)
    S2 = api.get_variable(s2_token)
    S3 = api.get_variable(s3_token)
    S4 = api.get_variable(s4_token)

'''LANES
        3
        |
    2---|---4
        |
        1
'''

#PIN Declarations | TOTAL PINS USED = 26/26

#LED Pins

L1R = 3
L1G = 5
L2R = 7
L2G = 11
L3R = 13
L3G = 15
L4R = 29
L4G = 31

GPIO.setup(L1R,GPIO.OUT)
GPIO.setup(L1G,GPIO.OUT)
GPIO.setup(L2R,GPIO.OUT)
GPIO.setup(L2G,GPIO.OUT)
GPIO.setup(L3R,GPIO.OUT)
GPIO.setup(L3G,GPIO.OUT)
GPIO.setup(L4R,GPIO.OUT)
GPIO.setup(L4G,GPIO.OUT)

#Ultrasonic sensor pins | Vcc = 5V

L1T = 33
L1E = 35
L2T = 37
L2E = 12
L3T = 16
L3E = 18
L4T = 32
L4E = 36

GPIO.setup(L1T,GPIO.OUT)
GPIO.setup(L1E,GPIO.IN,pull_up_down=GPIO.PUD_UP)
GPIO.setup(L2T,GPIO.OUT)
GPIO.setup(L2E,GPIO.IN,pull_up_down=GPIO.PUD_UP)
GPIO.setup(L3T,GPIO.OUT)
GPIO.setup(L3E,GPIO.IN,pull_up_down=GPIO.PUD_UP)
GPIO.setup(L4T,GPIO.OUT)
GPIO.setup(L4E,GPIO.IN,pull_up_down=GPIO.PUD_UP)

#Motor Pins | Vcc = 5V

# LANE-1 Motor

IN_1_1 = 38
IN_1_2 = 40

GPIO.setup(IN_1_1,GPIO.OUT)
GPIO.setup(IN_1_2,GPIO.OUT)

# LANE-2 Motor

IN_2_1 = 22
IN_2_2 = 19

GPIO.setup(IN_2_1,GPIO.OUT)
GPIO.setup(IN_2_2,GPIO.OUT)

# LANE-3 Motor

IN_3_1 = 21
IN_3_2 = 24

GPIO.setup(IN_3_1,GPIO.OUT)
GPIO.setup(IN_3_2,GPIO.OUT)

# LANE-4 Motor

IN_4_1 = 23
IN_4_2 = 26

GPIO.setup(IN_4_1,GPIO.OUT)
GPIO.setup(IN_4_2,GPIO.OUT)

#RESET switch

R = 8

GPIO.setup(R,GPIO.IN,pull_up_down=GPIO.PUD_UP)

#TOGGLE switch between SMART / NORMAL mode

T = 10

GPIO.setup(T,GPIO.IN,pull_up_down=GPIO.PUD_UP)

#Lane control switch in cloud

print "Pin declaration successful..."

#Functions / Routines

#Function to set a time delay of given time in sec

def delay(dt):
    time.sleep(dt)

'''Function to get the current time
Return the UNIX timestamp of the current time'''

def now():
    return time.time()

#Function to set a given pin HIGH

def high(pin):
    GPIO.output(pin,1)

#Function to set a given pin LOW

def low(pin):
    GPIO.output(pin,0)

'''Function to read the pin value of given pin
Return 0 or 1'''

def inp(pin):
    return GPIO.input(pin)

#Function to turn on LED of given pin

def ledOn(pin):
    high(pin)

#Function to turn off LED of given pin

def ledOff(pin):
    low(pin)

'''Function to rotate motor connected to given two IN pins
in clock-wise direction'''

def startClk(IN1,IN2):
    low(IN1)
    high(IN2)

'''Function to rotate motor connected to given two IN Pins
in counter clock-wise direction'''

def startAClk(IN1,IN2):
    high(IN1)
    low(IN2)

#Function to stop motor connected to given two IN pins

def stopMotor(IN1,IN2):
    low(IN1)
    low(IN2)

#Function to sync the tyre spikes during lane switching

def syncTeeth():
    print "Synchronizing Teeths..."
    global IN_1_1, IN_1_2, IN_2_1, IN_2_2, IN_3_1, IN_3_2, IN_4_1, IN_4_2, SYNC_TIME, prevLane, currentLane, LANE_1, LANE_2, LANE_3, LANE_4
    # PREV_1, PREV_2, CUR_1, CUR_2
    if(currentLane==LANE_1):
        ledOff(L1R)
        CUR_1 = IN_1_1
        CUR_2 = IN_1_2
    elif(currentLane==LANE_2):
        ledOff(L2R)
        CUR_1 = IN_2_1
        CUR_2 = IN_2_2
    elif(currentLane==LANE_3):
        ledOff(L3R)
        CUR_1 = IN_3_1
        CUR_2 = IN_3_2
    else:
        ledOff(L4R)
        CUR_1 = IN_4_1
        CUR_2 = IN_4_2
    if(prevLane==LANE_1):
        ledOff(L1R)
        PREV_1 = IN_1_1
        PREV_2 = IN_1_2
    elif(prevLane==LANE_2):
        ledOff(L2R)
        PREV_1 = IN_2_1
        PREV_2 = IN_2_2
    elif(prevLane==LANE_3):
        ledOff(L3R)
        PREV_1 = IN_3_1
        PREV_2 = IN_3_2
    else:
        ledOff(L4R)
        PREV_1 = IN_4_1
        PREV_2 = IN_4_2
    startClk(CUR_1,CUR_2)
    startAClk(PREV_1,PREV_2)
    delay(SYNC_TIME)
    stopMotor(CUR_1,CUR_2)
    stopMotor(PREV_1,PREV_2)

'''Function to check if a switch connected to given pin is pressed
Return True / False
May or may not return immediately, depends on the state of the switch'''

def checkSwitch(switch):
    if(inp(switch)==0):
        print "switch pressed..."
        while(inp(switch)==0):
            pass
        print "switch released..."
        return True
    return False

'''Function to measure distance using Ultrasonic sensor
connected to given trig & echo pins
Return the distance of obstacle in cm
Donot return immediately, as the echo pulse remains high for certain time'''

def getDistance(trig,echo):
    high(trig)
    delay(0.0005)
    low(trig)
    print "Reading Ultrasonic sensor value..."
    while(inp(echo)==0):
        start = now()
    while(inp(echo)==1):
        end = now()
    elapse = end-start
    distance = elapse*34300/2
    return distance

'''Function to get traffic of given lane enumeration
Return difference in value of set threshold distance & actual distance
Donot return immediately as the function calls getDistance()'''

def getTraffic(lane):
    global LANE_1,LANE_2,LANE_3,THRESHOLD_DIST,MAX_LIMIT
    if(lane==LANE_1):
        global L1T,L1E
        dist = getDistance(L1T,L1E)
    elif(lane==LANE_2):
        global L2T,L2E
        dist = getDistance(L2T,L2E)
    elif(lane==LANE_3):
        global L3T,L3E
        dist = getDistance(L3T,L3E)
    else:
        global L4T,L4E
        dist = getDistance(L4T,L4E)
    return MAX_LIMIT-THRESHOLD_DIST-dist  # Place sensor over divider at the end with distance taken as MAX_LIMIT
    # diff max value (when dist is zero) = MAX_LIMIT-THRESHOLD_DIST = THRESHOLD_DIST (if MAX_LIMIT = 2*THRESHOLD_DIST) --> Indicates max traffic (+ve)
    # diff min value (when dist is MAX_LIMIT) = -THRESHOLD_DIST --> Indicates min value (-ve)

'''Function to calculate the time for which green LED
to be ON for given traffic
Return time in sec'''

def greenTime(diff):
    global THRESHOLD_DIST,DEFAULT_TIME,MIN_TIME,MAX_TIME
    time = DEFAULT_TIME
    time = time+(diff*DEFAULT_TIME/THRESHOLD_DIST)
    if(time<MIN_TIME):
        time = MIN_TIME
    elif(time>MAX_TIME):
        time = MAX_TIME
    return time

#Function to RESET traffic signals

def resetSignals():
    global L1R,L1G,L2R,L2G,L3R,L3G,L4R,L4G
    ledOff(L1R)
    ledOff(L2R)
    ledOff(L3R)
    ledOff(L4R)
    ledOff(L1G)
    ledOff(L2G)
    ledOff(L3G)
    ledOff(L4G)

def resetMotors():
    global IN_1_1, IN_1_2, IN_2_1, IN_2_2, IN_3_1, IN_3_2, IN_4_1, IN_4_2
    stopMotor(IN_1_1,IN_1_2)
    stopMotor(IN_2_1,IN_2_2)
    stopMotor(IN_3_1,IN_3_2)
    stopMotor(IN_4_1,IN_4_2)

#Function to SET traffic signals

def setSignals():
    global L1R,L2R,L3R,L4R
    ledOn(L1R)
    ledOn(L2R)
    ledOn(L3R)
    ledOn(L4R)

#Function to set GO of a given lane enumeration & STOP others

def goLane(lane):
    global LANE_1,LANE_2,LANE_3
    resetSignals()
    setSignals()
    if(lane==LANE_1):
        global L1R,L1G
        ledOn(L1G)
        ledOff(L1R)
    elif(lane==LANE_2):
        global L2R,L2G
        ledOn(L2G)
        ledOff(L2R)
    elif(lane==LANE_3):
        global L3R,L3G
        ledOn(L3G)
        ledOff(L3R)
    else:
        global L4R,L4G
        ledOn(L4G)
        ledOff(L4R)

def checkIfSwitchPressed():
    isResetSwitchPressed = checkSwitch(R)
    isToggleSwitchPressed = checkSwitch(T)
    return (isResetSwitchPressed or isToggleSwitchPressed)

'''Function to find the lane to Override based on
the value of the control switches in cloud
Return the lane enumeration that is to be overriden
Return time may depend on the latency of the internet speed'''

def monitorLane1():
    global S1,LANE_1,currentLane,isLane1Overridden,c
    print "Current Lane: LANE",currentLane
    print "Inside overrideLane()"
    while(True):
        if(S1.get_values(1)[0]['value']==1):
            print "Lane Overriden: 1"
            isLane1Overridden = True
            c.acquire()
            currentLane = LANE_1
            c.release()
        else:
            print "Inside else..."
            isLane1Overridden = False

lane1Thread = Thread(target=monitorLane1)
lane1Thread.start()

def monitorLane2():
    global S2,LANE_2,currentLane,isLane2Overridden,c
    print "Current Lane: LANE",currentLane
    print "Inside overrideLane()"
    while(True):
        if(S2.get_values(1)[0]['value']==1):
            print "Lane Overriden: 2"
            isLane2Overridden = True
            c.acquire()
            currentLane = LANE_2
            c.release()
        else:
            print "Inside else..."
            isLane2Overridden = False

lane2Thread = Thread(target=monitorLane2)
lane2Thread.start()

def monitorLane3():
    global S3,LANE_3,currentLane,isLane3Overridden,c
    print "Current Lane: LANE",currentLane
    print "Inside overrideLane()"
    while(True):
        if(S3.get_values(1)[0]['value']==1):
            print "Lane Overriden: 3"
            isLane3Overridden = True
            c.acquire()
            currentLane = LANE_3
            c.release()
        else:
            print "Inside else..."
            isLane3Overridden = False

lane3Thread = Thread(target=monitorLane3)
lane3Thread.start()

def monitorLane4():
    global S4,LANE_4,currentLane,isLane4Overridden,c
    print "Current Lane: LANE",currentLane
    print "Inside overrideLane()"
    while(True):
        if(S4.get_values(1)[0]['value']==1):
            print "Lane Overriden: 4"
            isLane4Overridden = True
            c.acquire()
            currentLane = LANE_4
            c.release()
        else:
            print "Inside else..."
            isLane4Overridden = False

lane4Thread = Thread(target=monitorLane4)
lane4Thread.start()

def isLaneOveridden():
    return (isLane1Overridden or isLane2Overridden or isLane3Overridden or isLane4Overridden)

'''Initialisation or RESET function to bring the model/prototype
to starting/beginning state
Return time may depend on the latency of the internet speed'''

def init():
    global currentLane,prevLane,LANE_1,IN_1_1,IN_1_2,LANE_4
    c.acquire()
    currentLane = LANE_1
    prevLane = LANE_4
    isResetSwitchPressed = False
    isToggleSwitchPressed = False
    isLane1Overridden = False
    isLane2Overridden = False
    isLane3Overridden = False
    isLane4Overridden = False
    c.release()
    resetSignals()
    resetMotors()
    print '"SMART MODE"'

#Function to circularly shift the current lane

def shiftLane(isNormalMode):
    print "Inside shiftLane()"
    global currentLane,LANE_1,LANE_2,LANE_3,LANE_4
    print "Current Lane: LANE",currentLane
    if(isNormalMode or (not isLaneOveridden())):
        if(currentLane==LANE_1):
            currentLane = LANE_2
        elif(currentLane==LANE_2):
            currentLane = LANE_3
        elif(currentLane==LANE_3):
            currentLane = LANE_4
        else:
            currentLane = LANE_1

'''Custom delay function to catch switch interrupts
produces an approx. delay of given time in sec.
Function assumes system counts a constant value of
COUNT_PER_SEC in one sec
Return True/False depending upon the presence/ absence of
any switch interrupts during delay respectively'''

def customDelay(tt):
    global COUNT_PER_SEC,isResetSwitchPressed,isToggleSwitchPressed
    count = 0
    while(count<10*tt): # Empirical Estimate (Clarification Needed)
        for i in range(COUNT_PER_SEC):
            if(checkIfSwitchPressed() or isLaneOveridden()):
                return True
        count = count+1
    return False

#Function for NORMAL mode

def normalMode():
    print '"NORMAL MODE"'
    while(True):
        global DEFAULT_TIME,currentLane,T,prevLane
        syncTeeth()
        goLane(currentLane)
        if(customDelay(DEFAULT_TIME) and (not isLaneOveridden())):
            return
        c.acquire()
        prevLane = currentLane
        shiftLane(True)
        c.release()

#Start of execution & Main loop

print "Starting program..."

def main():
    init()

    while(True):
        print "Current Lane: LANE",currentLane
        traffic = getTraffic(currentLane)
        print "Delta:",traffic
        t = greenTime(traffic)
        if(prevLane!=currentLane):
            syncTeeth()
        print "Current Lane: LANE",currentLane
        goLane(currentLane)
        print "Current Lane: LANE",currentLane
        print "GREEN SIGNAL: LANE",currentLane,"|","Time:",t
        customDelay(t)
        c.acquire()
        prevLane = currentLane
        shiftLane(False)
        c.release()
        print "Current Lane: LANE",currentLane
        if(isResetSwitchPressed):
            print "RESET switch pressed!"
            print "Resetting state of model to initial values..."
            init()
            isResetSwitchPressed = False
        elif(isToggleSwitchPressed):
            print "Switching to NORMAL mode..."
            normalMode()
            isToggleSwitchPressed = False
            print "Switching to SMART mode..."
            print '"SMART MODE"'

mainThread = Thread(target=main)
mainThread.start()