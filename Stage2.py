#STAGE 2

import Building as b1
import Stage1 as s1
from collections import deque, defaultdict


vertex_colors = defaultdict(set)


###############################################################################
# Βοηθητικές / ενσωματωμένες λειτουργίες
###############################################################################

def used_colors_at_vertex(x):
    """Επιστρέφει τα χρώματα που χρησιμοποιούνται ήδη στη κορυφή x."""
    return vertex_colors[x]

def update_vertex_colors(u, v, color,old_color="None"):
    """Ενημερώνει τα χρώματα των κορυφών u και v όταν η ακμή (u,v) παίρνει χρώμα."""
    global vertex_colors
    if old_color is not None:
        vertex_colors[u].discard(old_color)
        vertex_colors[v].discard(old_color)
    vertex_colors[u].add(color)
    vertex_colors[v].add(color)

def free_colors_at_vertex(v, neighbors, coloring, delta):
    """Ελεύθερα χρώματα στη v: {1..delta} \ Used(v)."""
    return set(range(1, delta + 1)) - used_colors_at_vertex(v)


def find_cd_path_from(u, c, d, neighbors, coloring):
    """
    Κατασκευάζει (c,d)-εναλλασσόμενο μονοπάτι ξεκινώντας από κορυφή u.
    Εναλλάσσουμε χρώματα c -> d -> c -> d...
    Επιστρέφει λίστα κορυφών που αποτελούν το path.
    """
    path = [u]
    current = u
    current_color = c   # Ξεκινάμε ψάχνοντας d από το u

    visited_edges = set()

    while True:
        found = False
        for v in neighbors.get(current, ()):
            e = b1.edge_key(current, v)
            col = coloring.get(e)
            if col == current_color and e not in visited_edges:
                path.append(v)
                visited_edges.add(e)
                current = v
                # Εναλλαγή χρώματος
                current_color = c if current_color == d else d
                found = True
                break
        if not found:
            break

    return path


def swap_colors_on_path(path, c, d, coloring):
    """
    Ανταλλαγή χρωμάτων c<->d στις ακμές κατά μήκος του path (λίστα κορυφών) και ενημέρωση των vertex_colors.
    Προσέγγιση: αν η ακμή έχει χρώμα c -> γίνεται d, αν d -> γίνεται c.
    """
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        e = b1.edge_key(a, b)
        col = coloring.get(e)
        if col == c:
            coloring[e] = d
            update_vertex_colors(a, b, d, c)
        elif col == d:
            coloring[e] = c
            update_vertex_colors(a, b, c, d)


###############################################################################
# Fan construction (Βήμα 9) – Local ή Double
###############################################################################

