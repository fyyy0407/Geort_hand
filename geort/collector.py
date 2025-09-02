import geort
import time
import sys,os
sys.path.append(os.path.abspath(".."))
from easyrobot.glove.noitom import NoitomGlove
import numpy as np
# Dataset Name
data_output_name = "human" # TODO(): Specify a name for this (e.g. your name)

# Your data collection loop.
mocap = NoitomGlove("192.168.3.104", 7004) # TODO(): your mocap system.
                           # Define a mocap.get() method.
                           # Apologies, you still have to do this...
 
data = []
hand_states = mocap._get_states()
while len(hand_states["thumb"])==0 or len(hand_states["index"])==0 or len(hand_states["middle"])==0 or len(hand_states["ring"])==0 or len(hand_states["pinky"])==0:
    print("waiting for hand states")
    hand_states = mocap._get_states()
input("start collect")

for step in range(10000):   
    hand_states = mocap._get_states()
    thumb = hand_states["thumb"][:3,3]
    index = hand_states["index"][:3,3]
    middle = hand_states["middle"][:3,3]
    ring = hand_states["ring"][:3,3]
    pinky = hand_states["pinky"][:3,3]  # collect 5000 data points.
    hand_keypoint = np.array([thumb, index, middle, ring, pinky]) # mocap.get() return [N, 3] numpy array.
    data.append(hand_keypoint)
    print(hand_keypoint)
    time.sleep(0.01)            # take a short break.

# finish data collection.
geort.save_human_data(data, data_output_name)
print("finish collect")