"""Sokak ağı üzerinde yürüme mesafesi. İnternet veya dosya kullanmaz."""
import networkx as nx
import numpy as np
import shapely
from scipy.spatial import cKDTree
from shapely.geometry import Polygon


class WalkNetwork:
    """Metrik koordinatlı bir sokak grafiği (düğümlerde x, y; kenarlarda length)."""

    def __init__(self, graph):
        graph = nx.Graph(graph.to_undirected())  # yaya iki yönde de yürür
        # Ana ağdan kopuk küçük parçalar noktaları yanlış yere bağlamasın
        self.graph = graph.subgraph(max(nx.connected_components(graph), key=len)).copy()
        self.nodes = list(self.graph.nodes)
        self.xy = np.array([(self.graph.nodes[n]["x"], self.graph.nodes[n]["y"]) for n in self.nodes])
        self.tree = cKDTree(self.xy)
        self._index = {n: i for i, n in enumerate(self.nodes)}

    def snap(self, xy):
        """Her nokta için en yakın düğüm ve oraya olan uzaklık."""
        dist, idx = self.tree.query(np.asarray(xy, dtype=float).reshape(-1, 2))
        return [self.nodes[i] for i in idx], dist

    def reach(self, node, offset, cutoff):
        """Başlangıçtan cutoff metre içinde yürünebilen düğümler ve mesafeleri."""
        if offset > cutoff:
            return {}
        lengths = nx.single_source_dijkstra_path_length(self.graph, node, cutoff - offset, weight="length")
        return {n: d + offset for n, d in lengths.items()}

    def nearest_target(self, origins_xy, targets_xy):
        """Her başlangıç için en yakın hedefe yürüme mesafesi ve hedefin sırası."""
        t_nodes, t_off = self.snap(targets_xy)
        graph = self.graph.copy()
        source = "__kaynak__"
        graph.add_node(source)
        for i, (node, off) in enumerate(zip(t_nodes, t_off)):
            if not graph.has_edge(source, node) or off < graph[source][node]["length"]:
                graph.add_edge(source, node, length=float(off), target=i)
        lengths, paths = nx.single_source_dijkstra(graph, source, weight="length")
        o_nodes, o_off = self.snap(origins_xy)
        distance = np.array([lengths[n] + off for n, off in zip(o_nodes, o_off)])
        index = [graph[source][paths[n][1]]["target"] for n in o_nodes]
        return distance, index

    def area(self, reached, width=30):
        """Yürünebilen sokakların kapladığı alan (haritada göstermek için)."""
        edges = [(a, b) for a, b in self.graph.subgraph(reached).edges if a != b]
        if not edges:
            return None
        # Çizgileri tek tek değil topluca üretip tamponlar, sonra birleştirir. Sonuç eski
        # "önce çizgileri birleştir, sonra tamponla" yöntemiyle aynı şekil; 10-15 dk gibi geniş
        # alanlarda 10 kat kadar hızlı (binlerce küçük çizgiyi düğümleme yavaştı).
        start = np.fromiter((self._index[a] for a, _ in edges), dtype=int, count=len(edges))
        end = np.fromiter((self._index[b] for _, b in edges), dtype=int, count=len(edges))
        lines = shapely.linestrings(np.stack([self.xy[start], self.xy[end]], axis=1))
        shape = shapely.union_all(shapely.buffer(lines, width, quad_segs=2))
        if shape.geom_type == "MultiPolygon":
            shape = max(shape.geoms, key=lambda p: p.area)
        return Polygon(shape.exterior).simplify(12)

    def xy_of(self, node):
        return self.graph.nodes[node]["x"], self.graph.nodes[node]["y"]


def by_node(snapped):
    """snap çıktısını düğüme göre gruplar; her aday için tüm hedefleri taramamak için."""
    index = {}
    for i, (node, offset) in enumerate(zip(*snapped)):
        index.setdefault(node, []).append((i, offset))
    return index


def within_walk(reached, targets, radius):
    """Hedeflerden (by_node çıktısı) hangileri yürüme yarıçapında? Sıralarını döndürür."""
    return sorted(i for node, distance in reached.items()
                  for i, offset in targets.get(node, ()) if distance + offset <= radius)