def built_fan(u, v, neighbors, coloring, delta):
    """
    Κατασκευή fan (local ή double) F_{u,v} ∈ J_{u,v} σύμφωνα με το Βήμα (9)

    Επιστρέφει:
      ('local', F)
        όπου F = [v (=x0), x1, ..., xk] και Free(xk) ∩ Free(u) ≠ ∅,
      ή
      ('double', F1, F2)
        όπου F1 = [v, ..., xk], F2 = [v, ..., yℓ], xk ≠ yℓ και
        Free(xk) ∩ Free(yℓ) ≠ ∅.

    Αν η (u,v) δεν είναι σε κατάσταση που εγγυάται την ύπαρξη τέτοιου fan
    (π.χ. δεν είναι reducible ως προς το άρθρο), μπορεί να επιστρέψει None.
    """


    # mapping χρώμα -> γείτονας στο u (αγνοεί την (u,v) που είναι άχρωμη)
    color_to_neighbor_u = {}
    for y in neighbors.get(u, ()):
        e = b1.edge_key(u, y)
        if e in coloring:
            color_to_neighbor_u[coloring[e]] = y
        


    free_u = free_colors_at_vertex(u, neighbors, coloring, delta)
    free_v = free_colors_at_vertex(v, neighbors, coloring, delta)

    # Αν ήδη υπάρχει κοινό ελεύθερο χρώμα μεταξύ u και v, το fan είναι τοπικό με k=0.
    if free_u & free_v:
        return ('local', [v])
    # Αρχικά χρώματα για εκκίνηση fan: χρώματα ελεύθερα στο v και χρησιμοποιημένα στο u.
    used_u = set(color_to_neighbor_u.keys())
    start_colors = sorted(free_v & used_u)
    if not start_colors:
        return None
    # Αποθήκευση όλων των παραγόμενων ακολουθιών fan για πιθανή κατασκευή double fan
    all_sequences = []
    # Για κάθε αρχικό χρώμα c0 ∈ Free(v) ∩ Used(u), κατασκευάζουμε F_c0
    for c0 in start_colors:
        x1 = color_to_neighbor_u[c0]
        F = [v, x1]
        seen = {v, x1}
        while True:
            xk = F[-1]
            free_xk = free_colors_at_vertex(xk, neighbors, coloring, delta)
            # local;
            if free_xk & free_u:
                return ('local', F)
            # Διαλέγουμε επόμενο x_{k+1}: χρώμα στο (u, x_{k+1}) ∈ Free(xk)
            next_color_candidates = sorted(free_xk & set(color_to_neighbor_u.keys()))
            print("NEXT_COLOR_CANDIDATES",next_color_candidates)
            advanced = False
            for c_next in next_color_candidates:
                y = color_to_neighbor_u[c_next]
                if y in seen:
                    break
                F.append(y)
                seen.add(y)
                advanced = True
                print ("F IS", F,"for",u,v)
                break

            if not advanced:
                # Δεν μπορούμε να επεκτείνουμε άλλο (είτε Free(xk)=∅ ⇒ deg(xk)=Δ, είτε
                # τα ελεύθερα χρώματα του xk δεν εμφανίζονται στο u): τερματίζουμε αυτή τη fan ακολουθία.
                break

        all_sequences.append(F)
        print("ALL SEQUENCES ARE",all_sequences)

    # Αν δεν προέκυψε local ή double (εντός μιας ακολουθίας), κατασκευάζουμε double από δύο ακολουθίες (Section 3).
    for i in range(len(all_sequences)):
        for j in range(i + 1, len(all_sequences)):
            Fi = list(all_sequences[i])
            Fj = list(all_sequences[j])

            xi = Fi[-1]
            yj = Fj[-1]

            if xi == yj:
                continue

            if free_colors_at_vertex(xi, neighbors, coloring, delta) & \
               free_colors_at_vertex(yj, neighbors, coloring, delta):
                return ('double', Fi, Fj)

            # Αφαίρεση κοινού επιθήματος (αν δύο ακολουθίες κορυφών καταλήγουν στις ίδιες κορυφές με την ίδια σειρά), αφαιρούμε αυτό το κοινό κομμάτι στο τέλος.)
            while Fi and Fj and Fi[-1] == Fj[-1]:
                Fi.pop()
                Fj.pop()

    # Δεν βρέθηκε (δεν πρέπει να συμβεί για reducible ακμή υπό τις υποθέσεις του άρθρου)
    return None

###############################################################################
# Lemma 3: Μετατροπή fan σε local
###############################################################################

def transform_fan_to_local(u, F, c, d, neighbors, coloring, delta):
    """
    Lemma 3: Μετατροπή ενός fan F=[x0,..,xk] σε τοπικό, με c∈Free(u), d∈Free(xk).
    Επιστρέφει (newF, True) αν έγινε local, αλλιώς (F, False).
    """
    def free_at(x):
        return free_colors_at_vertex(x, neighbors, coloring, delta)

    # (c,d)-path από u
    P = find_cd_path_from(u, c, d, neighbors, coloring)
    Pset = set(P)

    xk = F[-1]

    # Case 1: υπάρχει j με c∈Free(xj)
    for j, xj in enumerate(F):
        if c in free_at(xj):
            return (F[:j + 1], True)

    # Case 2: πάρε το μικρότερο i με d∈Free(xi) και xi∉P, swap στο P, κόψε στο i
    chosen_i = None
    for i, xi in enumerate(F):
        if d in free_at(xi) and xi not in Pset:
            chosen_i = i; break

    swap_colors_on_path(P, c, d, coloring)
    return (F[:chosen_i + 1], True)

