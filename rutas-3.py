# smartcoffee_graph.py
import sqlite3
import networkx as nx
import matplotlib.pyplot as plt

DB = "smartcoffee.db"

def load_graph(conn):
    """Carga el grafo desde la BD de SmartCoffee"""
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
    """Calcula posiciones para visualización"""
    if id_to_pos and len(id_to_pos) == G.number_of_nodes():
        return id_to_pos
    return nx.spring_layout(G, seed=42)

# ============================================================================
# DIJKSTRA: Camino más corto desde UN origen
# ============================================================================
def dijkstra_demo(G, id_to_name, origen, destino):
    """
    Usa Dijkstra para encontrar el camino más corto desde un origen a un destino.
    Complejidad: O(E log V)
    """
    print("\n" + "="*70)
    print("🔹 DIJKSTRA: Camino más corto desde un origen")
    print("="*70)
    
    try:
        # Camino óptimo
        camino = nx.dijkstra_path(G, origen, destino, weight="weight")
        distancia = nx.dijkstra_path_length(G, origen, destino, weight="weight")
        
        # Mostrar resultado
        camino_nombres = [id_to_name.get(n, str(n)) for n in camino]
        print(f"📍 Origen: {id_to_name[origen]} (ID={origen})")
        print(f"🎯 Destino: {id_to_name[destino]} (ID={destino})")
        print(f"🛣️  Ruta: {' → '.join(camino_nombres)}")
        print(f"📏 Distancia: {distancia} km")
        
        return camino, distancia
        
    except nx.NetworkXNoPath:
        print(f"❌ No hay camino entre {id_to_name[origen]} y {id_to_name[destino]}")
        return None, None

# ============================================================================
# DIJKSTRA: Desde MÚLTIPLES cafeterías (encontrar la más cercana)
# ============================================================================
def dijkstra_multiple_origins(G, id_to_name, cafeterias, destino):
    """
    Ejecuta Dijkstra desde cada cafetería para encontrar la más cercana al destino.
    Útil cuando tienes varias cafeterías y quieres saber cuál envía el pedido.
    """
    print("\n" + "="*70)
    print("🔹 DIJKSTRA MÚLTIPLE: ¿Qué cafetería está más cerca?")
    print("="*70)
    
    mejor_cafeteria = None
    mejor_distancia = float('inf')
    mejor_camino = None
    
    print(f"🎯 Cliente destino: {id_to_name[destino]} (ID={destino})\n")
    
    for cafeteria in cafeterias:
        try:
            distancia = nx.dijkstra_path_length(G, cafeteria, destino, weight="weight")
            camino = nx.dijkstra_path(G, cafeteria, destino, weight="weight")
            
            print(f"  📍 {id_to_name[cafeteria]} → {id_to_name[destino]}: {distancia} km")
            
            if distancia < mejor_distancia:
                mejor_distancia = distancia
                mejor_cafeteria = cafeteria
                mejor_camino = camino
                
        except nx.NetworkXNoPath:
            print(f"  ❌ {id_to_name[cafeteria]} → {id_to_name[destino]}: Sin ruta")
    
    if mejor_cafeteria:
        print(f"\n✅ MEJOR OPCIÓN: {id_to_name[mejor_cafeteria]} ({mejor_distancia} km)")
        return mejor_cafeteria, mejor_camino, mejor_distancia
    else:
        print("\n❌ Ninguna cafetería tiene ruta al destino")
        return None, None, None

