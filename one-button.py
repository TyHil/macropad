import time
import usb_hid
from adafruit_hid.keyboard_layout_us import KeyboardLayoutUS
from adafruit_hid.keyboard import Keyboard
import board
import digitalio
import os
import random

REPEAT_DELAY = 33 * 1_000_000 # ns

keyboard = Keyboard(usb_hid.devices)
layout = KeyboardLayoutUS(keyboard)

button = digitalio.DigitalInOut(board.GP2)
button.direction = digitalio.Direction.INPUT
button.pull = digitalio.Pull.DOWN

file = None
file_lines = None

def open_random_file():
    global file, file_lines
    if file:
        file.close()
    file = open("texts\\" + random.choice(os.listdir("texts")))
    file_lines = file.readlines()

open_random_file()

while True:
    if button.value:
        for line in file_lines:
            layout.write(line.strip() + " ")
            if button.value:
                while button.value:
                    time.sleep(REPEAT_DELAY / 1_000_000_000)
                break
        open_random_file()
    time.sleep(REPEAT_DELAY / 1_000_000_000)
