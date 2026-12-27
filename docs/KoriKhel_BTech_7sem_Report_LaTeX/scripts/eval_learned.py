"""Re-run the repository's 1,000-game evaluation protocol on the committed checkpoints (NumPy forward pass).
Mirrors evaluation/kori_khel/evaluate_maskable_ppo.py  (action mask applied, stochastic sampling) and
          evaluation/kori_khel/evaluate.py             (no mask, deterministic argmax, random legal fallback).
usage: python eval_learned.py <maskable|standard> <n_games> <seed>   -> prints one JSON line"""
import json
import os
import random
import sys
import _repo
import numpy as np
from environments.kori_khel_env import KoriKhelEnv
from np_policy import MlpPolicy, load_state_dict

CKPT = {"maskable": "maskable_ppo_kori_khel.zip", "standard": "ppo_kori_khel.zip"}


def softmax(z):
    z = z - z.max(); e = np.exp(z); return e / e.sum()


def evaluate(kind, n, seed):
    rng = np.random.default_rng(seed); random.seed(seed); np.random.seed(seed)
    policy = MlpPolicy(load_state_dict(os.path.join(_repo.REPO, "agents", "kori_khel", CKPT[kind])))
    env = KoriKhelEnv()
    wins = steps = total = fallback = 0; reward = 0.0
    for _ in range(n):
        obs, _ = env.reset(); done = False; ep_r = 0.0; ep_l = 0
        while not done:
            valid = env.engine.get_valid_moves(0, obs[16])
            if not valid:
                action = 0
            else:
                logits = policy.logits(obs)
                if kind == "maskable":
                    logits = np.where(env.action_masks(), logits, -1e9)
                    action = int(rng.choice(4, p=softmax(logits)))
                else:
                    action = int(np.argmax(logits))
                total += 1
                if action not in valid:
                    fallback += 1; action = int(random.choice(valid))
            obs, r, done, _trunc, _info = env.step(action); ep_r += r; ep_l += 1
        wins += env.engine.winner == 0; steps += ep_l; reward += ep_r
    return dict(kind=kind, seed=seed, n=n, win=wins / n * 100, steps=steps / n, reward=reward / n,
                adherence=(total - fallback) / total * 100, total_actions=total, fallback=fallback)


if __name__ == "__main__":
    print(json.dumps(evaluate(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))))
