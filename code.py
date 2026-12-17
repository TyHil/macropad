import time
import usb_hid
from adafruit_hid.keycode import Keycode
from adafruit_hid.consumer_control import ConsumerControl
from adafruit_hid.consumer_control_code import ConsumerControlCode
from adafruit_hid.keyboard import Keyboard
import board
import digitalio
import sys

OS = 'mac'

INITIAL_DELAY = 500 * 1_000_000 # ns
REPEAT_DELAY = 33 * 1_000_000 # ns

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

PASTE_DELAY = 0.5 # s

class Snippet(Button):
    def update(self, now):
        down = self.io.value
        # no hold-to-repeat
        if down and not self.was_down:
            self.press()
        self.was_down = down

    def press(self):
        try:
            self.device.send(*self.codes)
            time.sleep(PASTE_DELAY)
            self.device.send(control_key, Keycode.V)
        except OSError:
            pass

buttons = [
    Snippet(board.GP4, keyboard, [Keycode.CONTROL, Keycode.OPTION, control_key, Keycode.A]),
    Snippet(board.GP8, keyboard, [Keycode.CONTROL, Keycode.OPTION, control_key, Keycode.C]),
    Button(board.GP12, keyboard, [Keycode.D]),

    Snippet(board.GP3, keyboard, [Keycode.CONTROL, Keycode.OPTION, control_key, Keycode.E]),
    Snippet(board.GP7, keyboard, [Keycode.CONTROL, Keycode.OPTION, control_key, Keycode.F]),
    Button(board.GP11, keyboard, [Keycode.A]),

    Button(board.GP2, keyboard, [Keycode.Z]),
    Button(board.GP6, keyboard, [Keycode.A]),
    Button(board.GP10, keyboard, [Keycode.FORWARD_SLASH])
]

while True:
    now = time.monotonic_ns()
    for button in buttons:
        button.update(now)
    time.sleep(REPEAT_DELAY / 1_000_000_000)
