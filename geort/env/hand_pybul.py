import pybullet as p
import pybullet_data
import numpy as np
import os

class HandKinematicModelPB:
    def __init__(self,
                 urdf_path,
                 n_hand_dof=16,
                 base_link='base_link',
                 joint_names=[],
                 render=True):

        # start physics client
        if render:
            self.client = p.connect(p.GUI)
        else:
            self.client = p.connect(p.DIRECT)

        p.setAdditionalSearchPath(pybullet_data.getDataPath())
        p.setGravity(0, 0, -9.81)

        # load URDF
        if not os.path.isabs(urdf_path):
            urdf_path = os.path.abspath(urdf_path)
        # import pdb;pdb.set_trace()
        self.hand_id = p.loadURDF(urdf_path, basePosition=[0, 0, 0.35],
                                  useFixedBase=True, physicsClientId=self.client)

        # store
        self.n_hand_dof = n_hand_dof
        self.joint_names = joint_names
        self.base_link_name = base_link

        # build mapping joint_name -> pybullet joint index
        self.joint_name_to_idx = {}
        self.all_joint_indices = []
        lower = []
        upper = []
        for j in range(p.getNumJoints(self.hand_id, physicsClientId=self.client)):
            info = p.getJointInfo(self.hand_id, j, physicsClientId=self.client)
            name = info[1].decode("utf-8")
            if name in joint_names:
                self.joint_name_to_idx[name] = j
                self.all_joint_indices.append(j)
                lower.append(info[8])   # joint lower limit
                upper.append(info[9])   # joint upper limit

        self.joint_lower_limit = np.array(lower)
        self.joint_upper_limit = np.array(upper)
        print("lower limit:",self.joint_lower_limit)
        print("upper limit:",self.joint_upper_limit)
    def __del__(self):
        try:
            p.disconnect(self.client)
        except:
            pass
    
    def get_n_dof(self):
        return len(self.all_joint_indices)

    def get_joint_limit(self):
        return self.joint_lower_limit, self.joint_upper_limit

    def set_qpos_target(self, qpos):
        """
        Set joint target positions (user order).
        """
        qpos = np.clip(qpos, self.joint_lower_limit+1e-3, self.joint_upper_limit-1e-3)
        for idx, val in zip(self.all_joint_indices, qpos):
            p.setJointMotorControl2(self.hand_id, idx,
                                    controlMode=p.POSITION_CONTROL,
                                    targetPosition=val,
                                    force=5.0,
                                    physicsClientId=self.client)

    def step(self):
        p.stepSimulation(self.client)

if __name__ == "__main__":
    from geort.utils.config_utils import get_config

    config = get_config("xhand1_right")
    model = HandKinematicModelPB(
        urdf_path=config["urdf_path"],
        n_hand_dof=len(config["joint_order"]),
        base_link=config["base_link"],
        joint_names=config["joint_order"],
        render=True
    )

    dof_lower, dof_upper = model.get_joint_limit()
    n_dof = model.get_n_dof()
    print("lower limit:",dof_lower)
    print("upper limit:",dof_upper)

    # nums=np.linspace(0,1,1000)
    for i in range(1000):
        # set mid-range target
        targets = np.random.uniform(0, 1, n_dof) * (dof_upper - dof_lower - 1e-7) + dof_lower + 1e-7
        # targets = 0.5 * (dof_lower + dof_upper)
        model.set_qpos_target(targets)
        model.step()
        input()
