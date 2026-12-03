import copy

import tqdm


# Funzione obiettivo per l'algoritmo greedy. Calcola il valore della funzione obiettivo per un dato seed set.
def greedy_function(adjacency_list, seed_set):

    value = 0
    for node in seed_set:
        active_neighbors = 0
        neighbors = adjacency_list[node]
        degree = len(neighbors)

        for neighbor in neighbors:
            if neighbor in seed_set:
                active_neighbors += 1

        threshold = (degree + 1) // 2
        value += min(active_neighbors, threshold)

              
    return value

#Implementazione dell'algoritmo greedy per la selezione del seed set. 
# Ad ogni iterazione, seleziona il nodo che massimizza l'incremento della funzione obiettivo per unità di costo, 
# fino a raggiungere il budget k.
def greedy_algorithm(adjacency_list, costs, k):
    prev_set = set()
    current_set = set()
    cost_so_far = 0
    analyzed_nodes = copy.deepcopy(adjacency_list)

    
    with tqdm.tqdm(total=k, desc="Greedy Algorithm") as pbar:
        while cost_so_far < k or len(analyzed_nodes) > 0:
            best_node = None
            value = -1

            for node in analyzed_nodes:
                test_set = current_set.union({node})
                increment = greedy_function(adjacency_list, test_set) - greedy_function(adjacency_list, current_set)

                if value < increment/costs[node]:
                    best_node = node
                    value = increment/costs[node]

            prev_set = current_set.copy()
            current_set.add(best_node)
            cost_so_far += costs[best_node]
            analyzed_nodes.pop(best_node)
            pbar.update(costs[best_node])

        return prev_set

def wtss_algorithm(adjacency_list, costs, k):
    pass
def custom_algorithm(adjacency_list, costs, k):
    pass

def majority_cascade(adjacency_list, seed_set):
    new_active_nodes = set()
    activated_nodes = set(seed_set)
    remaining_nodes = set(adjacency_list.keys()) - activated_nodes

    with tqdm.tqdm(total=len(adjacency_list), desc="Majority Cascade") as pbar:

        pbar.update(len(activated_nodes))

        while True:
            new_active_nodes.clear()

            for node in remaining_nodes:
                neighbors = adjacency_list[node]

                active_neighbors = len([n for n in neighbors if n in activated_nodes])
                threshold = (len(neighbors) + 1) // 2

                if active_neighbors >= threshold:
                    new_active_nodes.add(node)

            if not new_active_nodes:
                break

            activated_nodes.update(new_active_nodes)
            remaining_nodes -= new_active_nodes

            pbar.update(len(new_active_nodes))

    return len(activated_nodes)