###############################################################################
# Διπλό fan → τοπικό fan
###############################################################################

def transform_double_fan_to_local(u, F1, F2, c, d, neighbors, coloring, delta):
    """
    Διπλό fan (F1,F2) με d∈Free(last(F1))∩Free(last(F2)).
    Επιστρέφει (newF, True) όπου newF είναι local fan για χρήση σε περιστροφή.
    """
    def free_at(x):
        return free_colors_at_vertex(x, neighbors, coloring, delta)

    # Αφαίρεση κοινού επιθήματος (αν δύο ακολουθίες κορυφών καταλήγουν στις ίδιες κορυφές με την ίδια σειρά), αφαιρούμε αυτό το κοινό κομμάτι στο τέλος.)
    G1, G2 = list(F1), list(F2)
    if not G1 or not G2:
        return (F1, False)

    xk, yL = G1[-1], G2[-1]

    # (c,d)-path
    P = find_cd_path_from(u, c, d, neighbors, coloring)
    Pset = set(P)

    # Διάλεξε πλευρά για Lemma 3 ώστε ο τερματικός να ΜΗΝ ανήκει στο P
    candidates = []
    if xk not in Pset: candidates.append(G1)
    if yL not in Pset: candidates.append(G2)

    # Αν αποφεύγει και τα δύο, κάνε swap και διάλεξε εκείνο του οποίου ο τερματικός κρατά d free
    if len(candidates) == 2:
        swap_colors_on_path(P, c, d, coloring)
        # ανανέωσε free sets μετά το swap
        if d in free_at(G1[-1]):
            chosen = G1
        elif d in free_at(G2[-1]):
            chosen = G2
        else:
            chosen = G1
    else:
        chosen = candidates[0]

    newF, ok = transform_fan_to_local(u, chosen, c, d, neighbors, coloring, delta)
    return (newF, ok)


def is_local_fan(F, u, neighbors, coloring, delta):
    """Έλεγχος συνθήκης local fan: Free(xk) ∩ Free(u) != ∅"""
    if not F:
        return False
    xk = F[-1]
    return len(free_colors_at_vertex(xk, neighbors, coloring, delta) & free_colors_at_vertex(u, neighbors, coloring, delta)) > 0


def perform_local_fan_rotation(u, v, F, neighbors, coloring, delta):
    """
    Δεδομένου local fan F=[v,x1,...,xk] κεντραρισμένο στο u και a∈Free(u)∩Free(xk),
    κάνει την κλασική fan-rotation: μετατοπίζει χρώματα στις (u,xi) και χρωματίζει (u,v).
    """

    free_u = free_colors_at_vertex(u, neighbors, coloring, delta)
    xk = F[-1]
    free_xk = free_colors_at_vertex(xk, neighbors, coloring, delta)
    a_candidates = sorted(free_u & free_xk)
    if not a_candidates:
        return False
    a = a_candidates[0]

    # Μετατόπιση χρωμάτων: για i=k..1, (u,xi) παίρνει το χρώμα της (u, x_{i-1})
    # Σημ.: (u, v=x0) είναι άχρωμη ακμή.
    for i in range(0, len(F) - 1):
        xi = F[i]
        xim1 = F[i + 1]
        e_from = (b1.edge_key(u, xim1))
        e_to   = (b1.edge_key(u, xi))
        old_color = coloring.get(e_to, None)
        if e_from in coloring:
            col = coloring[e_from]
            coloring[e_to] = col
            update_vertex_colors(u, xi, col, old_color)
        else:
            # Δεν θα συμβεί κανονικά (μόνο η (u,v) είναι άχρωμη)
            if old_color is not None:
                update_vertex_colors(u, xi, None, old_color)
            coloring.pop(e_to, None)

    # Τέλος: βάζουμε a στην (u,v)
    old_color = coloring.get(b1.edge_key(u, xk), None)
    coloring[b1.edge_key(u, xk)] = a
    update_vertex_colors(u, xk, a, old_color)
    return True


