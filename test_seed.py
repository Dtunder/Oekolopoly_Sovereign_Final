import sys
import time

def test_seed_42():
    print("Testing Seed 42...")
    from SOVEREIGN_JULES_TESTER import SovereignJulesTester
    import numpy as np
    import random
    import torch

    seed = 42
    np.random.seed(seed)
    random.seed(seed)
    torch.manual_seed(seed)

    MODEL_PATH = "brain/sota_recurrent_champion.zip"
    tester = SovereignJulesTester(MODEL_PATH)
    tester.run_benchmark(trials=1)

if __name__ == "__main__":
    sys.path.insert(0, "src")
    sys.path.insert(0, "engine")
    test_seed_42()
