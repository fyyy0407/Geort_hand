import numpy as np

origin_hand=np.load("human.npy")
print(origin_hand.shape)
rot=np.array([
    [0,1,0],
    [1,0,0],
    [0,0,-1],
])
rotated_hand=origin_hand@(rot.T)
np.save("rot_human.npy",rotated_hand)