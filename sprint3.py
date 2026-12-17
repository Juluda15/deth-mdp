import random, statistics as st
from sprint2 import P, STATES, ACTIONS, GAMMA, value_iteration

EPS, EPISODES, RUNS = 0.1, 5000, 30
V_vi, Q_vi, pol_vi, _ = value_iteration(1e-6)

def play(s, a, rng):                       
    p, s2, r = rng.choices(P[s][a], weights=[o[0] for o in P[s][a]])[0]
    return s2, r

def mc_control(episodes, rng, checkpoints):
    Q = {(s, a): 0.0 for s in STATES for a in ACTIONS}; N = dict.fromkeys(Q, 0); snaps = {}
    for i in range(1, episodes + 1):
        s, ep = "Fresh", []
        while s in P:                  
            a = rng.choice(ACTIONS) if rng.random() < EPS else max(ACTIONS, key=lambda x: Q[(s, x)])
            s2, r = play(s, a, rng); ep.append((s, a, r)); s = s2
        G, first = 0.0, {}
        for s, a, r in reversed(ep):   
            G = r + GAMMA * G; first[(s, a)] = G
        for k, g in first.items():
            N[k] += 1; Q[k] += (g - Q[k]) / N[k]        
        if i in checkpoints: snaps[i] = dict(Q)
    return snaps

def policy_return(pol, rng, n=2000):     
    tot = 0.0
    for _ in range(n):
        s, G, d = "Fresh", 0.0, 1.0
        while s in P:
            s, r = play(s, pol(s), rng); G += d * r; d *= GAMMA
        tot += G
    return tot / n

CK = (50, 500, 5000)
print(f"gamma={GAMMA}  eps={EPS}  episodes={EPISODES}  runs={RUNS}")
runs = [mc_control(EPISODES, random.Random(i), CK) for i in range(RUNS)]
greedy = lambda Q: {s: max(ACTIONS, key=lambda a: Q[(s, a)]) for s in STATES}

print("\nepisodes | max |Q_MC - Q_VI| (mean ±95% CI) | same policy as VI")
for c in CK:
    e = [max(abs(r[c][k] - Q_vi[k]) for k in Q_vi) for r in runs]
    print(f"{c:8} | {st.mean(e):.2f} ±{1.96*st.stdev(e)/RUNS**.5:.2f}                    | {sum(greedy(r[c]) == pol_vi for r in runs)}/{RUNS}")

print("\nQ-table after 5000 episodes (mean of runs)    MC     VI")
for k in Q_vi:
    print(f"  {k[0]:5} {k[1]:5}                             {st.mean(r[5000][k] for r in runs):5.2f}  {Q_vi[k]:5.2f}")

rng = random.Random(0); pol = greedy(runs[0][5000])
print(f"\nValidation, avg return from Fresh: random {policy_return(lambda s: rng.choice(ACTIONS), rng):.2f} | "
      f"learned {policy_return(lambda s: pol[s], rng):.2f} | VI {V_vi['Fresh']:.2f}")