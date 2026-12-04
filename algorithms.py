import copy
import sys
    
import tqdm


removed_percentage = 0.1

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
            best_ratio = -1
            for node in analyzed_nodes:
                test_set = current_set.union({node})
                value_test = greedy_function(adjacency_list, test_set)
                increment = value_test - value_current
                ratio = increment/costs[node]

                #Trova il nodo che massimizza l'incremento della funzione obiettivo per unità di costo
                if best_ratio < ratio:
                    best_node = node
                    best_ratio = ratio
                    best_value = value_test

            prev_set = current_set.copy()
            current_set.add(best_node)
            cost_so_far += costs[best_node]
            analyzed_nodes.pop(best_node)
            value_current = best_value
            pbar.update(costs[best_node])
            
    return prev_set

def wtss_algorithm(adjacency_list, costs, budget):

    S = set()
    U = set(adjacency_list.keys())
    cost_so_far=0

    # Copia delle strutture del grafo, che verranno modificate
    degree = {}
    neighbors = {}
    thresholds = {}

    for node in adjacency_list:
        neighbors[node] = set(adjacency_list[node])
        degree[node] = len(adjacency_list[node])
        thresholds[node] = (degree[node] + 1) // 2


    with tqdm.tqdm(total=len(U), desc="WTSS Algorithm") as pbar:

        while U:
            selected_node = None
            # CASE 1: esiste un nodo con soglia residua uguale a 0
            # ovvero attivato solo dai suoi vicini
            for node in U:
                if thresholds[node] == 0:
                    selected_node =  node
                    #Sconta i suoi vicini
                    for neighbour in neighbors[selected_node]:
                        thresholds[neighbour] = max (0, thresholds[neighbour]-1)
                    break
                
            if selected_node is None:
                for node in U:
                    #CASO 2: i vicini non bastano ad attivarlo quindi si paga il costo per metterlo nel seed set e farlo attivare
                    if degree[node] < thresholds[node]:
                        selected_node = node
                        #Se può lo aggiunge altrimenti lo rimuove
                        if not costs[selected_node] + cost_so_far > budget:
                            cost_so_far += costs[selected_node]
                            S.add(selected_node)
                            for neighbour in neighbors[selected_node]:
                                thresholds[neighbour] = max (0, thresholds[neighbour]-1)
                        break

            if selected_node is None:
                #CASO 3: il nodo selezionato satà attivato più avanti quindi rimuove il nodo che massimizza 
                # c(v) * k(v) / (δ(v) * (δ(v) + 1))
                    selected_node = max(
                        U,
                        key=lambda node:
                            costs[node] * thresholds[node]
                            / (degree[node]+1 * (degree[node] + 2))
                    )

            #Update Neighbors
            for neighbour in neighbors[selected_node]:
                degree[neighbour] -= 1
                neighbors[neighbour].remove(selected_node)

            U.remove(selected_node)
            pbar.update(1)

    return S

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
    return total_edges//2

    

def remove_random_edges(adjacency_list):
    modified_list = copy.deepcopy(adjacency_list)
    total_edges  = get_total_edges(adjacency_list)
    print(f"total edges {total_edges} ")

    edge_to_remove = int(total_edges*removed_percentage)

    #Selezioni i nodi con vicini
    available_nodes = [
            node for node in modified_list
            if modified_list[node]
        ]


    #Seleziona x nodi dalla list
    selected_nodes = random.sample(available_nodes, edge_to_remove)
   
    for node in selected_nodes:
        # Seleziona un vicino casuale
        neighbor = random.choice(list(modified_list[node]))

        # Rimuove l'arco in entrambe le direzioni
        modified_list[node].remove(neighbor)
        modified_list[neighbor].remove(node)


        # Se la rimozione rende uno dei due nodi orfani lo levo dagli available
        if not modified_list[node]:
            available_nodes.remove(node)
          

        if neighbor in available_nodes and not modified_list[neighbor]:
            available_nodes.remove(neighbor)
            #Se un nodo rimane orfano ne seleziona un altro da available
            if neighbor in selected_nodes:
                    selected_nodes.remove(neighbor)
                    selected_nodes.append(random.choice(available_nodes))
        

    return edge_to_remove,modified_list




def remove_random_vertex(adjacency_list,seed_set):
    modified_list = copy.deepcopy(adjacency_list)
    total_vertex = len(adjacency_list.keys())

    print(f"total edges {total_vertex} ")

    nodes_to_remove = int(total_vertex * 0.1)

    for _ in range(nodes_to_remove):
        selected_node = random.choice(list(modified_list.keys()))    

        #Ricalcola se è nel seed set
        while selected_node in seed_set:
            selected_node = random.choice(list(modified_list.keys()))    


        for node in modified_list[selected_node]:
            modified_list[node].remove(selected_node)
        
        modified_list.pop(selected_node)
    


    return nodes_to_remove,modified_list