###############################################################################
# Conflict graph για (c,d)-fans και επιλογή X (βήματα 13-15)
###############################################################################

def build_cd_fan_conflict(fans_for_cd, neighbors, coloring, c, d):
    """
    Κατασκευάζει το fan-conflict graph για δεδομένα (c,d)-fans.

    fans_for_cd: λίστα από (uv, F) όπου uv=(u,v), F=λίστα κορυφών fan
    neighbors, coloring: δομές του γράφου
    c, d: τα χρώματα που εξετάζουμε

    Επιστρέφει dict: i -> set(j) με το conflict graph.
    """
    conf = defaultdict(set)

    # Υπολογισμός τερματικού κόμβου του P_cd(F) για κάθε fan
    terminals = []
    for (uv, F) in fans_for_cd:
        u, v = uv
        P = find_cd_path_from(u, c, d, neighbors, coloring)
        if P:
            terminals.append(P[-1])
        else:
            terminals.append(None)

    # Έλεγχος συγκρούσεων
    n = len(fans_for_cd)
    for i in range(n):
        Fi = set(fans_for_cd[i][1]) | {fans_for_cd[i][0][0]}  # fan vertices + center
        for j in range(i + 1, n):
            Fj = set(fans_for_cd[j][1]) | {fans_for_cd[j][0][0]}
            # conflict αν terminal(i) ∈ Fj ή terminal(j) ∈ Fi
            if (terminals[i] is not None and terminals[i] in Fj) or \
               (terminals[j] is not None and terminals[j] in Fi):
                conf[i].add(j)
                conf[j].add(i)

    # βεβαιωνόμαστε ότι όλοι υπάρχουν στο dict
    for i in range(n):
        conf.setdefault(i, set())

    return conf


def vertices_degree_at_most_2(conf):
    """Επιστρέφει δείκτες κόμβων με βαθμό <= 2 στο conflict graph."""
    return [i for i, nbrs in conf.items() if len(nbrs) <= 2]


def greedy_maximal_independent(conf, indices):
    """
    Επιλογή μέγιστου (όχι κατ’ ανάγκη μέγιστου μεγέθους) ανεξάρτητου συνόλου
    με απλό greedy (κατά αύξουσα βαθμό).
    """
    chosen = set(); banned = set()
    sub_adj = {i: (conf[i] & set(indices)) for i in indices}
    order = sorted(indices, key=lambda x: len(sub_adj[x]))
    for v in order:
        if v in banned:
            continue
        chosen.add(v)
        banned.add(v); banned.update(sub_adj[v])
    return sorted(chosen)


###############################################################################
# process_phase: υλοποιεί Βήματα 8-19 για ένα phase (όπως στο αρχικό αρχείο)
###############################################################################

