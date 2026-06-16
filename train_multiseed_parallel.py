import os
import sys
import numpy as np
import torch
import torch.nn as nn
import gymnasium as gym
import csv
import argparse
from multiprocessing import Pool, cpu_count

# Setup path
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT_DIR, "src"))

# Patch LSTM for Windows / newer Python versions
_orig_lstm_init = nn.LSTM.__init__
def _patched_lstm_init(self, input_size, hidden_size, *args, **kwargs):
    return _orig_lstm_init(self, int(input_size), int(hidden_size), *args, **kwargs)
nn.LSTM.__init__ = _patched_lstm_init

from oeko_core.envs.oeko_env import OekoEnv
from wrappers import OekoActionBuilderWrapper
from sb3_contrib import MaskablePPO
from sb3_contrib.common.wrappers import ActionMasker
from stable_baselines3.common.callbacks import BaseCallback
from stable_baselines3.common.monitor import Monitor

class OekoSurvivalWrapper(gym.Wrapper):
    def __init__(self, env):
        super().__init__(env)

    def step(self, action):
        obs, reward, terminated, truncated, info = self.env.step(action)
        
        # 1. Base step survival reward
        shaped_reward = 1.0
        
        # 2. Balance (always) stability nudge
        balance_always = info.get('balance (always)', 0.0)
        shaped_reward += 0.05 * balance_always

        # 3. Potential Barrier Functions (Control Theory approach)
        unwrapped = self.env.unwrapped
        
        # Helper to apply boundary penalty
        def get_boundary_penalty(val, val_min, val_max, threshold=2):
            penalty = 0.0
            if val - val_min <= threshold:
                dist = val - val_min
                penalty -= 1.5 * (threshold - dist + 1)
            elif val_max - val <= threshold:
                dist = val_max - val
                penalty -= 1.5 * (threshold - dist + 1)
            return penalty

        # Apply soft cushions to critical variables
        shaped_reward += get_boundary_penalty(unwrapped.V[unwrapped.SANITATION], 1, 29, threshold=2)
        shaped_reward += get_boundary_penalty(unwrapped.V[unwrapped.PRODUCTION], 1, 29, threshold=2)
        shaped_reward += get_boundary_penalty(unwrapped.V[unwrapped.EDUCATION], 1, 29, threshold=2)
        shaped_reward += get_boundary_penalty(unwrapped.V[unwrapped.QUALITY_OF_LIFE], 1, 29, threshold=2)
        shaped_reward += get_boundary_penalty(unwrapped.V[unwrapped.POPULATION_GROWTH], 1, 29, threshold=2)
        shaped_reward += get_boundary_penalty(unwrapped.V[unwrapped.ENVIRONMENT], 1, 29, threshold=3)
        shaped_reward += get_boundary_penalty(unwrapped.V[unwrapped.POPULATION], 1, 48, threshold=3)
        shaped_reward += get_boundary_penalty(unwrapped.V[unwrapped.POLITICS], -10, 37, threshold=4)

        # 4. Check for termination / round 30 milestone
        is_done = terminated or truncated or getattr(unwrapped, 'done', False)
        
        if is_done:
            round_reached = unwrapped.V[unwrapped.ROUND]
            if round_reached < 30:
                shaped_reward -= 50.0
            else:
                shaped_reward += 50.0
                
        # Inject terminal stats for callback logging
        if is_done:
            info['rounds_r'] = round_reached
            info['balance_B'] = info.get('balance', 0.0)
            if info['balance_B'] == 0.0:
                info['balance_B'] = info.get('balance (always)', 0.0)
                
        return obs, shaped_reward, terminated, truncated, info

    def action_masks(self):
        return self.env.valid_action_mask()

def make_survival_env():
    base_env = OekoEnv(render_mode=None)
    wrapped_env = OekoActionBuilderWrapper(base_env)
    survival_env = OekoSurvivalWrapper(wrapped_env)
    
    def action_mask_fn(env):
        return env.action_masks()
        
    return ActionMasker(survival_env, action_mask_fn)

