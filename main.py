from machine import Pin, I2C, ADC, PWM 
import ssd1306
import utime
import random
import math
import json

with open("scores.json", "r") as f:
    savedScores = json.load(f)

i2c = I2C(0, sda=Pin(4), scl=Pin(5))

# 2. Initialize the OLED display (Width, Height, I2C Object)
oled_width = 128
oled_height = 64
oled = ssd1306.SSD1306_I2C(oled_width, oled_height, i2c, addr=0x3c)


oledToggle = True

showBall = False
ballY = 0
ballX = 0

score = 0

box_width = 30

led = Pin(7,Pin.OUT)
button = Pin(11, Pin.IN, Pin.PULL_UP)
pot = ADC(26)
buzzer = PWM(20)

def playtone(frequency):
    buzzer.duty_u16(6000)
    buzzer.freq(frequency)
    
def levelup_sound():
    playtone(440)
    utime.sleep(0.05)
    playtone(525)
    utime.sleep(0.05)
    playtone(587)

def lose_sound():
    playtone(440)
    utime.sleep(0.05)
    playtone(392)
    utime.sleep(0.05)
    playtone(350)

def reset_sound():
    gliss_note = 12
    while gliss_note >= 0:
        gliss_freq = int(440 * (2 ** (gliss_note / 12)))
        playtone(gliss_freq)
        utime.sleep(0.05)
        gliss_note -= 1
    buzzer.duty_u16(0)
    return

def save_score_object():
    with open("scores.json","w") as f:
        json.dump(savedScores, f)

def get_and_save_high_score(scoreToSave):
    print(str(scoreToSave))
    print(str(savedScores))
    print("yes")
    if scoreToSave > savedScores["highScore"]:
        savedScores["highScore"] = scoreToSave
        save_score_object()
    return savedScores["highScore"]


resetCount = 0
while True:
    #led.toggle()
    oled.fill(0)
    
    #print(button.value())
    
    oled.text(str(score),0,0,1)
    
    oled.text(str(get_and_save_high_score(score)),60,0,1)
    
    
    ballSpeed = min(math.ceil(max(score,1) / 5), 3)
    
    if score > 10:
        box_width = max(30 - (math.ceil((score - 15)/5) * 3), 15)
    
    if box_width == 15:
        ballSpeed = random.randint(1,3)
    
    knobVal = pot.read_u16()
    paddleX = int(knobVal / 65535 * (oled_width - box_width))
    oled.fill_rect(paddleX, 55, box_width, 5, 1)
    #invert if not using pull up resistor
    if button.value() == 0 and showBall == False and resetCount == 0:
        utime.sleep(0.3)
        #invert if not using pull up resistor
        if button.value() == 1:
            showBall = True
            ballY = 0
            ballX = random.randint(0,123)
        else:
            resetCount += 1
    #invert if not using pull up resistor    
    if button.value() == 0 and resetCount > 0:
        resetCount += 1
        utime.sleep(0.3)
        
    if resetCount == 3:
        oled.text("Resetting...", 24, 30, 1)
        oled.show()
        reset_sound()
        utime.sleep(1)
        score = 0
        box_width = 30
        resetCount = 0
    
    if showBall:
        ballY += ballSpeed
        oled.fill_rect(ballX, ballY, 5, 5, 1)
        if ballY >= 50:
            if ballX >= (paddleX - 5) and ballX <= (paddleX + box_width):
                if (score) % 5 == 0 and score != 0:
                    levelup_sound()
                else:
                    playtone(440)
                score += 1
                ballY = 0
                ballX = random.randint(0,123)
                utime.sleep(0.2)
                buzzer.duty_u16(0)
            else:
                lose_sound()
                score -= 1
                showBall = False
                utime.sleep(0.2)
                buzzer.duty_u16(0)
    else:
        oled.text("⏸",120,0,1)
    
    oled.show()