def process_phase(phase_edges, neighbors, degree, coloring, delta, color_library=None, verbose=False):
    """
    Εφαρμογή βημάτων 8–19 για ένα phase IP.
    - phase_edges: iterable από άχρωμες ακμές (u,v) που ανήκουν στο phase
    - neighbors: dict κορυφή -> iterable γειτόνων
    - degree: dict κορυφή -> βαθμός
    - coloring: dict edge_key -> color (τροποποιείται in-place)
    - delta: μέγιστος βαθμός Γράφου
    - color_library: προαιρετικό
    """
    # ΒΗΜΑ (8): Προσδιόρισε τις reducible ακμές του phase.
    double_pairs_count = 0
    local_pairs_count = 0
    reducible_set = set()
    for (u, v) in phase_edges:
        cond1 = degree[v] + b1.deg_star(u, v, neighbors, degree, delta) <= delta
        cond2 = degree[u] + b1.deg_star(v, u, neighbors, degree, delta) <= delta
        #if cond1 or cond2:
        if cond1:
            reducible_set.add((u,v))
        elif cond2:
            reducible_set.add((v,u))
    # Track uncolored edges in this phase
    uncolored = set(phase_edges)
    # Only consider reducible edges that are uncolored
    uncolored_reducible = reducible_set.copy()

    # While there are uncolored reducible edges
    while uncolored_reducible:
        # Step 9: Build fans for uncolored reducible edges
        fans = {}
        for (u, v) in uncolored_reducible:
            fan = built_fan(u, v, neighbors, coloring, delta)
            if fan is not None:
                fans[(u, v)] = fan

        local_pairs = []
        double_pairs = []
        for uv, fan_object in fans.items():
            if fan_object[0] == 'local':
                local_pairs.append((uv, fan_object[1]))
            elif fan_object[0] == 'double':
                double_pairs.append((uv, fan_object[1], fan_object[2]))


        print(f"[Step 9] Local fans: {len(local_pairs)}, Double fans: {len(double_pairs)}")
        print(f"\tLocal fans: {local_pairs}, \n\tDouble fans: {double_pairs}")

        # Step 10: Process local fans
        colored_local = []
        for (uv, F) in local_pairs:
            if uv in uncolored and perform_local_fan_rotation(uv[0], uv[1], F, neighbors, coloring, delta):
                colored_local.append(uv)
                local_pairs_count +=1

        # Update uncolored sets
        for uv in colored_local:
            uncolored.discard(uv)
            uncolored_reducible.discard(uv)


        print(f"[Step 10] Colored Local fans: {len(colored_local)}, remaining fans: {len(double_pairs)}")

        if not colored_local and not double_pairs:
            print(f"⚠️ No progress (Local={len(colored_local)}, Double={len(double_pairs)}). "
            f"Remaining reducible={len(uncolored_reducible)}. Breaking to avoid infinite loop.")
            break

        if not local_pairs and not double_pairs:
            #("⚠️ No fans found, stopping this phase.")
            break

        # If no double fans left, continue to next iteration
        if not double_pairs:
            continue


        # Step 11: Partition double fans by (c,d)
        cd_to_items = defaultdict(list)
        for (uv, F1, F2) in double_pairs:
            double_pairs_count +=1
            u, v = uv
            free_u = free_colors_at_vertex(u, neighbors, coloring, delta)
            xk, yl = F1[-1], F2[-1]
            d_candidates = (free_colors_at_vertex(xk, neighbors, coloring, delta) &
                            free_colors_at_vertex(yl, neighbors, coloring, delta))
            if not d_candidates:
                continue
            for c in free_u:
                for d in d_candidates:
                    cd_to_items[(c, d)].append((uv, F1, F2))
                    print("THERE IS CD TO ITEMS:",cd_to_items[(c,d)])
        if not cd_to_items:
            print("NO CD_TO_ITEMS")
            continue

        # Step 12: Choose (c,d) with most fans
        best_cd = max(cd_to_items.items(), key=lambda x: len(x[1]))[0]
        best_items = cd_to_items[best_cd]
        c, d = best_cd
        print("Best Items Are",best_items)
        print("Best_cd IS",best_cd)
        # Step 13: Build conflict graph
        fan_for_cd = []
        for (uv, F1, F2) in best_items:
            fan_for_cd.append((uv,F1))
            fan_for_cd.append((uv,F2))
        conf = build_cd_fan_conflict(fan_for_cd,neighbors,coloring,c,d)

        # Steps 14-15: Find vertices with deg<=2 and maximal independent set
        deg_le_2 = vertices_degree_at_most_2(conf)
        mis = greedy_maximal_independent(conf, deg_le_2)
        print("MIS IS", mis)
        print ("DEG_LE 2 IS",deg_le_2)
        # Steps 16-19: Process each fan in independent set
        colored_double = []
        for idx in mis:
            (uv, F1, F2) = best_items[idx]
            c, d = best_cd
            print(f"🔍 Trying to transform double fan {uv}:")
            print(f"   F1={F1}, F2={F2}, c={c}, d={d}")
            newF, ok = transform_double_fan_to_local(uv[0], F1, F2, c, d, neighbors, coloring, delta)
            print(f"   → newF={newF}, ok={ok}")
            if ok and is_local_fan(newF, uv[0], neighbors, coloring, delta):
                if perform_local_fan_rotation(uv[0], uv[1], newF, neighbors, coloring, delta):
                    colored_double.append(uv)
                    print("SUCCESFULLY DID DOUBLE FAN ROTATION")
            else:
                print(f"❌ transform_double_fan_to_local failed for {uv}, F1={F1}, F2={F2}, c={c}, d={d}")

            if not colored_local and not colored_double:
                print(f"⚠️ No progress this iteration. Double fans remaining: {len(double_pairs)}")
                break

        # Update uncolored sets
        for uv in colored_double:
            uncolored.discard(uv)
            uncolored_reducible.discard(uv)

    # Log any uncolored non-reducible edges (shouldn't happen per paper)
    if uncolored:
        print(f"Warning: {len(uncolored)} edges not colored")
        print("❌ Uncolored edges:", uncolored)
    print("DOUBLE PAIR COUNT",double_pairs_count)
    print("LOCAL PAIR COUNT",local_pairs_count)
    return len(phase_edges) - len(uncolored)


