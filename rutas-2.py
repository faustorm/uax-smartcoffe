import networkx as nx

# Crear red de SmartCoffee
G = nx.Graph()

# Nodos: C1, C2, C3 (cafeterías), D1-D5 (clientes)
ubicaciones = ['C1', 'C2', 'C3', 'D1', 'D2', 'D3', 'D4', 'D5']

# Añadir rutas con distancias (km)
rutas = [
    ('C1', 'D1', 2), ('C1', 'D2', 5), ('C1', 'C2', 3),
    ('C2', 'D3', 1), ('C2', 'D4', 4), ('C2', 'C3', 6),
    ('C3', 'D4', 2), ('C3', 'D5', 3),
    ('D1', 'D2', 2), ('D3', 'D4', 2), ('D4', 'D5', 1)
]

for origen, destino, km in rutas:
    G.add_edge(origen, destino, weight=km)

# Calcular todas las distancias
distancias = dict(nx.floyd_warshall(G, weight='weight'))

# ¿Qué cafetería está más cerca de cada cliente?
clientes = ['D1', 'D2', 'D3', 'D4', 'D5']
cafeterias = ['C1', 'C2', 'C3']

print("ASIGNACIÓN ÓPTIMA:")
for cliente in clientes:
    mejor_cafe = min(cafeterias, key=lambda c: distancias[cliente][c])
    distancia = distancias[cliente][mejor_cafe]
    print(f"{cliente} → {mejor_cafe} ({distancia:.1f} km)")
