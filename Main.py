import Building as b1
import Stage1 as s1
import Stage2 as s2

if __name__ == "__main__":


  filename = input("Δώσε το όνομα του αρχείου (χωρίς .txt): ") + ".txt"

  """*******************************************************************
  --- ΒΟΗΘΗΤΙΚΕΣ ΣΥΝΑΡΤΗΣΕΙΣ ---
  *******************************************************************"""
  file_type = b1.detect_file_format(filename)

  if file_type == "edges_only":
    print("➡️ Το αρχείο έχει μόνο ακμές. Θα περάσει από process_graph_file.")

    b1.process_graph_file(filename)
    edges, nodes = b1.read_graph_from_file(filename.replace(".txt", "_withvertices.txt"))

  elif file_type == "edges_and_coords":
    print("➡️ Το αρχείο έχει ακμές + συντεταγμένες. Προχωράμε απευθείας.")

    edges, nodes = b1.read_graph_from_file(filename)

  else:
    raise ValueError("❌ Μη αναγνωρίσιμο format αρχείου")

  # Σχεδίαση γραφήματος
  b1.draw_graph(edges, nodes)

  # Έλεγχος αν ο γράφος είναι επίπεδος
  planar = b1.is_graph_planar(edges)

  # Υπολογισμός του μέγιστου βαθμού Δ(G)
  delta_G = b1.max_degree_info(edges)

  # Δημιουργία βιβλιοθήκης χρωμάτων
  color_library = b1.generate_color_library(delta_G)




  """*******************************************************************
  --- STAGE 1 ---
  *******************************************************************"""
  all_independent_sets = s1.iterative_graph_reduction(edges, nodes, delta_G, verbose = False)



  """*******************************************************************
  --- STAGE 2 ---
  *******************************************************************"""
  final_coloring = s2.stage2(all_independent_sets,nodes, delta_G, color_library,verbose = False)



  """*******************************************************************
  --- ΒΟΗΘΗΤΙΚΗ ΣΥΝΑΡΤΗΣΗ ΣΧΕΔΙΑΣΗΣ ΧΡΩΜΑΤΙΣΜΕΝΟΥ ΓΡΑΦΗΜΑΤΟΣ ---
  *******************************************************************"""
  b1.draw_graph_colored(edges, nodes, final_coloring, color_library)



  """*******************************************************************
  --- ΕΜΦΑΝΙΣΗ ΑΠΟΤΕΛΕΣΜΑΤΩΝ ΣΤΗΝ ΚΟΝΣΟΛΑ ---
  *******************************************************************"""
  # Επιβεβαίωση χρωματισμού με διαφορετικά χρώματα
  print("\n**************************************************************")
  print("\nΠαλέτα χρωμάτων********")
  print("color_library = ", color_library)
  print("\nΤελικός χρωματισμός ακμών********")
  print("final_coloring = ", final_coloring, "\n")
  b1.validate_edge_coloring(edges, nodes, final_coloring)