# ============================================================================
# FLOYD-WARSHALL: Todas las distancias entre todos los pares
# ============================================================================
def floyd_warshall_demo(G, id_to_name, id_to_type):
    """
    Calcula TODAS las distancias mínimas entre todos los pares de nodos.
    Complejidad: O(V³)
    Útil cuando necesitas consultar muchas rutas diferentes.
    """
    print("\n" + "="*70)
    print("🔹 FLOYD-WARSHALL: Todas las distancias precalculadas")
    print("="*70)
    
    # Calcular matriz de distancias
    distancias = dict(nx.floyd_warshall(G, weight='weight'))
    
    # Separar cafeterías y clientes
    cafeterias = [n for n in G.nodes if id_to_type.get(n) == "cafeteria"]
    clientes = [n for n in G.nodes if id_to_type.get(n) == "cliente"]
    
    print(f"\n📊 Matriz de distancias (cafeterías → clientes):")
    print(f"\nCafeterías: {[id_to_name[c] for c in cafeterias]}")
    print(f"Clientes: {[id_to_name[c] for c in clientes]}\n")
    
    # Crear tabla
    print(f"{'':20}", end="")
    for cliente in clientes:
        print(f"{id_to_name[cliente]:>12}", end="")
    print()
    print("-" * (20 + 12 * len(clientes)))
    
    for cafeteria in cafeterias:
        print(f"{id_to_name[cafeteria]:20}", end="")
        for cliente in clientes:
            try:
                dist = distancias[cafeteria][cliente]
                if dist == float('inf'):
                    print(f"{'∞':>12}", end="")
                else:
                    print(f"{dist:>11.1f}km", end="")
            except KeyError:
                print(f"{'N/A':>12}", end="")
        print()
    
    # Asignación óptima: para cada cliente, ¿qué cafetería está más cerca?
    print(f"\n✅ ASIGNACIÓN ÓPTIMA (cada cliente → cafetería más cercana):")
    asignaciones = {}
    
    for cliente in clientes:
        mejor_cafe = None
        mejor_dist = float('inf')
        
        for cafeteria in cafeterias:
            try:
                dist = distancias[cafeteria][cliente]
                if dist < mejor_dist:
                    mejor_dist = dist
                    mejor_cafe = cafeteria
            except KeyError:
                continue
        
        if mejor_cafe:
            asignaciones[cliente] = (mejor_cafe, mejor_dist)
            print(f"  {id_to_name[cliente]:15} → {id_to_name[mejor_cafe]:20} ({mejor_dist:.1f} km)")
    
    return distancias, asignaciones

# ============================================================================
# COMPARATIVA: Dijkstra vs Floyd-Warshall
# ============================================================================
def comparar_algoritmos(G, id_to_name, cafeterias, clientes):
    """
    Muestra cuándo usar cada algoritmo
    """
    print("\n" + "="*70)
    print("🔹 COMPARATIVA: ¿Cuándo usar cada algoritmo?")
    print("="*70)
    
    V = G.number_of_nodes()
    E = G.number_of_edges()
    
    print(f"\n📊 Información del grafo:")
    print(f"  Nodos (V): {V}")
    print(f"  Aristas (E): {E}")
    print(f"  Cafeterías: {len(cafeterias)}")
    print(f"  Clientes: {len(clientes)}")
    
    print(f"\n⚡ Complejidades:")
    print(f"  Dijkstra (1 origen):     O(E log V) ≈ O({E} log {V}) ≈ {E * V} operaciones")
    print(f"  Dijkstra ({len(cafeterias)} orígenes): {len(cafeterias)} × O(E log V) ≈ {len(cafeterias) * E * V} operaciones")
    print(f"  Floyd-Warshall:          O(V³) = {V}³ = {V**3} operaciones")
    
    print(f"\n💡 Recomendación:")
    if V < 100:
        print(f"  ✅ Grafo pequeño (V={V}): Floyd-Warshall es buena opción")
        print(f"     Una sola ejecución y luego consultas instantáneas")
    else:
        print(f"  ✅ Grafo grande (V={V}): Mejor usar Dijkstra según necesidad")
        print(f"     Floyd-Warshall sería V³ = {V**3:,} operaciones")
    
    if len(cafeterias) * len(clientes) > 10:
        print(f"  ✅ Muchas consultas posibles ({len(cafeterias)}×{len(clientes)}={len(cafeterias)*len(clientes)})")
        print(f"     Floyd-Warshall precalcula todo y luego consultas en O(1)")

