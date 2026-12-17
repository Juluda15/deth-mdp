import numpy as np

STATES  = ["Fresh", "Tired"]         
ACTIONS = ["Study", "Rest"]
GAMMA   = 0.9

P = {
    "Fresh": {"Study": [(0.5, "Passed", 10), (0.3, "Fresh", -1), (0.2, "Tired", -1)],
              "Rest":  [(1.0, "Fresh", -1)]},
    "Tired": {"Study": [(0.1, "Passed", 10), (0.9, "Tired", -1)],
              "Rest":  [(0.8, "Fresh", -1), (0.2, "Tired", -1)]},
}

def q_value(V, s, a, gamma=GAMMA):
    """Expected reward + discounted value of next state (one-step lookahead)."""
    return sum(p * (r + gamma * V.get(s2, 0.0)) for p, s2, r in P[s][a])

def policy_evaluation(policy, theta=1e-6, gamma=GAMMA):
    """V for a FIXED policy. Sweep until the biggest change < theta."""
    V = {s: 0.0 for s in STATES}; sweeps = 0
    while True:
        sweeps += 1
        new = {s: q_value(V, s, policy[s], gamma) for s in STATES}
        delta = max(abs(new[s] - V[s]) for s in STATES)
        V = new
        if delta < theta:
            return V, sweeps

def value_iteration(theta=1e-6, gamma=GAMMA):
    """V* : like evaluation, but take the BEST action in every sweep."""
    V = {s: 0.0 for s in STATES}; sweeps = 0
    while True:
        sweeps += 1
        new = {s: max(q_value(V, s, a, gamma) for a in ACTIONS) for s in STATES}
        delta = max(abs(new[s] - V[s]) for s in STATES)
        V = new
        if delta < theta:
            break
    Q = {(s, a): q_value(V, s, a, gamma) for s in STATES for a in ACTIONS}
    policy = {s: max(ACTIONS, key=lambda a: Q[(s, a)]) for s in STATES}
    return V, Q, policy, sweeps

def exact_values(policy, gamma=GAMMA):
    """Reference: solve the Bellman equations directly, V = r_pi + gamma P_pi V."""
    n = len(STATES); A = np.eye(n); b = np.zeros(n)
    for i, s in enumerate(STATES):
        for p, s2, r in P[s][policy[s]]:
            b[i] += p * r
            if s2 in STATES:
                A[i, STATES.index(s2)] -= gamma * p
    return dict(zip(STATES, np.linalg.solve(A, b)))

if __name__ == "__main__":
    print("gamma =", GAMMA)
    print("\nVALUE ITERATION: sweeps for different theta")
    for th in (1e-2, 1e-4, 1e-6, 1e-9):
        V, Q, pol, sw = value_iteration(th)
        print(f"  theta {th:g}: {sw} sweeps, V = {V['Fresh']:.4f}, {V['Tired']:.4f}, policy {pol}")
    V, Q, pol, sw = value_iteration(1e-6)
    print("\nQ-table (theta 1e-6):")
    for s in STATES: print(f"  {s:6}", "  ".join(f"{a} {Q[(s,a)]:.3f}" for a in ACTIONS))

    print("\nPOLICY EVALUATION of three policies (theta 1e-6)")
    pols = {"optimal (from VI)": pol,
            "always Study": {s: "Study" for s in STATES},
            "always Rest":  {s: "Rest" for s in STATES}}
    for name, p in pols.items():
        Vp, sw = policy_evaluation(p)
        ex = exact_values(p)
        print(f"  {name:18} {p}  V = {Vp['Fresh']:.3f}, {Vp['Tired']:.3f}  ({sw} sweeps)"
              f"  exact = {ex['Fresh']:.3f}, {ex['Tired']:.3f}")