from machine import Pin, Timer
from time import sleep, sleep_ms, ticks_diff, ticks_ms
import sys
import os

button = Pin(9,Pin.IN, Pin.PULL_DOWN)

def button_test():
    prog_ref = ticks_ms() #this gives an abitrary figure for the start of the program. Something that can be used as a datum for future timing events
    print(f"Program ref = {prog_ref}")
    fall_stamp = prog_ref-prog_ref #initialises the fall stamp at the beginning of the program, so the single conditional works even when there's been no change in signal so far
    rise_stamp = prog_ref-prog_ref
    delay = 20 #delay to make sure no short spikes are being counted
    
    def falling_cond(pin):
        button.irq(trigger=button.IRQ_RISING | button.IRQ_FALLING, handler=button_signal) #this is purely in here to toggle the irq back to being triggered on rising & falling edges
        nonlocal fall_stamp #gives me read and write access within this function
        #nonlocal fall_flag #indicates whether the falling condition has been met, and whether the main handler can continue
        #do not need to declare a nonlocal rise stamp because I am only reading it
        fall_stamp = ticks_ms() - prog_ref
        fall = lambda: ticks_diff(fall_stamp, rise_stamp) #looks at the tdelta between the fallstamp and the most recent timestamp
        if fall() > delay:
            print("TRUE FALL")
        else:
            print("false fall")
            #now you can set the condition for the true fall of the flag

    def button_signal(pin) -> None: #This function should handle the signal rises on the button press, it's fine to just get a print statement that says 'up' or down because this can be replaced by the actual command later on
        button.irq(trigger=button.IRQ_FALLING, handler = falling_cond)
        nonlocal fall_stamp #assures the variable changes can propagate up to the parent function button_test()
        nonlocal rise_stamp
        if button.value() == 1:
            rise_stamp = ticks_ms() - prog_ref
            rise = lambda: ticks_diff(rise_stamp, fall_stamp)
            if rise() > delay:
                print("TRUE RISE")
                return None #TRUE RISE
            else:
                print("false rise")
        else:
            fall_stamp = ticks_ms() - prog_ref
            fall = lambda: ticks_diff(fall_stamp, rise_stamp)
            if fall() > delay:
                print("TRUE FALL")
            else:
                print("false fall")
        
    button.irq(trigger=button.IRQ_RISING | button.IRQ_FALLING, handler=button_signal)
    counter = 0
    while True:
        _prog_timer = ticks_diff(ticks_ms(), prog_ref) #updates the program timer in the loop
        if ticks_diff(ticks_ms(), prog_ref) > counter:
            print(f"Waiting for button press, program timer is {round(_prog_timer/1000)}s")
            counter += 1000
def main():
    try:
        button_test()
    except KeyboardInterrupt:
        sys.exit()

