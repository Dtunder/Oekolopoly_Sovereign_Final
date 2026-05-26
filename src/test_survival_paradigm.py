import os
import sys
import numpy as np
import gymnasium as gym

# Add paths
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_ROOT = os.path.join(ROOT_DIR, "src")
if SRC_ROOT not in sys.path:
    sys.path.insert(0, SRC_ROOT)

from oeko_core.envs.oeko_env import OekoEnv
from mcts_planner import SovereignMCTS, guided_rollout_wrapper
from wrappers import OekoActionBuilderWrapper

def test_dynamic_rounds():
    print("Testing dynamic rounds support in OekoEnv...")
    # Test 40 rounds
    env = OekoEnv(max_rounds=40)
    assert env.max_rounds == 40
    obs, info = env.reset()
    
    # Fast-forward to round 30
    env.V[8] = 30
    # A dummy valid step
    action = np.array([14, 28, 14, 14, 14, 5]) # This is after Amin subtraction in __inner_step, so let's use raw action
    # Wait, step takes action before Amin subtraction.
    # Amin is [ 0,-28,  0,  0,  0, -5]
    # So raw action 0 for Production means -28.
    
    # Let's just do a manual update to round 30 and see if it's done
    env.V[8] = 29
    env.V[9] = 5 # AP (keep it low to prevent overflow >36)
    # Action: 0 for all
    # Amin = [ 0,-28,  0,  0,  0, -5]
    # action_space = [29, 57, 29, 29, 29, 11]
    # action = [0, 28, 0, 0, 0, 5] -> results in [0, 0, 0, 0, 0, 0] after Amin
    raw_action = np.array([0, 28, 0, 0, 0, 5])
    obs, rew, done, trunc, info = env.step(raw_action)
    
    print(f"Round after step: {env.V[8]}, Done: {done}")
    assert env.V[8] == 30
    assert not done, "Should not be done at round 30 if max_rounds=40"
    
    env.V[8] = 39
    obs, rew, done, trunc, info = env.step(raw_action)
    print(f"Round after step: {env.V[8]}, Done: {done}")
    assert env.V[8] == 40
    assert done, "Should be done at round 40 if max_rounds=40"
    print("Dynamic rounds test passed!")

def test_rollout_reward():
    print("\nTesting survival-maximization reward in MCTS rollout...")
    # Mocking self_wrapper for guided_rollout_wrapper
    class MockWrapper:
        def __init__(self, env):
            self.env = env
            self._available_action_points = env.V[9]
        def get_valid_actions(self):
            return [0, 1, 2, 3, 4, 5]
        def step(self, move):
            # Return dummy values, we care about reward calculation
            return None, 0, self.env.done, False, {}

    env = OekoEnv(max_rounds=30)
    env.reset()
    wrapper = MockWrapper(env)
    
    # Case 1: Early death at round 0 of rollout
    env.done = True
    env.V[8] = 5
    # rounds_played will be 0
    reward = guided_rollout_wrapper(wrapper)
    print(f"Reward for early death at round 5 (rollout rounds=0): {reward}")
    # rounds_played = 0
    # total_reward = 0 (stability etc not added yet)
    # total_reward += 0**2 * 5000 = 0
    # total_reward -= 2000000 / 1 = -2000000
    assert reward == -2000000

    # Case 2: Death after 2 rounds of rollout
    env.reset()
    env.V[8] = 10
    class MockWrapper2(MockWrapper):
        def __init__(self, env):
            super().__init__(env)
            self.count = 0
        def step(self, move):
            self.count += 1
            if self.count >= 2:
                self.env.done = True
                self.env.V[8] = 12
                return None, 0, True, False, {}
            return None, 0, False, False, {}
        def get_valid_actions(self):
            return [0] # move 0 increments rounds_played

    wrapper2 = MockWrapper2(env)
    # We need to set _ROLLOUT_HORIZON
    import mcts_planner
    mcts_planner._ROLLOUT_HORIZON = 5
    
    reward = guided_rollout_wrapper(wrapper2)
    print(f"Reward for death after 2 rounds (at round 12): {reward}")
    # rounds_played will be 2 (since move=0 ends round)
    # total_reward = stability * rounds + 10000 * rounds
    # stability is roughly 30 - 0 = 30? No, let's see stability calc:
    # stability = 30 - (np.max(V_after[:8]) - np.min(V_after[:8]))
    # V is [1, 12, 4, 10, 20, 13, 21, 0, 0, 8]
    # max = 21, min = 0 -> stability = 30 - 21 = 9
    # Round 1: stability=9, rew=0, move=0 -> total_reward = 9 + 10000 = 10009
    # Round 2: stability=9, rew=0, move=0 -> total_reward = 10009 + 10009 = 20018
    # End: total_reward += 2**2 * 5000 = 20018 + 20000 = 40018
    # Penalty: total_reward -= 2000000 / (2+1) = 40018 - 666666.66 = -626648.66
    assert -700000 < reward < -600000
    print("Survival-maximization reward test passed!")

if __name__ == "__main__":
    test_dynamic_rounds()
    test_rollout_reward()
