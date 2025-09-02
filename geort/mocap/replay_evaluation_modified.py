# Copyright (c) Meta Platforms, Inc. and affiliates.
# All rights reserved.

# This source code is licensed under the license found in the
# LICENSE file in the root directory of this source tree.

# from geort.mocap.replay_mocap import ReplayMocap
import sys
import os
sys.path.append(os.path.abspath(".."))
from easyrobot.glove.noitom import NoitomGlove
from geort.mocap.replay_mocap import ReplayMocap
from geort.env.hand_pybul import HandKinematicModelPB
from geort import load_model, get_config
import argparse
import numpy as np
import ast

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('-hand', type=str, default='allegro')
    parser.add_argument('-ckpt_tag', type=str, default='alex')
    # parser.add_argument('-data', type=str, default='human')

    args = parser.parse_args()

    # GeoRT Model.
    model = load_model(args.ckpt_tag)
    
    # Motion Capture.
    # mocap = ReplayMocap(args.data)
    mocap = NoitomGlove("192.168.3.104", 7004)  
    # Robot Simulation.
    config = get_config(args.hand)
    hand = HandKinematicModelPB(
        urdf_path=config["urdf_path"],
        n_hand_dof=len(config["joint_order"]),
        base_link=config["base_link"],
        joint_names=config["joint_order"],
        render=True
    )
    
    # Run!
    while True:
        for i in range(10):
            hand.step()
        
        hand_states = mocap._get_states()
        # result = mocap.get()

        # if result['status'] == 'recording' and result["result"] is not None:
        #     qpos = model.forward(result["result"])
        #     hand.set_qpos_target(qpos)

        # if result['status'] == 'quit':
        #     break 

        lower_limit=[ 0., -0.698 , 0., -0.174,  0. , 0.,  0.,  0. , 0. ,0., 0., 0. ]
        upper_limit= [1.832 ,1.57 , 1.57 , 0.174, 1.919 ,1.919 ,1.919, 1.919, 1.919, 1.919 ,1.919 ,1.919]

        if len(hand_states["thumb"])==0 or len(hand_states["index"])==0 or len(hand_states["middle"])==0 or len(hand_states["ring"])==0 or len(hand_states["pinky"])==0:
            print("waiting for hand states")
            continue
        thumb = hand_states["thumb"][:3,3]
        index = hand_states["index"][:3,3]
        middle = hand_states["middle"][:3,3]
        ring = hand_states["ring"][:3,3]
        pinky = hand_states["pinky"][:3,3]  # collect 5000 data points.
        hand_keypoint = np.array([thumb, index, middle, ring, pinky]) 
        print("hand_keypoint:",hand_keypoint)
        # input("next")
        
        qpos = model.forward(hand_keypoint)
        # qpos[1]=upper_limit[1]-qpos[1]+lower_limit[1]
        # qpos[7]=upper_limit[7]-qpos[7]+lower_limit[7]
        # qpos[8]=upper_limit[8]-qpos[8]+lower_limit[8]
        # qpos[9]=upper_limit[9]-qpos[9]+lower_limit[9]
        # qpos[11]=upper_limit[11]-qpos[11]+lower_limit[11]
        print("qpos:",qpos)
        
        hand.set_qpos_target(qpos)
        # input("next action")

if __name__ == '__main__':
    main()
