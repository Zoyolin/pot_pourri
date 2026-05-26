#! python
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import animation
import csv
import time
import subprocess
import os
import re
##
# 1) print a serie of PINT / PFLOAT ending with a PEND in c cprogram.
# launch this command to filter the serial output in a tmp file with csv format
#define PFLOAT(x) printf("," #x ",%f,", (x))
#define PINT(x) printf("," #x ",0x%x,", (x))
#define PSTR(str) printf("," #str ",%s,", (str))
#define PEND() printf("\n")

# 2) make sure to adapt the number of matches {3} to the number of PINTs
# idf.py monitor -p /dev/cu.usbmodem11201 | rg --line-buffered -e "^((,.+,([\d\.]+|0x[\dabcdef]+),){3})" > /tmp/424242
# 3) launch this program. Can do hex and floats, no str!
# caveats: relies on the 1st line of the output to be correct.
#          relies on tmp/file to be a valid csv, no extra serie output should wiggle its way in!

def live_filter(nb_y, log_in, backlog, log_out):
    line = (f" tail -n {backlog} -f {log_in} | "
            " rg --line-buffered -e \"^((,.+,([\\d\\.]+|0x[\\dabcdef]+),){" + str(nb_y) + "})\" "
            f" 1>{log_out} "
    )
    print("please, run this command separately:")
    print(line)

def dead_filter(nb_y, log_in, backlog, log_out):
    singleshotline = r"^(,.+,([\d\.]+|0x[\dabcdef]+),){" + str(nb_y) + "}"
    # print(singleshotline)
    singleshot = re.compile(singleshotline)
    with open(log_in, "r", encoding="utf-8") as inf:
        with open(log_out, "w", encoding="utf-16 LE") as ouf:
            for line in inf:
                print(line)
                if singleshot.match(line):
                    ouf.write(line)

def init_csv():
    reader = csv.reader(FILE_POINTER)
    for row in reader:
        print(row)
        row[0] = ''
        for i, col in enumerate(row):
            if col and i-1 not in indexes:
                ys.append([])
                indexes.append(i)
        break
    for col in ys:
        line, = ax.plot([], [])
        lines.append(line)
    print(indexes)

def init_csvre():
    row = []
    FILE_POINTER.seek(0)
    for line in FILE_POINTER:
        if CSVRE.match(line):
            row = line.strip().split(",")
            break
    
    for i, col in enumerate(row):
        if col and i-1 not in indexes:
            ys.append([])
            indexes.append(i)

    for col in ys:
        line, = ax.plot([], [])
        lines.append(line)
    return indexes

# def init_csvre():
#     row = []
#     while not row:
#         for line in FILE_POINTER.readline():
#             if CSVRE.match(line):
#                 row = line.split(",")
#         if not row:
#             cur = FILE_POINTER.seek(0, os.SEEK_CUR)
#             FILE_POINTER.seek(cur +1)
            

def update_csv():
    reader = csv.reader(FILE_POINTER)
    for row in reader:
        if(len(row) == len(indexes)*3+1):
            for enum, index in enumerate(indexes):
                if row[index+1][:2] == "0x" or row[index+1][:1] == "0X":
                    ys[enum].append(np.float64(int(row[index+1], 16)))
                else:    
                    ys[enum].append(np.float64(row[index+1]))
        else:
            pass
            # print(f"invalid row {row}")

def update_csvre():
    text = FILE_POINTER.read()
    for line in text.splitlines():
        if not CSVRE.match(line):
            continue

        row = line.split(",")
        if(len(row) == len(indexes)*3+1):
            for enum, index in enumerate(indexes):
                if row[index+1][:2] == "0x" or row[index+1][:2] == "0X":
                    ys[enum].append(np.float64(int(row[index+1], 16)))
                else:    
                    ys[enum].append(np.float64(row[index+1]))
        else:
            pass
            # print(f"invalid row {row}")


def init_graph():
    i = len(ys[0])
    imin = max(0, i - WINDOW_SIZE)
    x = np.arange(min(i, WINDOW_SIZE))
    for line, y in zip(lines, ys):
        line.set_data(x,y[imin:i])
    return lines

def animate_graph(i):
    update_csvre()
    i = len(ys[0])
    imin = max(0, i - WINDOW_SIZE)
    x = np.arange(min(i, WINDOW_SIZE))
    for line, y in zip(lines, ys):
        line.set_data(x,y[imin:i])
    ax.relim()
    ax.autoscale()
    if YSCALE:
        ax.set(ylim=YSCALE)
    return lines

def onClick(event):
    if event.key.lower() == "p":
        anim.pause()
    if event.key.lower() == "r":
        anim.resume()

# cmd line args:
WINDOW_SIZE = 100000
# serial_name = "C:\\Users\\MARTIN~1\\Documents\\PROJECTS\\charger\\gits\\sbc\\TermIO.log"
buf_name = "C:\\Users\\MARTIN~1\\Documents\\PROJECTS\\charger\\gits\\sbc\\TermIO.log"
buf_name = "C:\\Users\\MARTIN~1\\Documents\\PROJECTS\\charger\\gits\\logs\\STLink.log"
# buf_name = "C:\\Users\\MARTIN~1\\Documents\\PROJECTS\\charger\\gits\\sbc\\rg.log"
# serial_name = "C:\\Users\\MARTIN~1\\AppData\\Local\\Temp\\Stlink.log"
# buf_name = "C:\\Users\\MARTIN~1\\AppData\\Local\\Temp\\rg.log"
YSCALE = None
NB_CSV_COL = 2
# YSCALE = (0, 10)

# live_filter(NB_CSV_COL, serial_name ,WINDOW_SIZE, buf_name)
# dead_filter(NB_CSV_COL, serial_name ,WINDOW_SIZE, buf_name)
singleshotline = r"^(,.+,([\d\.]+|0x[\dabcdef]+),){" + str(NB_CSV_COL) + "}$"
CSVRE = re.compile(singleshotline)

print(buf_name)

FILE_POINTER = open(buf_name, "r", encoding="utf-8")

# reread existing file
FILE_POINTER.seek(0)
try:
    for line in FILE_POINTER:
        print(line)
        break
except:
    FILE_POINTER = open(buf_name, "r", encoding="utf-16-le")

while(not os.path.getsize(buf_name) > 0):
    print(".. nothing to read")
    time.sleep(1)

indexes = []
lines = []
ys = []
fig, ax = plt.subplots()
ax.margins(0.05)

while not init_csvre():
    print("... waiting for a csv data")
    time.sleep(1)

print("""
      ✋ p - pauses animation (allows to pan, zoom)
      👉 r - resumes animation (graph is live again)
      👇 q - quits program
      """)
anim = animation.FuncAnimation(
    fig, animate_graph, init_func=init_graph, 
    interval=10, save_count=WINDOW_SIZE,
    blit=False
)
fig.canvas.manager.full_screen_toggle()
fig.canvas.mpl_connect('key_press_event', onClick)

plt.show()
time.sleep(1)

# time.sleep(1000000)
# FILE_POINTER.close()