# ============================================================================
# VISUALIZACIÓN
# ============================================================================
def visualizar_grafo(G, id_to_name, id_to_type, id_to_pos, camino=None, titulo="Mapa de Rutas"):
    """Visualiza el grafo con opción de resaltar un camino"""
    
    pos = compute_layout(G, id_to_pos)
    
    # Colorear por tipo
    cafes = [n for n in G.nodes if id_to_type.get(n) == "cafeteria"]
    clientes = [n for n in G.nodes if id_to_type.get(n) == "cliente"]
    
    plt.figure(figsize=(10, 7))
    
    # Nodos
    nx.draw_networkx_nodes(G, pos, nodelist=cafes, node_color="#4C9AFF", 
                          node_size=800, label="Cafeterías")
    nx.draw_networkx_nodes(G, pos, nodelist=clientes, node_color="#B5E48C", 
                          node_size=600, label="Clientes")
    
    # Etiquetas
    labels = {n: id_to_name.get(n, str(n)) for n in G.nodes}
    nx.draw_networkx_labels(G, pos, labels=labels, font_size=9, font_weight='bold')
    
    # Aristas base
    nx.draw_networkx_edges(G, pos, edge_color="#CCCCCC", arrows=True, 
                          arrowsize=15, width=1.5, alpha=0.5)
    
    # Resaltar camino si existe
    if camino:
        path_edges = list(zip(camino, camino[1:]))
        nx.draw_networkx_edges(G, pos, edgelist=path_edges, 
                              edge_color="#FF6B6B", width=4.0, 
                              arrows=True, arrowsize=20, alpha=0.9)
        nx.draw_networkx_nodes(G, pos, nodelist=camino, 
                              node_color="#FFA94D", node_size=900, 
                              edgecolors='#FF6B6B', linewidths=3)
    
    # Pesos
    edge_labels = {(u, v): f"{d['weight']:.1f}km" for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=7)
    
    plt.title(titulo, fontsize=14, fontweight='bold')
    plt.legend(loc="best", fontsize=10)
    plt.axis('off')
    plt.tight_layout()
    plt.show()

# ============================================================================
# MAIN
# ============================================================================
def main():
    conn = sqlite3.connect(DB)
    
    # Cargar grafo
    G, id_to_name, id_to_type, id_to_pos = load_graph(conn)
    
    # Identificar cafeterías y clientes
    cafeterias = [n for n in G.nodes if id_to_type.get(n) == "cafeteria"]
    clientes = [n for n in G.nodes if id_to_type.get(n) == "cliente"]
    
    print("\n" + "="*70)
    print("☕ SMARTCOFFEE DELIVERY - SISTEMA DE RUTAS")
    print("="*70)
    print(f"\n📍 Ubicaciones cargadas:")
    print(f"   Cafeterías: {len(cafeterias)} → {[id_to_name[c] for c in cafeterias]}")
    print(f"   Clientes: {len(clientes)} → {[id_to_name[c] for c in clientes]}")
    
    # ========================================================================
    # DEMO 1: DIJKSTRA simple (1 origen → 1 destino)
    # ========================================================================
    if cafeterias and clientes:
        origen = cafeterias[0]
        destino = clientes[0]
        
        camino, distancia = dijkstra_demo(G, id_to_name, origen, destino)
        
        if camino:
            visualizar_grafo(G, id_to_name, id_to_type, id_to_pos, camino,
                           f"Dijkstra: {id_to_name[origen]} → {id_to_name[destino]} ({distancia:.1f}km)")
    
    # ========================================================================
    # DEMO 2: DIJKSTRA múltiple (varias cafeterías → 1 cliente)
    # ========================================================================
    if len(cafeterias) > 1 and clientes:
        destino = clientes[-1]  # Último cliente
        mejor_cafe, mejor_camino, mejor_dist = dijkstra_multiple_origins(
            G, id_to_name, cafeterias, destino
        )
        
        if mejor_camino:
            visualizar_grafo(G, id_to_name, id_to_type, id_to_pos, mejor_camino,
                           f"Mejor cafetería para {id_to_name[destino]}: {id_to_name[mejor_cafe]} ({mejor_dist:.1f}km)")
    
    # ========================================================================
    # DEMO 3: FLOYD-WARSHALL (todas las distancias)
    # ========================================================================
    distancias, asignaciones = floyd_warshall_demo(G, id_to_name, id_to_type)
    
    # ========================================================================
    # DEMO 4: COMPARATIVA
    # ========================================================================
    comparar_algoritmos(G, id_to_name, cafeterias, clientes)
    
    conn.close()

if __name__ == "__main__":
    main()
