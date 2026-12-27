# Minimal stand-in so the repo's environment module can be imported without the real gymnasium package.
class Env:
    def __init__(self, *a, **k): pass
    def reset(self, seed=None, options=None): pass
class _Spaces:
    class Discrete:
        def __init__(self, n): self.n = n
    class Box:
        def __init__(self, low=None, high=None, dtype=None, shape=None):
            self.low, self.high, self.dtype = low, high, dtype
            self.shape = getattr(low, 'shape', shape)
spaces = _Spaces()
