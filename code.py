import time
import usb_hid
from adafruit_hid.keycode import Keycode
from adafruit_hid.consumer_control import ConsumerControl
from adafruit_hid.consumer_control_code import ConsumerControlCode
from adafruit_hid.keyboard import Keyboard
import board
import digitalio
import sys

OS = 'win'

INITIAL_DELAY = 500 * 1_000_000
REPEAT_DELAY = 33 * 1_000_000

keyboard = Keyboard(usb_hid.devices)
cc = ConsumerControl(usb_hid.devices)

control_key = Keycode.COMMAND if OS == 'mac' else Keycode.CONTROL

class Button:
    def __init__(self, pin, device, codes):
        self.io = digitalio.DigitalInOut(pin)
        self.io.direction = digitalio.Direction.INPUT
        self.io.pull = digitalio.Pull.DOWN

        self.device = device
        self.codes = codes

        self.was_down = False
        self.next_fire = 0

    def update(self, now):
        down = self.io.value
        if down and not self.was_down:
            self.press()
            self.next_fire = now + INITIAL_DELAY
        elif down and now >= self.next_fire:
            self.press()
            self.next_fire = now + REPEAT_DELAY
        self.was_down = down

    def press(self):
        try:
            self.device.send(*self.codes)
        except OSError:
            pass

buttons = [
    Button(board.GP2, keyboard, [control_key, Keycode.C]),
    Button(board.GP3, keyboard, [control_key, Keycode.V]),
    Button(board.GP4, keyboard, [Keycode.THREE]),

    Button(board.GP6, cc, [ConsumerControlCode.SCAN_PREVIOUS_TRACK]),
    Button(board.GP7, cc, [ConsumerControlCode.PLAY_PAUSE]),
    Button(board.GP8, cc, [ConsumerControlCode.SCAN_NEXT_TRACK]),

    Button(board.GP10, cc, [ConsumerControlCode.MUTE]),
    Button(board.GP11, cc, [ConsumerControlCode.VOLUME_DECREMENT]),
    Button(board.GP12, cc, [ConsumerControlCode.VOLUME_INCREMENT])
]

while True:
    now = time.monotonic_ns()
    for button in buttons:
        button.update(now)
    time.sleep(REPEAT_DELAY / 1_000_000_000)
