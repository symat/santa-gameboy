# RP2040 Christmas Project
Small gameboy project before Christmas break, based on the microcontroller RP2040 (using the cheap RP2040-Zero board).

![Santa is a maker](docs/santa.jpg)

The following micropython demonstration project is:
- playing christmas tunes on a piezzo buzzer
- handling a small two-colors OLED screen (with SSD1306 controller, 128x64)
- usgin the RGB LED included on the RP2040-Zero board 
- controlling the game with two push buttons

Please see the [mycropython](https://micropython.org/)-based source code in the [main.py](main.py) and in the other python files in the git repo. The txt files contain the bitmap info (these also need to be uploaded to the board along with the .py files, as the python code is reading them on startup). 

I used micropython v1.26, which can be [downloaded from the official site](https://micropython.org/download/RPI_PICO/), but I also added the [UF2 bootloader](micropython_RPI_PICO-20250809-v1.26.0.uf2) to this git repo.

The sematics (also shown below) can be found in [schema.jpg](docs/schema.jpg). Also feel free to use in the classroom a short presentation available in Hungarian ([mikulás-gameboy.pptx](docs/mikulas-gameboy.pptx)) or in English ([santa-gameboy.pptx](docs/santa-gameboy.pptx)).



## Schema
![Schematics](docs/schema.jpg)


## License
Feel free to use it, Merry Christmas! ;)

(in more official terms: BSD-3)
