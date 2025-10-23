# smartcoffee_graph.py
import sqlite3
import networkx as nx
import matplotlib.pyplot as plt

DB = "smartcoffee.db"

def load_graph(conn):
    G = nx.DiGraph()

    # 1) Cargar ubicaciones (nodos) con atributos
    id_to_name = {}
    id_to_type = {}
    id_to_pos = {}  # (lon, lat) para dibujar
    for row in conn.execute("SELECT id, nombre, tipo, lat, lon FROM ubicaciones"):
        uid, nombre, tipo, lat, lon = row
        id_to_name[uid] = nombre
        id_to_type[uid] = tipo
        G.add_node(uid, nombre=nombre, tipo=tipo, lat=lat, lon=lon)
        if lat is not None and lon is not None:
            id_to_pos[uid] = (lon, lat)  # x=lon, y=lat

    # 2) Cargar rutas (aristas) con peso
    for o, d, dist in conn.execute("SELECT origen, destino, distancia FROM rutas"):
        G.add_edge(o, d, weight=dist)

    return G, id_to_name, id_to_type, id_to_pos

def compute_layout(G, id_to_pos):
    # Si hay coordenadas, úsalas; si no, usa spring_layout
    if id_to_pos and len(id_to_pos) == G.number_of_nodes():
        return id_to_pos
    return nx.spring_layout(G, seed=42)

def main(origen=1, destino=5):
    conn = sqlite3.connect(DB)

    G, id_to_name, id_to_type, id_to_pos = load_graph(conn)
    #print("Nodos:", list(G.nodes(data=True)))
    #print("Aristas:", list(G.edges(data=True)))

    pos = compute_layout(G, id_to_pos)

    # Colorear por tipo (opcional)
    cafes = [n for n in G.nodes if G.nodes[n].get("tipo") == "cafeteria"]
    clientes = [n for n in G.nodes if G.nodes[n].get("tipo") == "cliente"]

    plt.figure(figsize=(8, 6))

    # Nodos
    nx.draw_networkx_nodes(G, pos, nodelist=cafes, node_color="#4C9AFF", node_size=700, label="Cafeterías")
    nx.draw_networkx_nodes(G, pos, nodelist=clientes, node_color="#B5E48C", node_size=600, label="Clientes")

    # Etiquetas (usar nombres)
    labels = {n: id_to_name.get(n, str(n)) for n in G.nodes}
    nx.draw_networkx_labels(G, pos, labels=labels, font_size=9)

    # Aristas y pesos
    nx.draw_networkx_edges(G, pos, edge_color="#999999", arrows=True, arrowsize=15, width=1.5)
    edge_labels = {(u, v): f"{d['weight']} km" for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=8)
    origins = [1, 10] #ids de cafeterias

    # Camino óptimo con Dijkstra
    try:
        minimum_distance = 0
        for origin in origins:
            print(origin, destino)
            distancia = nx.shortest_path_length(G, origen, destino, weight="weight")
            if minimum_distance == 0 or distancia < minimum_distance:
                minimum_distance = distancia
                origen = origin
            print(distancia)
        camino = nx.shortest_path(G, origen, destino, weight="weight")
        distancia = nx.shortest_path_length(G, origen, destino, weight="weight")

        # Resaltar el camino
        path_edges = list(zip(camino, camino[1:]))
        nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color="#FF6B6B", width=3.0, arrows=True, arrowsize=18)

        # Resaltar nodos del camino
        nx.draw_networkx_nodes(G, pos, nodelist=camino, node_color="#FFA94D", node_size=750)

        # Mostrar en consola con nombres
        camino_nombres = [id_to_name.get(n, str(n)) for n in camino]
        print(f"Ruta óptima (IDs): {camino}  | Distancia: {distancia} km")
        print(f"Ruta óptima (Nombres): {' -> '.join(camino_nombres)}  | Distancia: {distancia} km")

        plt.title(f"Mapa de Rutas — Camino óptimo {labels.get(origen)} → {labels.get(destino)} ({distancia} km)")
    except nx.NetworkXNoPath:
        print(f"No hay camino de {origen} a {destino}.")
        plt.title(f"Mapa de Rutas — Sin camino {labels.get(origen)} → {labels.get(destino)}")

    plt.legend(loc="best")
    plt.tight_layout()
    plt.show()
    conn.close()

if __name__ == "__main__":
    # Cambia origen/destino si quieres probar otros
    origen = 1  # SmartCoffee Central
    destino = int(input("Ingresa el ID del cliente destino (2-10): "))
    main(origen=10, destino=destino)
