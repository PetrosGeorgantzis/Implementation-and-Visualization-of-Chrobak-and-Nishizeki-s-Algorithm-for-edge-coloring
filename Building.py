import random # Χρησιμοποιείται για τη δημιουργία της βιβλιοθήκης χρωμάτων
import networkx as nx # Χρησιμοποιείται για τον έλεγχο επιπεδότητας και τη σχεδίαση του γράφου
import matplotlib.pyplot as plt # Χρησιμοποιείται για τη σχεδίαση του γράφου 
from collections import defaultdict # Για χτίσιμο adjacency list και λεξικό βαθμών ανά κόμβο, για γρήγορη πρόσβαση


def detect_file_format(filename):
    has_edges = False
    has_coords = False
    with open(filename, "r") as f:
        for line in f:
            parts = line.strip().split()
            if not parts:  # κενή γραμμή
                continue
            if len(parts) == 2:
                has_edges = True
            elif len(parts) == 3:
                has_coords = True
            else:
                raise ValueError(f"❌ Μη αναγνωρίσιμη γραμμή: {line.strip()}")

    if has_coords:
        return "edges_and_coords"
    elif has_edges:
        return "edges_only"
    else:
        return "unknown"

def read_graph_from_file(filename):
    edges = []
    nodes = {}

    with open(filename, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    # Διαχωρισμός ακμών από κόμβους
    reading_edges = True
    for line in lines:
        line = line.strip()
        if not line:
            reading_edges = False  # Όταν φτάσουμε σε κενή γραμμή, αλλάζουμε σε κόμβους
            continue

        parts = line.split()
        if reading_edges:
            edges.append((int(parts[0]), int(parts[1])))
        else:
            nodes[int(parts[0])] = (float(parts[1]), float(parts[2]))
    print("Total Edges: ", len(edges))
    print("Total Nodes: ",len(nodes))
    return edges, nodes




def is_graph_planar(edges):
    """
    Ελέγχει αν ένας γράφος είναι επίπεδος (planar).

    :param edges: Λίστα από ακμές [(u, v), ...]
    :return: True αν είναι επίπεδος, αλλιώς False
    """
    
    G = nx.Graph()
    G.add_edges_from(edges)
    
    # Χρήση της συνάρτησης check_planarity από τη Networkx
    is_planar, _ = nx.check_planarity(G)
    
    if is_planar:
        print ("✅ Ο γράφος είναι planar")
    else:
        print ("❌ Ο γράφος ΔΕΝ είναι planar")
    return is_planar




def max_degree_info(edges):
    """
    Υπολογίζει τον μέγιστο βαθμό κορυφής Δ(G) και ελέγχει αν 9 <= Δ(G) < 19.

    :param edges: Λίστα από ακμές [(u, v), ...]
    :return: Τιμή του Δ(G) και σχετική πληροφόρηση (τυπώνει αυτόματα)
    """
    degree_count = {}

    # Υπολογισμός βαθμού για κάθε κόμβο
    for u, v in edges:
        degree_count[u] = degree_count.get(u, 0) + 1
        degree_count[v] = degree_count.get(v, 0) + 1

    # Υπολογισμός του μέγιστου βαθμού κορυφής Δ(G)
    delta_G = max(degree_count.values())

    # Έλεγχος της συνθήκης 9 <= Δ(G) < 19
    if 9 <= delta_G <= 19:
        status = f"✅ Ο γράφος ικανοποιεί την ανισότητα 9 ≤ Δ(G) <= 19 με Δ(G) = {delta_G}."
    else:
        status = f"❌ Ο γράφος έχει Δ(G) = {delta_G} και ΔΕΝ ικανοποιεί την ανισότητα 9 ≤ Δ(G) <= 19."

    print(status)  # Εκτυπώνουμε άμεσα το μήνυμα
    return delta_G




def draw_graph(edges, nodes):
    """
    Σχεδιάζει τον γράφο χρησιμοποιώντας τη βιβλιοθήκη matplotlib.
    Xρησιμοποιεί τις ακμές και τις συντεταγμένες των κόμβων.

    :param edges: Λίστα από ακμές [(u, v), ...]
    :param nodes: Λεξικό {node: (x, y)}
    """

    G = nx.Graph()
    
    # Προσθήκη όλων των κόμβων, ακόμα και αν δεν έχουν ακμές
    G.add_nodes_from(nodes.keys())

    # Προσθήκη των ακμών
    G.add_edges_from(edges)

    # Χρήση των συντεταγμένων των κόμβων
    pos = {node: (x, y) for node, (x, y) in nodes.items()}

    #plt.figure(figsize=(10, 10))
    plt.figure(figsize=(15, 10))
    nx.draw(G, pos, with_labels=True, node_color='lightblue', edge_color='gray', node_size=500, font_size=10)
    plt.show()




def generate_color_library(delta_G):
    """
    Δημιουργεί μια βιβλιοθήκη με Δ(G) χρώματα, χωρίς διπλοεγγραφές.
    :param delta_G: Ο μέγιστος βαθμός του γράφου (Δ(G))
    :return: dict {i -> hex_color} με κλειδιά από το 1 έως και το delta_G.
    """
    color_library = {}
    used = set()
    for i in range(1, delta_G + 1):
        while True:
            c = "#{:02x}{:02x}{:02x}".format(
                random.randint(0, 255),
                random.randint(0, 255),
                random.randint(0, 255)
            )
            if c not in used:
                used.add(c)
                color_library[i] = c
                break

    print(f"✅ Δημιουργήθηκαν {delta_G} διαφορετικά χρώματα\n")
    return color_library


def draw_graph_colored(edges, nodes, final_coloring, color_library):
    """
    Σχεδιάζει τον χρωματισμένο γράφο χρησιμοποιώντας τη matplotlib,
    όπου οι ακμές έχουν τα χρώματα που ορίζει το final_coloring με βάση τη color_library.
    
    :param edges: Λίστα ακμών [(u, v), ...]
    :param nodes: Λεξικό {node: (x, y)} με τις συντεταγμένες των κόμβων
    :param final_coloring: Λεξικό { (u, v): color_key } όπου (u, v) είναι ακμή (ως sorted tuple)
    :param color_library: Λεξικό { color_key: hex_color } που αντιστοιχεί κάθε αριθμό στο αντίστοιχο hex χρώμα
    """
    # Δημιουργούμε αντικείμενο γράφου
    G = nx.Graph()
    
    # Προσθέτουμε όλους τους κόμβους (Και αυτούς που δεν έχουν ακμές)
    G.add_nodes_from(nodes.keys())
    
    # Προσθέτουμε τις ακμές
    G.add_edges_from(edges)
    
    # Χρησιμοποιούμε το nodes για τις συντεταγμένες των κόμβων
    pos = {node: (x, y) for node, (x, y) in nodes.items()}
    
    # Εξάγουμε τα χρώματα για κάθε ακμή με βάση το final_coloring.
    # Σημειώνουμε ότι, για κάθε ακμή (u, v), δημιουργούμε το sorted tuple ώστε να ταιριάζει με τα κλειδιά στο final_coloring.
    edge_colors = []
    for u, v in G.edges():
        key = tuple(sorted((u, v)))
        if key in final_coloring:
            color_key = final_coloring[key]
            # Παίρνουμε το αντίστοιχο hex χρώμα από τη color_library, σε περίπτωση που δεν βρεθεί, χρησιμοποιούμε το default "white"
            hex_color = color_library.get(color_key, "white")
        else:
            hex_color = "white"
        edge_colors.append(hex_color)
    
    #plt.figure(figsize=(10, 10))
    plt.figure(figsize=(15, 10))
    
    nx.draw(
        G, pos, 
        with_labels=True, 
        node_color='lightblue', 
        edge_color=edge_colors, 
        node_size=500, 
        font_size=10, 
        width=5 # Πάχος ακμών
    )

    plt.title("Γράφος με χρωματισμένες ακμές")
    plt.show()



   
    
def validate_edge_coloring(edges, nodes, final_coloring):
    """
    Ελέγχει αν ακμές που συντρέχουν στην ίδια κορυφή ΔΕΝ έχουν το ίδιο χρώμα.
    Αν βρεθεί ακμή με το ίδιο χρώμα που συντρέχει στην ίδια κορυφή, 
    σηκώνει εξαίρεση με αντίστοιχο μήνυμα λάθους.
    """
    
    num_colored_edges = len(final_coloring)
    print("Αριθμός χρωματισμένων ακμών:", num_colored_edges)
    print("Αριθμός Συνόλου ακμών:", len(edges))
    
    if len(final_coloring) != len(edges):
        raise ValueError(f"Λάθος: Αριθμός χρωματισμένων ακμών {len(final_coloring)} σε σύνολο ακμών {len(edges)}.")
        
    # Λεξικό: vertex -> set με τα χρώματα που έχουν ήδη συναντηθεί στις ακμές που συνδέονται με αυτόν τον κόμβο.  
    vertex_colors = defaultdict(set)
    
    conflicts = []

    for (u, v), color in final_coloring.items():
        for vertex in (u, v):
            if color in vertex_colors[vertex]:
                conflicts.append(f" Η κορυφή {vertex} έχει επαναλαμβανόμενο χρώμα {color}")
            vertex_colors[vertex].add(color)

    if conflicts:
        print("❌ Λάθος: Βρέθηκαν συγκρούσεις:")
        for c in conflicts:
            print("  -", c)
    else:
        print("✅ Ο έγχρωμος χρωματισμός είναι έγκυρος. Δεν υπάρχουν ακμές που συντρέχουν με το ίδιο χρώμα.")
        
        
        

def process_graph_file(input_filename):
    """
    Διαβάζει ακμές από το αρχείο input_filename (π.χ. "filename.txt"),
    δημιουργεί γράφο και, αν ο γράφος είναι planar, υπολογίζει τις συντεταγμένες των
    κορυφών χρησιμοποιώντας planar layout. Στη συνέχεια, δημιουργεί ένα νέο αρχείο
    με όνομα όπου αντικαθίσταται το ".txt" με "withvertices.txt". Σε αυτόν το αρχείο,
    αποθηκεύονται πρώτα όλες οι ακμές (μία ακμή ανά γραμμή), μετά αφήνεται μία κενή γραμμή
    και κατόπιν αποθηκεύονται οι κορυφές μαζί με τις συντεταγμένες τους σε μορφή:
           node x y
    
    Χρησιμοποιείται spring embedding της Networx που είναι ένας αλγόριθμος οπτικοποίησης γράφων που προσομοιώνει φυσικές δυνάμεις μεταξύ των κόμβων.
    Διαμορφώσιμοι Παράμετροι:

        k: Ελέγχει την απόσταση μεταξύ κόμβων.

        iterations: Αριθμός επαναλήψεων για βελτιστοποίηση.

        seed: Για αναπαραγώγιμα αποτελέσματα.
    
    """
    # Διάβασμα ακμών από το αρχείο
    edges = []
    with open(input_filename, "r") as f:
        for line in f:
            # Προϋποθέτουμε ότι κάθε γραμμή περιέχει δύο ακέραιους αριθμούς διαχωρισμένους με κενά.
            u, v = map(int, line.strip().split())
            edges.append((u, v))
    
    # Δημιουργία γράφου και προσθήκη ακμών
    G = nx.Graph()
    G.add_edges_from(edges)
    
    # Έλεγχος αν ο γράφος είναι planar
    is_planar, embedding = nx.check_planarity(G)
    if not is_planar:
        print("Ο γράφος ΔΕΝ είναι planar!")
        return  # Διακόπτουμε τη λειτουργία εάν ο γράφος δεν είναι planar.
    
    # Δημιουργία συντεταγμένων με βάση planar layout (scale=100 για συντεταγμένες μεταξύ 0-100)
    pos = nx.planar_layout(G, scale=1000)
    
    # Καθορισμός του ονόματος του νέου αρχείου
    output_filename = input_filename.replace(".txt", "_withvertices.txt")
    
    # Εγγραφή στο νέο αρχείο: πρώτα τις ακμές, μετά κενή γραμμή και τέλος τις κορυφές με συντεταγμένες.
    with open(output_filename, "w") as f_out:
        # Εγγραφή ακμών: κάθε ακμή ως "u v" σε κάθε γραμμή
        for u, v in edges:
            f_out.write(f"{u} {v}\n")
        
        # Κενή γραμμή για διάκριση μεταξύ ακμών και κορυφών
        f_out.write("\n")
        
        # Εγγραφή κορυφών: κάθε κορυφή ως "node x y" σε κάθε γραμμή, με δύο δεκαδικά ψηφία για τις συντεταγμένες
        for node in sorted(pos):
            x, y = pos[node]
            f_out.write(f"{node} {x:.2f} {y:.2f}\n")
    
    print(f"Το αρχείο αποθηκεύτηκε ως: {output_filename}")
    
    # Προαιρετική οπτικοποίηση του γράφου
    nx.draw(G, pos, with_labels=True, node_size=50)
    plt.show()



def build_graph_structures(edges):
    """
    Δημιουργεί neighbors και degree όπως περιγράφεται στο άρθρο πριν το βήμα (2).
    Ενότητα 5, πριν από Stage 1.
    """
    neighbors = defaultdict(set)
    degree = defaultdict(int)
    for u, v in edges:
        neighbors[u].add(v)
        neighbors[v].add(u)
        degree[u] += 1
        degree[v] += 1
    return neighbors, degree


def edge_key(u, v):
    """Κανονικό κλειδί για μη κατευθυνόμενη ακμή."""
    return (u, v) if u <= v else (v, u)



def deg_star(node, exclude, neighbors, degree, delta_G):
    """
    Υπολογίζει deg*(node) σύμφωνα με τον ορισμό στην Ενότητα 2:
    αριθμός γειτόνων βαθμού Δ(G) εκτός από τον exclude.
    """
    return sum(1 for neigh in neighbors[node]
               if neigh != exclude and degree[neigh] == delta_G)

