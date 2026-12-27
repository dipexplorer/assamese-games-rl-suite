"""Reference baselines inside the repository's own KoriKhelEnv (agent = seat 0 vs. 3 heuristic opponents).
  random_legal : uniform random choice among legal tokens  (= an untrained, perfectly masked policy)
  heuristic    : the opponents' own priority rule (capture > safe zone > most advanced token)
usage: python baselines.py <random_legal|heuristic> <n_games> <seed>"""
import random
import sys
import _repo  # noqa: F401
import numpy as np
from environments.kori_khel_env import KoriKhelEnv


def run(policy, n, seed):
    np.random.seed(seed); random.seed(seed)
    env = KoriKhelEnv()
    wins = steps = 0; reward = 0.0
    for _ in range(n):
        obs, _ = env.reset(); done = False; ep_r = 0.0; ep_l = 0
        while not done:
            roll = int(obs[16])
            valid = env.engine.get_valid_moves(0, roll)
            if not valid:
                action = 0
            elif policy == "random_legal":
                action = random.choice(valid)
            else:
                action = env._choose_heuristic_move(0, valid, roll)
            obs, r, done, _trunc, _info = env.step(action)
            ep_r += r; ep_l += 1
        wins += env.engine.winner == 0; steps += ep_l; reward += ep_r
    return wins / n * 100, steps / n, reward / n


if __name__ == "__main__":
    pol, n, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    w, s, r = run(pol, n, seed)
    print(f"{pol} seed={seed} n={n}: win={w:.2f}% avg_steps={s:.1f} avg_reward={r:.2f}")
