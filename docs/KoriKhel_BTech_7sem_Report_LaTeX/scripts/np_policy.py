"""Load a Stable-Baselines3 checkpoint (.zip) WITHOUT PyTorch and run the MLP policy forward pass in NumPy.

An SB3 .zip contains `policy.pth`, itself a zip archive holding a pickled state_dict (data.pkl) and raw
float32 storages (data/<key>).  We unpickle it with stubbed tensor classes and rebuild plain NumPy arrays.
Architecture (SB3 default MlpPolicy): obs(30) -> Linear 64 -> tanh -> Linear 64 -> tanh -> Linear 4 (action logits).
"""
import collections
import io
import pickle
import zipfile

import numpy as np


class _Unpickler(pickle.Unpickler):
    def __init__(self, fileobj, archive, prefix):
        super().__init__(fileobj)
        self.archive, self.prefix = archive, prefix

    def find_class(self, module, name):
        if module == "collections" and name == "OrderedDict":
            return collections.OrderedDict
        if name == "_rebuild_tensor_v2":
            return self._rebuild
        if module == "torch" and name.endswith("Storage"):
            return name  # storage type is only needed as a tag
        raise pickle.UnpicklingError(f"unexpected global {module}.{name}")

    def persistent_load(self, pid):
        _tag, _stype, key, _location, _numel = pid
        return np.frombuffer(self.archive.read(f"{self.prefix}/data/{key}"), dtype=np.float32)

    @staticmethod
    def _rebuild(storage, offset, size, stride, *_rest):
        size, stride = tuple(size), tuple(stride)
        view = np.lib.stride_tricks.as_strided(
            storage[offset:], shape=size, strides=[s * storage.itemsize for s in stride])
        return view.copy()


def load_state_dict(sb3_zip_path):
    """Return {param_name: np.ndarray} for the policy stored in an SB3 checkpoint zip."""
    with zipfile.ZipFile(sb3_zip_path) as outer:
        inner = zipfile.ZipFile(io.BytesIO(outer.read("policy.pth")))
    pkl_name = [n for n in inner.namelist() if n.endswith("data.pkl")][0]
    prefix = pkl_name.rsplit("/", 1)[0]
    return _Unpickler(io.BytesIO(inner.read(pkl_name)), inner, prefix).load()


class MlpPolicy:
    """Actor network of SB3 ActorCriticPolicy (policy_net 64-64 tanh + action_net)."""

    def __init__(self, state_dict):
        g = lambda k: np.asarray(state_dict[k], dtype=np.float64)
        self.W0, self.b0 = g("mlp_extractor.policy_net.0.weight"), g("mlp_extractor.policy_net.0.bias")
        self.W1, self.b1 = g("mlp_extractor.policy_net.2.weight"), g("mlp_extractor.policy_net.2.bias")
        self.Wa, self.ba = g("action_net.weight"), g("action_net.bias")
        self.n_params_total = int(sum(np.asarray(v).size for v in state_dict.values()))

    def logits(self, obs):
        h = np.tanh(self.W0 @ np.asarray(obs, dtype=np.float64) + self.b0)
        h = np.tanh(self.W1 @ h + self.b1)
        return self.Wa @ h + self.ba


if __name__ == "__main__":
    import sys
    for path in sys.argv[1:]:
        sd = load_state_dict(path)
        print(path, "-> total parameters:", sum(v.size for v in sd.values()))
        for k, v in sd.items():
            print("  ", k, v.shape)
