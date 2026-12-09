import copy
import sys
    
import tqdm
import math


removed_percentage = 0.1

def greedy_algorithm(adjacency_list, costs, k):

    current_set = set()
    prev_set = set()
    cost_so_far = 0

    # Numero di vicini selezionati per ogni nodo
    active_neighbors = dict.fromkeys(adjacency_list, 0)

    # Soglia di ogni nodo
    thresholds = {
        node: (len(neighbors) + 1) // 2
        for node, neighbors in adjacency_list.items()
    }

    #Esclude i nodi senza vicini, che non possono essere attivati
    remaining = set(i for i in adjacency_list if adjacency_list[i])

    with tqdm.tqdm(total=k, desc="Greedy Algorithm") as pbar:

        while cost_so_far < k and remaining:

            best_node = None
            best_ratio = -1

            for node in remaining:

                # Calcolo del guadagno marginale di f1
                increment = 0

                #Se il nodo candidato si attiva, incrementa il numero di vicini attivi per i suoi vicini che non hanno ancora raggiunto la soglia
    
                for neighbor in adjacency_list[node]:
                    if active_neighbors[neighbor] < thresholds[neighbor]:
                        increment += 1
                   

                ratio = increment / (costs[node])

                if ratio > best_ratio:
                    best_node = node
                    best_ratio = ratio
                    best_increment = increment

            # Salvo l'insieme precedente
            prev_set = current_set.copy()

            # Confermo l'incremento dato dal best node aggiornando il numero di vicini attivi per i suoi vicini
            for neighbor in adjacency_list[best_node]:
                active_neighbors[neighbor] += 1

            # Aggiungo il nodo al seed set
            current_set.add(best_node)

            cost_so_far += costs[best_node]

            remaining.remove(best_node)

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


    with tqdm.tqdm(total=budget, desc="WTSS Algorithm") as pbar:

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
                            pbar.update(costs[selected_node])
                            for neighbour in neighbors[selected_node]:
                                thresholds[neighbour] = max (0, thresholds[neighbour]-1)
                        break

            if selected_node is None:
                #CASO 3: il nodo selezionato satà attivato più avanti quindi rimuove il nodo che massimizza 
                # c(v) * k(v) / (δ(v) * (δ(v) + 1))
                    selected_node = max(
                        U,
                        key=lambda node:
                            (costs[node] * thresholds[node]) / (degree[node] * (degree[node] + 1))
                    )

            #Update Neighbors
            for neighbour in neighbors[selected_node]:
                degree[neighbour] -= 1
                neighbors[neighbour].remove(selected_node)

            U.remove(selected_node)


    return S


import networkx as nx


#Individua le comunità calcolando la modularità e gli associa i nodi
def detect_communities(adjacency_list):
    G = nx.Graph()

    G.add_nodes_from(adjacency_list.keys())

    G.add_edges_from(
        (u, v) for u, nbrs in adjacency_list.items() for v in nbrs
    )

    communities = nx.community.louvain_communities(G, seed=1)

    community_of = {}
    community_sizes = {}

    for i, community in enumerate(communities):
        community_sizes[i] = len(community)

        for node in community:
            community_of[node] = i

    return community_of, community_sizes


def custom_algorithm(adjacency_list, costs, budget):

    # Ordina i nodi in base al rapporto tra il numero di vicini e il costo, in ordine decrescente, escludendo i nodi senza vicini
    sorted_cost = dict(sorted(
        ((n, costs[n]) for n in adjacency_list if adjacency_list[n]),
        key=lambda item: len(adjacency_list[item[0]]) / item[1],
        reverse=True
    ))

    modified_list = copy.deepcopy(adjacency_list)

    S = set()
    cost_so_far = 0

    with tqdm.tqdm(total=budget, desc="CADS Algorithm") as pbar:

        while sorted_cost and cost_so_far < budget:

            community_of, community_sizes = detect_communities(modified_list)

            #Controlla tutti i nodi ogni volta, ne aggiunge uno per community
            selected_communities = set()
            selected_nodes = []
            count_inserted_nodes_from_community = {i: 0 for i in range(len(community_sizes))}

            for node in sorted_cost:

                community = community_of[node]

                #Inserisce al massimo log10(n) nodi per community, per evitare di saturare una sola community
                if count_inserted_nodes_from_community[community] > math.log10(community_sizes[community]):
                    continue

                #Ignora il nodo se è troppo costoso
                if cost_so_far + costs[node] > budget:
                    continue

                #Aggiungiamo il nodo e la community
                S.add(node)
                selected_nodes.append(node)
                selected_communities.add(community)
                count_inserted_nodes_from_community[community] += 1
                cost_so_far += costs[node]
                pbar.update(costs[node])

            # Rimuove i nodi selezionati
            for node in selected_nodes:
                del sorted_cost[node]
                for neighbour in modified_list[node]:
                    modified_list[neighbour].remove(node)
                modified_list.pop(node)


            # Se non è stato selezionato nessun nodo, termina
            if not selected_nodes:
                break

            
            #Ricalcola l'ordinamneto
            sorted_cost = dict(sorted(
                sorted_cost.items(),
                key=lambda item: len(modified_list[item[0]]) / (item[1]),
                reverse=True
            ))

    return S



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
                threshold = (len(adjacency_list[node])) // 2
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

    total_edges = get_total_edges(adjacency_list)
    print(f"total edges {total_edges}")

    edge_to_remove = int(total_edges * removed_percentage)

    # Costruisco la lista ordinata di nodi
    node_order = {node: i for i, node in enumerate(adjacency_list)}
    edges = []

    #Creo la lista di edge, indicando una sola volta gli archi
    for node in adjacency_list:
        for neighbor in adjacency_list[node]:
            # se ho "a - b" e "b - a" metto nella lista solo il primo
            if node_order[node] < node_order[neighbor]:
                edges.append((node, neighbor))

    # Seleziono archi distinti casualmente
    selected_edges = random.sample(edges, edge_to_remove)

    # Rimuovo gli archi in entrambe le direzioni
    for node, neighbor in selected_edges:
        modified_list[node].remove(neighbor)
        modified_list[neighbor].remove(node)

    return edge_to_remove, modified_list


def remove_random_vertex(adjacency_list,seed_set):
    modified_list = copy.deepcopy(adjacency_list)
    total_vertex = len(adjacency_list.keys())
    removable_vertex = [node for node in modified_list.keys() if node not in seed_set]

    print(f"total edges {total_vertex} ")

    nodes_to_remove = min(
        int(total_vertex * 0.1),
        len(removable_vertex)
    )

    for _ in range(nodes_to_remove):
        selected_node = random.choice(removable_vertex)

        for node in modified_list[selected_node]:
            modified_list[node].remove(selected_node)
        
        modified_list.pop(selected_node)
        removable_vertex.remove(selected_node)


    return nodes_to_remove,modified_list