class SurvivalLoggingCallback(BaseCallback):
    def __init__(self, log_path, check_freq=2000, verbose=0):
        super().__init__(verbose)
        self.log_path = log_path
        self.check_freq = check_freq
        self.last_balance = 0.0
        self.last_rounds = 0
        self.last_return = 0.0
        
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
        with open(self.log_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['timestep', 'balance_B', 'rounds_r', 'return'])

    def _on_step(self) -> bool:
        infos = self.locals.get('infos', [])
        for info in infos:
            if 'episode' in info:
                self.last_rounds = info.get('rounds_r', 0)
                self.last_balance = info.get('balance_B', 0.0)
                self.last_return = info['episode']['r']
                
        if self.num_timesteps % self.check_freq == 0:
            with open(self.log_path, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([self.num_timesteps, f"{self.last_balance:.4f}", self.last_rounds, f"{self.last_return:.4f}"])
            print(f"[Seed {self.training_seed}] Step: {self.num_timesteps} | Last Balance: {self.last_balance:.4f} | Last Rounds: {self.last_rounds} | Last Return: {self.last_return:.4f}")
            sys.stdout.flush()
        return True

def train_seed_worker(args):
    seed, total_steps, ent_coef = args
    print(f"=== Worker started: Seed {seed} (Steps: {total_steps}, Ent Coef: {ent_coef}) ===")
    sys.stdout.flush()
    
    # Seeding
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)
        
    env = Monitor(make_survival_env())
    env.reset(seed=seed)
    
    log_dir = os.path.join(ROOT_DIR, "logs")
    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, f"training_log_survival_seed{seed}.csv")
    
    callback = SurvivalLoggingCallback(log_path=log_path, check_freq=2000)
    callback.training_seed = seed
    
    model = MaskablePPO(
        "MlpPolicy",
        env,
        verbose=0,
        device="cuda" if torch.cuda.is_available() else "cpu",
        n_steps=2048,
        learning_rate=3e-4,
        batch_size=64,
        n_epochs=10,
        gamma=0.99,
        ent_coef=ent_coef,
    )
    
    model.learn(total_timesteps=total_steps, callback=callback, progress_bar=False)
    
    ckpt_dir = os.path.join(ROOT_DIR, "checkpoints")
    os.makedirs(ckpt_dir, exist_ok=True)
    model_save_path = os.path.join(ckpt_dir, f"evo13_survival_seed{seed}_BEST.zip")
    model.save(model_save_path)
    print(f"=== Worker complete: Seed {seed} saved to {model_save_path} ===")
    sys.stdout.flush()
    return seed

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Parallel multi-seed training runner")
    parser.add_argument("--seeds", type=str, default="30,31,32,33,34,35,36,37,38,39", help="Comma-separated list of seeds")
    parser.add_argument("--steps", type=int, default=1000000, help="Number of training steps per seed")
    parser.add_argument("--ent_coef", type=float, default=0.01, help="Entropy coefficient for MaskablePPO")
    parser.add_argument("--concurrency", type=int, default=2, help="Number of parallel seeds to train at once")
    args = parser.parse_args()
    
    seed_list = [int(s.strip()) for s in args.seeds.split(",")]
    print(f"Seeds to train: {seed_list}")
    print(f"Steps per seed: {args.steps}")
    print(f"Entropy coefficient (ent_coef): {args.ent_coef}")
    print(f"Concurrency limit: {args.concurrency}")
    
    worker_args = [(s, args.steps, args.ent_coef) for s in seed_list]
    
    # Run with a multiprocessing pool to manage concurrency and prevent OOM
    with Pool(processes=args.concurrency) as pool:
        results = pool.map(train_seed_worker, worker_args)
        
    print("=== All parallel seed training runs have successfully completed! ===")
