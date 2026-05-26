import os
import sys
import numpy as np
import time

# Add paths
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_ROOT = os.path.join(ROOT_DIR, "src")
if SRC_ROOT not in sys.path:
    sys.path.insert(0, SRC_ROOT)

from oeko_core.envs.oeko_env import OekoEnv
from wrappers import OekoActionBuilderWrapper

def test_speed():
    env = OekoEnv()
    wrapped = OekoActionBuilderWrapper(env)
    wrapped.reset()
    
    start_t = time.time()
    steps = 0
    for _ in range(1000):
        mask = wrapped.valid_action_mask()
        valid = [i for i, m in enumerate(mask) if m]
        action = np.random.choice(valid)
        obs, rew, term, trunc, info = wrapped.step(action)
        steps += 1
        if term or trunc:
            wrapped.reset()
    
    duration = time.time() - start_t
    print(f"1000 steps took {duration:.4f}s ({steps/duration:.1f} steps/s)")

if __name__ == "__main__":
    test_speed()
