#main.py
from machine import Pin, PWM, SoftI2C
from machine_i2c_lcd import I2cLcd
from time import sleep
import random

#Buttons & Buzzer
red_b = Pin(34, Pin.IN)
yel_b = Pin(35, Pin.IN)
gre_b = Pin(32, Pin.IN)
blu_b = Pin(25, Pin.IN)
buzzer = PWM(33, Pin.OUT)
buzzer.duty(0)

#LEDs
red_l = Pin(16, Pin.OUT)
yel_l = Pin(17, Pin.OUT)
gre_l = Pin(18, Pin.OUT)
blu_l = Pin(23, Pin.OUT)

#LCD
I2C_ADDR = 0x27
I2C_NUM_ROWS = 2
I2C_NUM_COLS = 16

i2c = SoftI2C(sda=Pin(21), scl=Pin(22), freq=800000)
lcd = I2cLcd(i2c, I2C_ADDR, I2C_NUM_ROWS, I2C_NUM_COLS)

#Variables
pin_liste = [blu_l, red_l, yel_l, gre_l]
gamestatus = False
score = 0

#If no game is currently in progress, the board is in ‘idle’ mode.
def idle_mode():
        red_l.value(red_b.value())
        yel_l.value(yel_b.value())
        gre_l.value(gre_b.value())
        blu_l.value(blu_b.value())

#Message from right to left
def scroll_message(message, delay=0.4):
    message = " " * I2C_NUM_COLS + message + " "
    for i in range(len(message) - I2C_NUM_COLS + 1):
        lcd.move_to(0, 0)
        lcd.putstr(message[i:i + I2C_NUM_COLS])
        sleep(delay)

#A specific color code signals that the game is about to begin.
def gamestart():
    for i in range(3):
        blu_l.value(0)
        red_l.value(0)
        yel_l.value(0)
        gre_l.value(0)
        sleep(0.5)
        tone(1000, 0.5)
        blu_l.value(1)
        red_l.value(1)
        yel_l.value(1)
        gre_l.value(1)
        sleep(0.5)
        blu_l.value(0)
        red_l.value(0)
        yel_l.value(0)
        gre_l.value(0)
        
        if i == 2:
            lcd.putstr("The Game Begins.. Good Luck!")
            sleep(2)
            lcd.clear()
            
def tone(freq=800, duration=0.25):
    buzzer.freq(freq)
    buzzer.duty(512)
    sleep(duration)
    buzzer.duty(0)

#Determines the length of the sequence based on the player's score.
def seq_len(score):
    global length
    length = (3, 4, 5, 6, 7, 8)
    global tresholds
    tresholds = (10, 25, 50, 75, 100, 125)
    
    for i, t in enumerate(tresholds):
        if score<t:
            return length[i]
    return length[-1]
    
#A random sequence is generated.
def rdm_sequence(score, pause=0.5):
    global rdm_list
    rdm_list = []
    
    for i in range(seq_len(score)):
        sleep(pause)
        rdm_led = random.choice(pin_liste)
        rdm_led.value(1)
        sleep(pause)
        rdm_led.value(0)
        rdm_list.append(rdm_led)
    
#The randomly generated sequence is compared to the sequence entered by the player.    
def check_input(score):
    global user_input
    user_input = []
    rounds = 0
    
    while True:
        b_state = blu_b.value()
        r_state = red_b.value() 
        y_state = yel_b.value()
        g_state = gre_b.value()
        last_state = 0
        
        if rounds < seq_len(score):
            if b_state == 1 and last_state == 0:
                    blu_l.value(blu_b.value())
                    sleep(0.3)
                    blu_l.off()
                    print("Blue Button Has Been pressed!")
                    sleep(0.4)
                    user_input.append(blu_l)
                    last_state = r_state
                    rounds += 1
                    
            if r_state == 1 and last_state == 0:
                    red_l.value(red_b.value())
                    sleep(0.3)
                    red_l.off()
                    print("Red Button Has Been pressed!")
                    sleep(0.4)
                    user_input.append(red_l)
                    last_state = r_state
                    rounds += 1
                    
            elif y_state == 1 and last_state == 0:
                    yel_l.value(yel_b.value())
                    sleep(0.3)
                    yel_l.off()
                    print("Yellow Button Has Been pressed!")
                    sleep(0.4)
                    user_input.append(yel_l)
                    last_state = y_state
                    rounds += 1
                    
            elif g_state == 1 and last_state == 0:
                    gre_l.value(gre_b.value())
                    sleep(0.3)
                    gre_l.off()
                    print("Green Button Has Been pressed!")
                    sleep(0.4)
                    user_input.append(gre_l)
                    last_state = g_state
                    rounds += 1
        else:
            correct = 0
            
            for i in range(len(user_input)):
                if rdm_list[i] == user_input[i]:
                    tone(800, 0.25)
                    correct += 1
                
                else:
                    tone(200, 1)
                    sleep(2)
                    lcd.putstr(f"Game Over! Your Score: {score}")
                    return False, score

            if correct == len(user_input):
                score += len(user_input)
                rounds = 0
                print("Next Round starts in.. 3.. 2.. 1..")
                sleep(3)
#                 lcd.putstr("3")
#                 sleep(1)
#                 lcd.putstr("2")
#                 sleep(1)
#                 lcd.putstr("1")
#                 sleep(1)
                return True, score


#Main Loop       
while True:

    if blu_b.value() and gre_b.value():
        gamestatus = True
        gamestart()
        
        while gamestatus:
            rdm_sequence(score)
            print("Waiting For Input")
            gamestatus, score = check_input(score)
            
    else:
        idle_mode()

