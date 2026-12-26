import numpy as np

MATRICES = {
    "H": np.array([[1, 1], [1, -1]]) / np.sqrt(2),
    "X": np.array([[0, 1], [1, 0]]),
    "Z": np.array([[1, 0], [0, -1]]),
    "T": np.diag([1, np.exp(1j * np.pi / 4)]),
    "TDG": np.diag([1, np.exp(-1j * np.pi / 4)]),
}


class Simulator:
    def __init__(self, wires):
        self.axis = {wire: k for k, wire in enumerate(wires)}
        self.state = np.zeros((2,) * len(self.axis), dtype=complex)
        self.state[(0,) * len(self.axis)] = 1


    def run(self, gates):
        for name, *wires in gates:
            if name in MATRICES:
                self.apply_matrix(MATRICES[name], *wires)
            elif name in ("CNOT", "TOFFOLI"):
                *controls, target = wires
                self.apply_controlled_not(controls, target)
            else:
                raise ValueError(f"unknown gate {name}")

    def apply_matrix(self, matrix, wire):
        k = self.axis[wire]
        self.state = np.tensordot(matrix, self.state, axes=([1], [k]))
        self.state = np.moveaxis(self.state, 0, k)

    def apply_controlled_not(self, controls, target):
        index = [slice(None)] * self.state.ndim
        for control in controls:
            index[self.axis[control]] = 1
        index[self.axis[target]] = 0
        target_is_0 = tuple(index)
        index[self.axis[target]] = 1
        target_is_1 = tuple(index)

        saved = self.state[target_is_0].copy()
        self.state[target_is_0] = self.state[target_is_1]
        self.state[target_is_1] = saved

    def probabilities(self):
        return np.abs(self.state) ** 2

    def measure(self, rng):
        p = self.probabilities().ravel()
        outcome = rng.choice(p.size, p=p / p.sum())
        bits = np.unravel_index(outcome, self.state.shape)
        self.state = np.zeros_like(self.state)
        self.state[bits] = 1
        return {wire: int(bits[k]) for wire, k in self.axis.items()}


if __name__ == "__main__":
    qubit = Simulator(["q"])
    coin = np.array([1.0, 0.0])                 
    fair_flip = np.array([[0.5, 0.5], [0.5, 0.5]])

    print(f"{'':12}{'qubit':14}coin")
    print(f"{'start':12}{str(qubit.probabilities().round(3)):14}{coin}")
    for step in ("after once", "after twice"):
        qubit.run([("H", "q")])
        coin = fair_flip @ coin
        print(f"{step:12}{str(qubit.probabilities().round(3)):14}{coin}")
