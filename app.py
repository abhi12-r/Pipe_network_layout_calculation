import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import networkx as nx

# ------------------ USER INPUT ------------------
LPCD = float(input("Enter LPCD (e.g., 120): "))
return_factor = float(input("Enter return factor (e.g., 0.9): "))
peak_factor = float(input("Enter peak factor (e.g., 3.5): "))
n_manning = float(input("Enter Manning's n (e.g., 0.013): "))

num_pipes = int(input("Enter number of pipes in the network: "))

data = []
for i in range(num_pipes):
    print(f"\nEnter details for Pipe {i+1}:")
    pipe = int(input("Pipe No.: "))
    up = int(input("Upstream Node: "))
    down = int(input("Downstream Node: "))
    upGL = float(input("Upstream GL (m): "))
    downGL = float(input("Downstream GL (m): "))
    pop = int(input("Population: "))
    length = float(input("Length (m): "))
    data.append([pipe, up, down, upGL, downGL, pop, length])

cols = ["Pipe","UpNode","DownNode","UpGL","DownGL","Population","Length"]
df = pd.DataFrame(data, columns=cols)

# ------------------ CALCULATIONS ------------------
# per capita sewage flow (L/s)
q_pc = LPCD * return_factor / 86400  

# average & peak discharges
df["Q_avg_Lps"] = df["Population"] * q_pc
df["Q_peak_Lps"] = df["Q_avg_Lps"] * peak_factor

# slope
df["Slope"] = (df["UpGL"] - df["DownGL"]) / df["Length"]

# Function to find diameter & velocity
def diameter_from_manning(Q, S, n=0.013, v_min=0.6, v_max=3.0):
    if S <= 0:
        return None, None
    for D in range(150, 2000, 50):  # mm, min dia 150 mm
        Dm = D / 1000
        A = np.pi * Dm**2 / 4
        P = np.pi * Dm
        R = A / P
        Qcalc = (1/n) * A * (R**(2/3)) * (S**0.5)  # m³/s
        V = Qcalc / A  # m/s
        if Qcalc >= Q and v_min <= V <= v_max:
            return D, V
    return None, None

# Apply function
df["Dia_mm"], df["Velocity_mps"] = zip(*df.apply(
    lambda x: diameter_from_manning(x["Q_peak_Lps"]/1000, abs(x["Slope"]), n_manning), axis=1
))

# ------------------ OUTPUT ------------------
print("\n--- Sewer Design Results ---")
print(df[["Pipe","Population","Q_peak_Lps","Dia_mm","Slope","Velocity_mps"]])

# ------------------ PLOT NETWORK ------------------
G = nx.DiGraph()
for _, row in df.iterrows():
    G.add_edge(row.UpNode, row.DownNode, pipe=row.Pipe)

pos = nx.spring_layout(G, seed=42)
nx.draw(G, pos, with_labels=True, node_size=700, node_color='lightblue', font_size=8)
labels = { (u,v): f"P{d['pipe']}" for u,v,d in G.edges(data=True)}
nx.draw_networkx_edge_labels(G, pos, edge_labels=labels, font_size=7)
plt.title("Sewer Network Layout")
plt.show()
