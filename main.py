import time
import neopixel
import machine
from machine import Pin, SoftSPI, PWM
import ssd1306
import framebuf
import math
from random import randint
import music

machine.freq(125_000_000)  # set the CPU and UART frequency to 125 MHz

sound_pwm = PWM(Pin(6), freq=262, duty_u16=0)
sound_volume = 30_000   # 100 is low, 10.000 normal, 32.000 max

LED_BRIGHTNESS = 0.2  # between 0 and 1

pixel = neopixel.NeoPixel(machine.Pin(16), 1)
button_left = Pin(7, Pin.IN, Pin.PULL_UP)
button_right = Pin(8, Pin.IN, Pin.PULL_UP)
button_last_read = (button_left.value(), button_right.value())
button_left_pressed_event = False
button_right_pressed_event = False
button_last_changed_ms = time.ticks_ms()

lcd_spi = SoftSPI(baudrate=500000, polarity=1, phase=0, sck=Pin(29), mosi=Pin(28), miso=Pin(12))
lcd_dc = Pin(26)   # data/command
lcd_rst = Pin(27)  # reset
lcd_cs = Pin(15)  # chip select, some modules do not have a pin for this

display = ssd1306.SSD1306_SPI(128, 64, lcd_spi, lcd_dc, lcd_rst, lcd_cs)
display.poweron() 
display.contrast(100)


    
TRANSPARENT_PALETTE = framebuf.FrameBuffer(bytearray(8), 4, 1, framebuf.MONO_VLSB)
TRANSPARENT_PALETTE.pixel(0, 0, 0)
TRANSPARENT_PALETTE.pixel(1, 0, 1)
TRANSPARENT_PALETTE.pixel(2, 0, 0)
TRANSPARENT_PALETTE.pixel(3, 0, 0)
TRANSPARENT_COLOR = 2

GRAPHICS_FB = 0
GRAPHICS_WIDTH = 1
GRAPHICS_HEIGHT = 2

   

def check_buttons():
    global button_last_changed_ms
    global button_last_read
    global button_left_pressed_event, button_right_pressed_event
    button_current_read = (button_left.value(), button_right.value())
    #print(button_current_read)
    time_since_changed = time.ticks_ms() - button_last_changed_ms
    if (button_last_read != button_current_read and time_since_changed > 20) or time_since_changed > 80:  
        if button_left.value() == 0 and button_left_pressed_event == False:
            # left button just pressed
            button_left_pressed_event = True
            #print("left press event")
        if button_right.value() == 0 and button_right_pressed_event == False:
            # right button just pressed
            button_right_pressed_event = True
            #print("right press event")
            
        button_last_read = button_current_read
        button_last_changed_ms = time.ticks_ms()
    music.play_all_musics_in_background()
    

def color_led(r, g, b):
    pixel[0] = (int(r*LED_BRIGHTNESS), int(g*LED_BRIGHTNESS), int(b*LED_BRIGHTNESS))
    pixel.write()

def loop_colors_until_button_pressed():
    global button_left_pressed_event, button_right_pressed_event
    phase = 1
    sleep_time_ms = 5
    r = 255
    g = 0
    b = 0
    color_led(r, g, b)
    while True:
        check_buttons()
        if button_left_pressed_event or button_right_pressed_event:
            button_left_pressed_event = False
            button_right_pressed_event = False
            color_led(0, 0, 0)
            return
        if phase == 1:
            r -= 1
            g += 1
            if r==0:
                phase = 2
        elif phase == 2:
            g -= 1
            b += 1
            if g==0:
                phase = 3
        else:
            b -= 1
            r += 1
            if b==0:
                phase = 1
            
        color_led(r, g, b)
        time.sleep_ms(sleep_time_ms)



"""
paints a framebuffer based on a text file
if the text file contains transparent color, then
the framebuffer will have 4 colors (0 black, 1 white, 2 transparent)
"""
def load_graphics(filename):
        print(f"loading texture:{filename}")
        width = 0
        height = 0
        color_data = []
        with open(filename, "rt") as f:
            first_line = True
            for line in f:
                if first_line:
                    data = line.strip().split()
                    width = int(data[0])
                    height = int(data[1])
                else:
                    color_data.append(line.strip())
                first_line = False
                music.play_all_musics_in_background()
        buffer_width = math.ceil(width / 4) * 4
        buffer = bytearray(math.ceil(buffer_width * height / 4))
        format = framebuf.GS2_HMSB
        fb = framebuf.FrameBuffer(buffer, buffer_width, height, format)
        for y in range(height):
            for x in range(width):
                if color_data[y][x] == '1' :
                    c = 1
                elif color_data[y][x] == '0':
                    c = 0
                else:
                    c = TRANSPARENT_COLOR
                fb.pixel(x, y, c)
            for x in range(width, buffer_width):
                fb.pixel(x, y, TRANSPARENT_COLOR)
        print(f"texture loaded: {filename} (w:{width}, h:{height}, buffer_width:{buffer_width})")
        return (fb, width, height)
                        

