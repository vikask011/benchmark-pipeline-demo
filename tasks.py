import random
import time
import math

SIZES = {
    "small":  {"n": 10000,  "matrix": 50,  "sleep": 0.1, "neurons": 200},
    "medium": {"n": 50000,  "matrix": 100, "sleep": 0.3, "neurons": 500},
    "large":  {"n": 100000, "matrix": 150, "sleep": 0.5, "neurons": 1000},
}

def run_task(task, size):
    s = SIZES.get(size, SIZES["medium"])

    if task == "sort":
        arr = [random.randint(0, 100000) for _ in range(s["n"])]
        arr.sort()

    elif task == "matrix":
        n = s["matrix"]
        A = [[random.random() for _ in range(n)] for _ in range(n)]
        B = [[random.random() for _ in range(n)] for _ in range(n)]
        result = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                for k in range(n):
                    result[i][j] += A[i][k] * B[k][j]

    elif task == "network_sim":
        # Mock integrate-and-fire network — mimics NEST hpc_benchmark structure
        # Refractory period prevents unrealistic spike rates at larger scales
        num_neurons = s["neurons"]
        dt = 0.1        # ms timestep
        t_end = 100.0   # ms simulation time
        tau = 20.0      # membrane time constant (ms)
        V_thresh = -55.0
        V_reset = -70.0
        t_ref = 2.0     # refractory period (ms)

        V = [random.uniform(-70, -50) for _ in range(num_neurons)]
        spikes = [0] * num_neurons
        refractory = [0.0] * num_neurons  # remaining refractory time per neuron

        t = 0.0
        while t < t_end:
            for i in range(num_neurons):
                if refractory[i] > 0:
                    refractory[i] -= dt
                    V[i] = V_reset
                    continue
                I = random.gauss(1.5, 0.5)  # noisy input current
                dV = (-V[i] + I * 10) / tau * dt
                V[i] += dV
                if V[i] >= V_thresh:
                    spikes[i] += 1
                    V[i] = V_reset
                    refractory[i] = t_ref  # enter refractory period
            t += dt

    elif task == "sleep":
        time.sleep(s["sleep"])