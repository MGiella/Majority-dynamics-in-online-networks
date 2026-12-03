import copy
import sys
    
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
    value_current = greedy_function(adjacency_list, current_set)

    
    with tqdm.tqdm(total=k, desc="Greedy Algorithm") as pbar:
        #Finché il costo totale non supera il budget k o ci sono ancora nodi da analizzare.
        while cost_so_far < k and len(analyzed_nodes) > 0:
            best_node = None
            best_value = -1

            for node in analyzed_nodes:
                test_set = current_set.union({node})
                value_test = greedy_function(adjacency_list, test_set)
                increment = value_test - value_current

                #Trova il nodo che massimizza l'incremento della funzione obiettivo per unità di costo
                if best_value < increment/costs[node]:
                    best_node = node
                    best_value = increment/costs[node]

            prev_set = current_set.copy()
            current_set.add(best_node)
            cost_so_far += costs[best_node]
            analyzed_nodes.pop(best_node)
            value_current = best_value
            pbar.update(costs[best_node])
            
    pbar.clear
    sys.stdout.flush()
    return prev_set

def wtss_algorithm(adjacency_list, costs, k):
    pass
def custom_algorithm(adjacency_list, costs, k):
    pass



def majority_cascade(adjacency_list, seed_set):
    active_nodes = len(set(seed_set))
    active_neighbors = {node: 0 for node in adjacency_list}
    new_active_nodes = set()
    remaining_nodes = set(adjacency_list.keys()) - set(seed_set)
    
    #Aumenta il conteggio dei vicini attivi per ogni nodo
    for node in seed_set:
        for neighbor in adjacency_list[node]:
            active_neighbors[neighbor] += 1

    with tqdm.tqdm(total=len(adjacency_list), desc="Majority Cascade") as pbar:

        while remaining_nodes:
            new_active_nodes.clear() 
            
            for node in remaining_nodes:
                threshold = (len(adjacency_list[node]) + 1) // 2
                if active_neighbors[node] >= threshold:
                    new_active_nodes.add(node)

            if not new_active_nodes:
                break

            #Aggiorna il numero di attivi per ogni nodo attivato
            for node in new_active_nodes:
                for neighbor in adjacency_list[node]:
                        active_neighbors[neighbor] += 1

            active_nodes += len(new_active_nodes)
            pbar.update(len(new_active_nodes))
            remaining_nodes -= new_active_nodes

    return active_nodes

import random

def get_total_edges(adjacency_list):
    total_edges = 0
    for node in adjacency_list:
        for _ in adjacency_list[node]:
            total_edges +=1
    return total_edges/2

    

def remove_random_edges(adjacency_list):
    modified_list = copy.deepcopy(adjacency_list)
    total_edges  = get_total_edges(adjacency_list)
    print(f"total edges {total_edges} ")
    
    min_edge_to_remove = int(total_edges / 20 )
    max_edge_to_remove = int(total_edges / 5 )

    #Rimuove tra l'5% e il 20% di archi
    x = random.randint(min_edge_to_remove, max_edge_to_remove)

    #Selezioni i nodi con vicini
    available_nodes = [
            node for node in modified_list
            if modified_list[node]
        ]

    #Seleziona x nodi dalla list
    selected_nodes = random.sample(available_nodes, x)
   
    for node in selected_nodes:

        #Se ho rimosso l'unico arco di un nodo selezionato, lo cambio con uno rand
        if not modified_list[node]:
            node = random.choice(available_nodes)

        # Seleziona un vicino casuale
        neighbor = random.choice(list(modified_list[node]))

        # Rimuove l'arco in entrambe le direzioni
        modified_list[node].remove(neighbor)
        modified_list[neighbor].remove(node)


    return x,modified_list



#Il seed set è ricalcolato ogni volta che cambia il budget, 
#I vertici rimossi non devono essere del seed set quindi la funzione è chiamata ogni volta
#Per testing vogliamo calcolare una volta sola il numero di nodi da rimuovere
x = None

def get_vertexes_to_remove(min_nodes_to_remove,max_nodes_to_remove):
    global x

    if x is None:
        x = random.randint(min_nodes_to_remove, max_nodes_to_remove)

    return x


def remove_random_vertex(adjacency_list,seed_set):
    modified_list = copy.deepcopy(adjacency_list)
    total_vertex = len(adjacency_list.keys())

    print(f"total edges {total_vertex} ")

    min_nodes_to_remove = int(total_vertex /100 )
    max_nodes_to_remove = int(total_vertex / 10 )

    #Rimuove tra l'1% e il 10% di nodi con vicini
    x = get_vertexes_to_remove(min_nodes_to_remove,max_nodes_to_remove)
    

    for _ in range(x):
        selected_node = random.choice(list(modified_list.keys()))    

        #Ricalcola se è nel seed set
        while selected_node in seed_set:
            selected_node = random.choice(list(modified_list.keys()))    


        for node in modified_list[selected_node]:
            modified_list[node].remove(selected_node)
        
        modified_list.pop(selected_node)
    


    return x,modified_list