def init_graphics():
    graphics = {}

    graphics["csillagok"] = load_graphics("sky.txt")
    graphics["heart_full"] = load_graphics("heart.txt")
    graphics["heart_empty"] = load_graphics("heart_empty.txt")
    graphics["hills"] = load_graphics("hills.txt")
    graphics["sleigh"] = load_graphics("sleigh.txt")
    graphics["roof1"] = load_graphics("roof1.txt")
    graphics["roof2"] = load_graphics("roof2.txt")
    graphics["roof3"] = load_graphics("roof3.txt")
    graphics["roof4"] = load_graphics("roof4.txt")
    graphics["gift1"] = load_graphics("gift1.txt")
    graphics["gift2"] = load_graphics("gift2.txt")
    graphics["gift3"] = load_graphics("gift3.txt")
    graphics["explosion"] = load_graphics("explosion.txt")
    return graphics

def new_random_hause(hauses, *graphics):
    max_x = 0
    for g, x, y in hauses:
        max_x = max(max_x, x+g[GRAPHICS_WIDTH])
    x = max_x + randint(-5, 5)
    idx = randint(0, len(graphics)-1)
    hause_graphics = graphics[idx]
    #print(idx, hause_graphics[GRAPHICS_HEIGHT])
    y = 64 - hause_graphics[GRAPHICS_HEIGHT] + randint(0, 5)
    return [hause_graphics, x, y]

def new_random_gift(hauses, *graphics):
    gift_x = 128 + randint(-5, 8)
    gift = graphics[randint(0, len(graphics)-1)]
    gift_w = gift[GRAPHICS_WIDTH]
    min_y = 64
    for g, hause_x, hause_y in hauses:
        hause_w = g[GRAPHICS_WIDTH]
        if gift_x <= hause_x + hause_w and gift_x + gift_w >= hause_x:
            min_y = min(min_y, hause_y)
    top = 0
    if min_y > 30:
        top = 20
    gift_y = randint(top, min_y - 3)
    return [gift, gift_x, gift_y]

def collision(g1, x1, y1, g2, x2, y2, delta):
    w1 = g1[GRAPHICS_WIDTH]
    h1 = g1[GRAPHICS_HEIGHT]
    fb1 = g1[GRAPHICS_FB]
    w2 = g2[GRAPHICS_WIDTH]
    h2 = g2[GRAPHICS_HEIGHT]
    fb2 = g2[GRAPHICS_FB]
    if x1 + w1 <= x2 or x1 >= x2 + w2 or y1 + h1 <= y2 or y1 >= y2 + h2:
        return False
    
    # first "delta" rows
    for y in range(max(y1, y2), min(y1+delta, y2+h2)):
        for x in range(max(x1, x2), min(x1+w1, x2+w2)):
            if fb1.pixel(x-x1, y-y1) != TRANSPARENT_COLOR and fb2.pixel(x-x2, y-y2) != TRANSPARENT_COLOR:
                print(f"collision in top rows, pixel x:{x}, y:{y}")
                print(f"object 1: x:{x1}, y:{y1}, w:{w1}, h:{h1}, color:{fb1.pixel(x-x1, y-y1)}")
                print(f"object 2: x:{x2}, y:{y2}, w:{w2}, h:{h2}, color:{fb2.pixel(x-x2, y-y2)}")
                return True
    
    music.play_all_musics_in_background()
    
    # last "delta" rows
    for y in range(max(y1+h1-delta, y2), min(y1+h1, y2+h2)):
        for x in range(max(x1, x2), min(x1+w1, x2+w2)):
            if fb1.pixel(x-x1, y-y1) != TRANSPARENT_COLOR and fb2.pixel(x-x2, y-y2) != TRANSPARENT_COLOR:
                print(f"collision in bottom rows, pixel x:{x}, y:{y}")
                print(f"object 1: x:{x1}, y:{y1}, w:{w1}, h:{h1}, color:{fb1.pixel(x-x1, y-y1)}")
                print(f"object 2: x:{x2}, y:{y2}, w:{w2}, h:{h2}, color:{fb2.pixel(x-x2, y-y2)}")
                return True
    
    music.play_all_musics_in_background()
    
    # right "delta" columns
    for y in range(max(y1+delta, y2), min(y1+h1-delta, y2+h2)):
        for x in range(max(x1+w1-delta, x2), min(x1+w1, x2+w2)):
            if fb1.pixel(x-x1, y-y1) != TRANSPARENT_COLOR and fb2.pixel(x-x2, y-y2) != TRANSPARENT_COLOR:
                print(f"collision in right columns, pixel x:{x}, y:{y}")
                print(f"object 1: x:{x1}, y:{y1}, w:{w1}, h:{h1}, color:{fb1.pixel(x-x1, y-y1)}")
                print(f"object 2: x:{x2}, y:{y2}, w:{w2}, h:{h2}, color:{fb2.pixel(x-x2, y-y2)}")
                return True
    
    music.play_all_musics_in_background()
    
    # left "delta" columns: object2 can not arrive from the left side of object1
    
    return False
        

