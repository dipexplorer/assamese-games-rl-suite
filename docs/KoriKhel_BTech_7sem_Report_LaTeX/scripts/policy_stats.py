"""How peaked is the trained Maskable PPO policy?  Plays games with the stochastic policy (as in the evaluation) and, in every
decision state with k>=2 legal tokens, records the probability of the most likely legal action, the entropy relative to uniform
(H/ln k) and how often the policy's most likely token equals the token the opponents' heuristic would choose.
usage: python policy_stats.py <n_games> <seed>"""
import json, os, random, sys
import _repo
import numpy as np
from environments.kori_khel_env import KoriKhelEnv
from np_policy import MlpPolicy, load_state_dict

n, seed = int(sys.argv[1]), int(sys.argv[2])
rng = np.random.default_rng(seed); random.seed(seed); np.random.seed(seed)
pol = MlpPolicy(load_state_dict(os.path.join(_repo.REPO, "agents", "kori_khel", "maskable_ppo_kori_khel.zip")))
env = KoriKhelEnv()
rows = []; n_dec = 0
for _ in range(n):
    obs, _ = env.reset(); done = False
    while not done:
        roll = int(obs[16]); valid = env.engine.get_valid_moves(0, roll)
        if not valid:
            action = 0
        else:
            lg = np.where(env.action_masks(), pol.logits(obs), -1e9); z = lg - lg.max(); p = np.exp(z) / np.exp(z).sum()
            action = int(rng.choice(4, p=p)); n_dec += 1
            if len(valid) >= 2:
                pv = p[valid]; k = len(valid)
                H = -(pv * np.log(np.clip(pv, 1e-12, 1))).sum()
                rows.append((k, pv.max(), pv.max() * k, H / np.log(k), int(valid[int(np.argmax(pv))] == env._choose_heuristic_move(0, valid, roll))))
        obs, r, done, _, _ = env.step(action)
a = np.array(rows)
out = dict(games=n, decisions=n_dec, decisions_with_choice=len(rows), share_with_choice=len(rows) / n_dec,
           mean_k=a[:, 0].mean(), mean_max_prob=a[:, 1].mean(), mean_uniform_prob=float(np.mean(1 / a[:, 0])),
           mean_rel_entropy=a[:, 3].mean(), argmax_equals_heuristic=a[:, 4].mean(),
           heuristic_agreement_if_uniform=float(np.mean(1 / a[:, 0])))
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(_repo.HERE, "data", "policy_stats.json"), "w"), indent=1)
