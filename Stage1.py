#STAGE 1


import Building as b1
from collections import defaultdict # Για χτίσιμο adjacency list και λεξικό βαθμών ανά κόμβο, για γρήγορη πρόσβαση


def find_reducible_edges(edges, neighbors, degree, delta_G, verbose):
    """
    Βρίσκει το σύνολο των reducible και non-reducible ακμών.
    Ενότητα 5, βήμα (2): Εύρεση του R (reducible edges)
    Χρησιμοποιεί τον ορισμό από την Ενότητα 2 (deg(u) + deg*(v) ≤ Δ(G) ή αντίστροφα).
    Διατηρούμε neighbors & degree για O(|E|) χρόνο.
    """
    reducible = set()
    non_reducible = set()
    for u, v in edges:
        if degree[u] + b1.deg_star(v, u, neighbors, degree, delta_G) <= delta_G:
            reducible.add((v, u))
            if verbose:
                print ("REDUCIBLE (",v,", ",u, "): deg(u)=", degree[u], "deg*(v)=", b1.deg_star(v, u, neighbors, degree, delta_G),
                       " total= ", degree[u]+b1.deg_star(v, u, neighbors, degree, delta_G),
                       "\n\t\t(",v,", ",u, "): deg(v)=", degree[v], "deg*(u)=", b1.deg_star(u, v, neighbors, degree, delta_G),
                       " total = ", degree[v]+b1.deg_star(u, v, neighbors, degree, delta_G))
        elif degree[v] + b1.deg_star(u, v, neighbors, degree, delta_G) <= delta_G:
            reducible.add((u, v))

            if verbose:
                print ("REDUCIBLE (",u,", ",v, "): deg(v)=", degree[v], "deg*(u)=", b1.deg_star(u, v, neighbors, degree, delta_G),
                       " total= ", degree[v]+b1.deg_star(u, v, neighbors, degree, delta_G),
                       "\n\t\t(",u,", ",v, "): deg(u)=", degree[u], "deg*(v)=", b1.deg_star(v, u, neighbors, degree, delta_G),
                       " total = ", degree[u]+b1.deg_star(v, u, neighbors, degree, delta_G))

        else:
            non_reducible.add((u, v))

            if verbose:
                print ("NON REDUCIBLE (",u,", ",v, "): deg(u)=", degree[u], "deg*(v)=", b1.deg_star(v, u, neighbors, degree, delta_G),
                       " total= ", degree[u]+b1.deg_star(v, u, neighbors, degree, delta_G),
                       "\n\t\t(",v,", ",u, "): deg(v)=", degree[v], "deg*(u)=", b1.deg_star(u, v, neighbors, degree, delta_G),
                       " total = ", degree[v]+b1.deg_star(u, v, neighbors, degree, delta_G))

    return reducible, non_reducible




def find_maximal_2_independent_set(reducible_edges, neighbors):
    """
    Εύρεση maximal συνόλου 2-independent ακμών.
    Υλοποιεί conflict_map, αντί για διπλή σάρωση.
    Το conflict_map είναι λεξικό που για κάθε reducible ακμή αναθέτει το σύνολο των άλλων reducible ακμών
    με τις οποίες συγκρούεται (δηλαδή μοιράζονται κορυφή ή είναι σε απόσταση ένα),
    επιτρέποντας τη γρήγορη εξαγωγή ενός 2-independent υποσυνόλου.

    """


    conflict_map = defaultdict(set)

    # Αντιστοίχιση κόμβου -> ακμές
    incident_edges = defaultdict(set)
    for e in reducible_edges:
        u, v = e
        incident_edges[u].add(e)
        incident_edges[v].add(e)

    # Χτίσιμο conflict_map.
    for e in reducible_edges:
        u, v = e
        # direct conflicts (κοινός κόμβος)
        for e2 in incident_edges[u] | incident_edges[v]:
            if e2 != e:
                conflict_map[e].add(e2)
        # distance 2 conflicts (γειτονικοί κόμβοι)
        for w in neighbors[u] | neighbors[v]:
            for e2 in incident_edges[w]:
                if e2 != e:
                    conflict_map[e].add(e2)


    """
    # --- ΕΚΤΥΠΩΣΗ conflict_map ---
    print("\nConflict Map:")
    for edge, conflicts in conflict_map.items():
        print(f"{edge} -> {sorted(conflicts)}")
    """

    # Greedy επιλογή (προτίμηση λίγων conflicts, όπως στο άρθρο)
    selected_edges = set()
    blocked_edges = set()
    for e in sorted(reducible_edges, key=lambda x: len(conflict_map[x])): #Ταξινομεί τις reducible_edges με βάση τον αριθμό συγκρούσεων (len(conflict_map[x])) σε αύξουσα σειρά, ώστε πρώτα να δοκιμάζονται οι «ελαφρύτερες» ακμές
        if e not in blocked_edges:
            selected_edges.add(e)
            blocked_edges.add(e)
            blocked_edges.update(conflict_map[e])

    return selected_edges




