import os
import sys
import numpy as np

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_ROOT = os.path.join(ROOT_DIR, "src")
if SRC_ROOT not in sys.path:
    sys.path.insert(0, SRC_ROOT)

from oeko_core.envs.oeko_env import OekoEnv

def parameter_policy(env, tuner_qol_target, tuner_env_low, tuner_mcts_pol_limit):
    V = env.unwrapped.V
    ap = V[9]
    dist = np.zeros(5, dtype=int)

    if V[2] + dist[2] < 29 and ap > 0:
        d = min(ap, 29 - (int(V[2]) + dist[2]))
        dist[2] += int(d)
        ap -= int(d)

    # Introduce TUNER_MCTS_POL_LIMIT to limit p_target
    p_target = 13
    if V[7] < tuner_mcts_pol_limit:
        p_target = 10

    p_dist = p_target - (int(V[1]) + dist[1])
    if ap > 0 and p_dist != 0:
        d = min(max(1, ap // 2), abs(p_dist))
        change = -int(d) if p_dist < 0 else int(d)
        dist[1] += change
        ap -= abs(change)

    while ap + int(V[9]) > 28:
        changed = False
        if int(V[2]) + dist[2] < 29:
            dist[2] += 1; ap -= 1; changed = True
        elif int(V[3]) + dist[3] < tuner_qol_target:
            dist[3] += 1; ap -= 1; changed = True
        elif int(V[4]) + dist[4] < 15:
            dist[4] += 1; ap -= 1; changed = True
        elif V[5] < tuner_env_low:
            if int(V[1]) + dist[1] < 18:
                dist[1] += 1; ap -= 1; changed = True
            else: break
        elif V[5] > 20:
            if int(V[0]) + dist[0] < 25:
                dist[0] += 1; ap -= 1; changed = True
        else:
            if int(V[1]) + dist[1] > 5:
                dist[1] -= 1; ap -= 1; changed = True
            else: break
        if not changed or ap + int(V[9]) <= 28: break

    act = np.zeros(6, dtype=np.int64)
    act[:5] = dist

    if V[6] > 32: act[5] = -4
    elif V[6] < 18: act[5] = 5
    else: act[5] = 0

    return act - env.unwrapped.Amin

def simulate(seed, tuner_qol_target, tuner_env_low, tuner_mcts_pol_limit):
    np.random.seed(seed)
    env = OekoEnv(render_mode=None)
    env.reset(seed=seed)

    for _ in range(30):
        a = parameter_policy(env, tuner_qol_target, tuner_env_low, tuner_mcts_pol_limit)
        obs, r, done, t, info = env.unwrapped.step(a)
        if done:
            break

    final_v = env.unwrapped.V
    survived_rounds = final_v[8]
    balance = info.get('balance (always)', 0)

    return survived_rounds, balance

def main():
    qol_targets = [13, 15, 17]
    env_lows = [10, 12, 14]
    pol_limits = [5, 8, 10]
    seeds = list(range(10))

    results = []

    for q in qol_targets:
        for e in env_lows:
            for p in pol_limits:
                total_rounds = 0
                total_balance = 0
                for s in seeds:
                    r, b = simulate(s, q, e, p)
                    total_rounds += r
                    total_balance += b
                avg_rounds = total_rounds / len(seeds)
                avg_balance = total_balance / len(seeds)
                results.append({
                    'qol': q,
                    'env': e,
                    'pol': p,
                    'avg_rounds': avg_rounds,
                    'avg_balance': avg_balance
                })
                print(f"QOL={q}, ENV={e}, POL={p} -> Rounds: {avg_rounds:.1f}, Balance: {avg_balance:.1f}")

    optimal = max(results, key=lambda x: (x['avg_rounds'], x['avg_balance']))

    with open('sensitivity_analysis_report.md', 'w') as f:
        f.write("# Sensitivity Analysis and Parameter Sweep Report\n\n")
        f.write("## Overview\n")
        f.write("A parameter sweep was conducted on the `SovereignGuardian` thresholds across 10 random seeds (0-9).\n\n")
        f.write("### Variables tested:\n")
        f.write("- **TUNER_QOL_TARGET**: 13, 15, 17\n")
        f.write("- **TUNER_ENV_LOW**: 10, 12, 14\n")
        f.write("- **TUNER_MCTS_POL_LIMIT**: 5, 8, 10\n\n")
        f.write("## Optimal Configuration\n")
        f.write(f"**TUNER_QOL_TARGET**: {optimal['qol']}\n\n")
        f.write(f"**TUNER_ENV_LOW**: {optimal['env']}\n\n")
        f.write(f"**TUNER_MCTS_POL_LIMIT**: {optimal['pol']}\n\n")
        f.write(f"**Average Survival Rounds**: {optimal['avg_rounds']:.2f}\n\n")
        f.write(f"**Average Final Balance**: {optimal['avg_balance']:.2f}\n\n")
        f.write("## Detailed Results\n")
        f.write("| TUNER_QOL_TARGET | TUNER_ENV_LOW | TUNER_MCTS_POL_LIMIT | Avg Survival Rounds | Avg Final Balance |\n")
        f.write("| :--- | :--- | :--- | :--- | :--- |\n")

        sorted_results = sorted(results, key=lambda x: (x['avg_rounds'], x['avg_balance']), reverse=True)
        for r in sorted_results:
            f.write(f"| {r['qol']} | {r['env']} | {r['pol']} | {r['avg_rounds']:.2f} | {r['avg_balance']:.2f} |\n")

if __name__ == "__main__":
    main()