###############################################################################
# stage2_optimized: κύρια συνάρτηση που εκτελεί τα βήματα 6-7 και καλεί process_phase
###############################################################################

def stage2(all_independent_sets, nodes, delta, color_library, verbose):
    """
    Εφαρμόζει το Stage 2 όπως στο άρθρο:
    - (6)-(7) ανάκτηση φάσεων (τρέχουμε τις φάσεις αντίστροφα)
    - Για κάθε phase καλούμε process_phase που υλοποιεί (8)-(19)
    Επιστρέφει τελικό coloring (dict edge -> color int).
    ΣΗΜ: Η μεταβλητή verbose είναι σημαία ελέγχου εκτύπωσης (ή σχεδιασμού)
    """
    global vertex_colors
    vertex_colors = defaultdict(set)
    edges =set()

    # Φάσεις σε αντίστροφη σειρά (βήμα 6 στο άρθρο)
    phases = list(all_independent_sets)[::-1]

    # Αρχικοποιούμε coloring ως άδειο (edges θα προστεθούν/αποκατασταθούν ανά φάση)
    coloring = {}


    print(f"\n**************************Stage 2: Φάσεις={len(phases)}*******************************")

    # Για κάθε φάση: (6) επαναπροσθέτουμε τις ακμές του Ip στο E και επεκτείνουμε το V (όπως λέει το άρθρο)
    # Τα neighbors/degree περιλαμβάνουν όλες τις κορυφές/ακμές (το Stage1 τις διατήρησε)
    for pi, phase in enumerate(phases, start=1):
        print(f"\n=== Επεξεργασία Φάσης {pi}/{len(phases)} με |Ip|={len(phase)} ===")
        print ("Προστιθέμενες ακμές= ", phase)

        edges.update(phase) # Βήμα 6
        print ("Σύνολο ακμών= ", edges)
        neighbors, degree = b1.build_graph_structures(edges) # Βήμα 7


        process_phase(phase, neighbors, degree, coloring, delta, color_library=color_library, verbose=verbose)


        if verbose:
            # Κλήση της συνάρτησης σχεδίασης για εμφάνιση γράφου με μόνο τις χρωματισμένες ακμές
            b1.draw_graph_colored(edges, nodes, coloring, color_library)

        #b1.draw_graph_colored(edges, nodes, coloring, color_library)

    print("\n===Stage 2 ολοκληρώθηκε***************************************")

    return coloring