def remove_independent_edges(edges_set, ip_set, neighbors, degree):
    """
    Αφαιρεί το σύνολο των 2-independent ακμών Ip από το σύνολο των ακμών E.
    Ενημερώνει neighbors & degree ώστε να διατηρηθεί η O(n) πολυπλοκότητα.
    """
    for u, v in ip_set:
        if (u, v) in edges_set:
            edges_set.remove((u, v))
        elif (v, u) in edges_set:
            edges_set.remove((v, u))
        if v in neighbors[u]:
            neighbors[u].remove(v)
            degree[u] -= 1
        if u in neighbors[v]:
            neighbors[v].remove(u)
            degree[v] -= 1

    return edges_set





def remove_isolated_nodes(nodes_dict, degree):
    """
    Επιστρέφει το σύνολο των κόμβων που έχουν βαθμό τουλάχιστον 1 (δηλ. αφαιρεί τις απομονωμένες κορυφές).
    """
    return {node: coord for node, coord in nodes_dict.items() if degree[node] > 0}




def iterative_graph_reduction(edges, nodes, delta_G, verbose):
    """
    Εκτελεί επαναληπτικά τη διαδικασία αφαίρεσης ακμών και κόμβων
    μέχρι να μείνουν 0 κόμβοι στον γράφο.
    Υλοποιεί το Stage 1, διατηρώντας neighbors & degree για O(n) sequential χρόνο ανά φάση.
    ΣΗΜ: Η μεταβλητή verbose είναι σημαία ελέγχου εκτύπωσης (ή σχεδιασμού)
    """

    # Ζητάμε από τον χρήστη αν θέλει να συνεχίσει (αφού έχει ελέγξει αν ο γράφος είναι planar και έχει 9 ≤ Δ(G) <= 19)
    #choice = input("Θέλεις να συνεχίσεις; (Y/N): ").strip().upper()
    #if choice != "Y":
        #return  # Σταματάει την εκτέλεση της συνάρτησης

    neighbors, degree = b1.build_graph_structures(edges)
    edges_set = set(edges)


    all_independent_sets = [] # Λίστα των independent_sets που αφαιρούνται σε κάθε loop

    phase = 0

    while nodes:
        phase += 1
        print(f"\nΔιαγραφή ακμών---ΦΑΣΗ {phase} — Ακμές: {len(edges_set)}, Κορυφές: {len(nodes)}")


        # (2) Reducible edges
        reducible, non_reducible = find_reducible_edges(edges_set, neighbors, degree, delta_G, verbose)

        # (3) Maximal 2-independent set I_p
        # Βρίσκουμε το maximal 2-independent σύνολο Ip και το προσθέτουμε στη λίστα
        independent_set = find_maximal_2_independent_set(reducible, neighbors)
        all_independent_sets.append(independent_set)

        # (4) Remove I_p from E
        edges_set = remove_independent_edges(edges_set, independent_set, neighbors, degree)


        # (5) Remove isolated vertices
        nodes = remove_isolated_nodes(nodes, degree)

        if verbose:
            #Σχεδίαση γραφήματος
            b1.draw_graph(edges_set, nodes)


        # Εμφάνιση αποτελεσμάτων
        
        print(f"\nΣύνολο reducible ακμών: {reducible}")
        print(f"Σύνολο non-reducible ακμών: {non_reducible}")
        print(f"Επιλέχθηκε Μέγιστο 2-independent σύνολο Ip: {independent_set}")
        print(f"Νέο σύνολο ακμών E' μετά την αφαίρεση του Ip: {edges_set}")
        print(f"Νέο σύνολο κορυφών χωρίς απομονωμένες κορυφές: {nodes}")
        

        
    print("\nStage 1 ολοκληρώθηκε************************************")
    print("\nΟ γράφος εξαλείφθηκε πλήρως. Δεν υπάρχουν άλλοι κόμβοι.")
    print("Σύνολο φάσεων = ", len(all_independent_sets))
    print("All independed sets: ", all_independent_sets)

    return all_independent_sets



