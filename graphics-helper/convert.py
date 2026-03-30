# convert a Gimp-exported black&white RGBA file (using macro-type export) to a txt
# the txt format:
# - first line: width height
# - next "height" number of lines: 
#    - each line is "width" number of characters
#    - each character is "1" (white), "0" (black), "x" (transparent)


import os

for filename in os.listdir():
    if not filename.endswith(".c"):
        continue
    width = 0
    height = 0
    input_data = []
    with open(filename, "rt") as f:
        for line in f:
            if line.startswith("#define GIMP_IMAGE_WIDTH"):
                width = int((line.strip().split())[2][1:-1])
            if line.startswith("#define GIMP_IMAGE_HEIGHT"):
                height = int((line.strip().split())[2][1:-1])
            if line.startswith("#define GIMP_IMAGE_BYTES_PER_PIXEL"):
                if int((line.strip().split())[2][1:-1]) != 4:
                    print(f"error while processing {filename}, GIMP_IMAGE_PIXEL_DATA must set to 4 (RGBA)")
                    continue
            if line.startswith("(\"\\") or line.startswith(" \"\\"):
                line = line[3:].strip()[:-1]
                if line.endswith(")"):
                    line = line[:-2]
                line = line.replace("\\", " ").split()
                input_data.extend(line)
        if len(input_data) % 4 != 0 or len(input_data) == 0:
            print(f"error while processing {filename}, wrong number of color data: {len(input_data)}")
            continue
        output_data = []
        for i in range(int(len(input_data) / 4)):
            offset = 4*i
            if input_data[offset:offset+4] == ["377", "377", "377", "377"]:   # white
                output_data.append("1")
            elif input_data[offset:offset+4] == ["000", "000", "000", "377"]: # black
                output_data.append("0")
            elif input_data[offset+3] == "000":                         # transparent
                output_data.append("x")
            else:
                print(f"error while processing {filename}, wrong color data: {input_data[offset:offset+4]}")
                continue
        if len(output_data) != width * height:
            print(f"error while processing {filename}, bad number of color data for width={width}, height={height}: {len(output_data)}")
            continue
            
    with open(os.path.splitext(filename)[0] + ".txt", "wt") as f:
        f.write(f"{width} {height}")
        for i in range(len(output_data)):
            if i % width == 0:
                f.write("\n")
            f.write(output_data[i])
            
        
        

    print(f"processed {filename}: width={width}, height={height}, data_length={len(input_data)}")