def play_game(graphics):
    global button_left_pressed_event, button_right_pressed_event
    music.restart_with_new_song()
    szan_x = 15
    szan_y = 8
    
    hauses = []
    delta = 3
    for i in range(6):
        music.play_all_musics_in_background()
        hauses.append(new_random_hause(hauses, graphics["roof1"], graphics["roof2"], graphics["roof3"], graphics["roof4"]))
    gift = new_random_gift(hauses, graphics["gift1"], graphics["gift2"], graphics["gift3"])
    score = 3
    while True:
        display.blit(graphics["sky"][GRAPHICS_FB], 0, 0)
        viewpoint_delta = (szan_y - 20) // 16
        domb_y = 25 - viewpoint_delta
        display.blit(graphics["hills"][GRAPHICS_FB], 0, domb_y, TRANSPARENT_COLOR)
        display.blit(graphics["sleigh"][GRAPHICS_FB], szan_x, szan_y, TRANSPARENT_COLOR)
        music.play_all_musics_in_background()
        score_x = 95
        for i in range(3):
            if score > i:
                display.blit(graphics["heart_full"][GRAPHICS_FB], score_x, 0, TRANSPARENT_COLOR)
            else:
                display.blit(graphics["heart_empty"][GRAPHICS_FB], score_x, 0, TRANSPARENT_COLOR)
            score_x += graphics["heart_full"][GRAPHICS_WIDTH]
        
        gift_graphics, gift_x, gift_y = gift
        display.blit(gift_graphics[GRAPHICS_FB], gift_x, gift_y, TRANSPARENT_COLOR)
        for house_graphics, x, y in hauses:
            display.blit(house_graphics[GRAPHICS_FB], x, y, TRANSPARENT_COLOR)
        
        music.play_all_musics_in_background()
        display.show()
        
        time.sleep_ms(30)

        # detecting collisions:
        for hause in hauses:
            if collision(graphics["sleigh"], szan_x, szan_y, hause[0], hause[1], hause[2], delta):
                display.blit(graphics["explosion"][GRAPHICS_FB], szan_x+7, szan_y-2, TRANSPARENT_COLOR)
                display.show()
                music.pause_music()
                time.sleep(0.7)
                return
        if collision(graphics["szan"], szan_x, szan_y, gift[0], gift[1], gift[2], delta):
            score = min(3, score + 1)
            gift = new_random_gift(hauses, graphics["gift1"], graphics["gift2"], graphics["gift3"])
        
        check_buttons()
        if button_left_pressed_event:
            szan_y += delta
            button_left_pressed_event = False
        if button_right_pressed_event:
            szan_y = max(-8, szan_y-delta)
            button_right_pressed_event = False
            
        for i in range(6):
            hauses[i][1] -= delta   # move the hauses to the left
            if hauses[i][1] + hauses[i][0][GRAPHICS_WIDTH] < 0:
                hauses[i] = new_random_hause(hauses, graphics["roof1"], graphics["roof2"], graphics["roof3"], graphics["roof4"])
        gift[1] -= delta
        if gift[1] + gift[0][GRAPHICS_WIDTH] < 0:
            gift = new_random_gift(hauses, graphics["gift1"], graphics["gift2"], graphics["gift3"])
            score -= 1
            if score <= 0:
                return

    

try:
    music.play_all_musics_in_background()
    color_led(255, 255, 0)
    intro = load_graphics("santa.txt")[0]  
    display.blit(intro, 60, 0, TRANSPARENT_COLOR, TRANSPARENT_PALETTE)
    display.show()
    graphics = init_graphics()
    while True:
        display.text("Press", 5, 30, 1)
        display.text(" a key!", 5, 40, 1)
        display.show()
        loop_colors_until_button_pressed()
        play_game(graphics)
        
        # game over
        music.pause_music()
        display.fill(0)
        display.text("Game Over :(", 25, 30, 1)
        display.show()
        time.sleep(2)
        music.restart_with_new_song()
        music.play_all_musics_in_background()
        
        display.fill(0)
        display.blit(intro, 60, 0, TRANSPARENT_COLOR, TRANSPARENT_PALETTE)

    
        
except KeyboardInterrupt: 
    color_led(0, 0, 0)
    display.fill(0)
    display.show()

except Exception as x:
    error_string = f"{type(x).__name__}:{x.args}"
    display.fill(0)
    display.text(error_string, 25, 0, 1)
    display.show()
    color_led(255, 0, 0)
    raise x
