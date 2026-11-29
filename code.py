import time
import usb_hid
from adafruit_hid.keycode import Keycode
from adafruit_hid.consumer_control import ConsumerControl
from adafruit_hid.consumer_control_code import ConsumerControlCode
from adafruit_hid.keyboard import Keyboard
import board
import digitalio

pins = [
    board.GP2,  board.GP3,  board.GP4,
    board.GP6,  board.GP7,  board.GP8,
    board.GP10, board.GP11, board.GP12
    ]

btns = []
for pin in pins:
    btns.append(digitalio.DigitalInOut(pin))
    btns[-1].direction = digitalio.Direction.INPUT
    btns[-1].pull = digitalio.Pull.DOWN

keyboard = Keyboard(usb_hid.devices)
cc = ConsumerControl(usb_hid.devices)

codes = [
    [Keycode.CONTROL, Keycode.C], [Keycode.CONTROL, Keycode.V], Keycode.THREE,
    ConsumerControlCode.SCAN_PREVIOUS_TRACK, ConsumerControlCode.PLAY_PAUSE, ConsumerControlCode.SCAN_NEXT_TRACK,
    ConsumerControlCode.MUTE, ConsumerControlCode.VOLUME_DECREMENT, ConsumerControlCode.VOLUME_INCREMENT
    ]
keyboardCC = [
    keyboard, keyboard, keyboard,
    cc, cc, cc,
    cc, cc, cc
    ]
volumeTimes = [0, 0]

while True:
    for i, btn in enumerate(btns):
        if btn.value:
            if isinstance(codes[i], list):
                keyboardCC[i].send(*codes[i])
            else:
                if i==7 or i==8: #double click on volume increments total 10 times
                    if time.monotonic() - volumeTimes[i-7] <= 0.2:
                        for j in range(3):
                            keyboardCC[i].send(codes[i])
                    volumeTimes[i-7] = time.monotonic()
                keyboardCC[i].send(codes[i])
            time.sleep(0.1)
    #time.sleep(0.1)
