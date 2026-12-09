import os
import random
import sys  
import matplotlib.pyplot as plt

import pandas as pd
import algorithms

import matplotlib.pyplot as plt
from collections import Counter

def plot_network(adjacency_list):

    # Calcolo il grado di ogni nodo
    degrees = [len(neighbors) for neighbors in adjacency_list.values()]

    # Conteggio quanti nodi hanno ciascun grado
    degree_count = Counter(degrees)

    x = sorted(degree_count.keys())
    y = [degree_count[d] for d in x]

    # Statistiche
    num_nodes = len(adjacency_list)
    avg_degree = sum(degrees) / num_nodes
    max_degree = max(degrees)

    plt.figure(figsize=(10, 6))

    plt.bar(x, y, width=1)
    plt.yscale("log")
  

    plt.xlabel("Grado del nodo")
    plt.ylabel("Numero di nodi")
    plt.title(
        f"Distribuzione dei gradi\n"
        f"Nodi: {num_nodes} | Grado medio: {avg_degree:.2f} | Grado massimo: {max_degree}"
    )

    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig("img/Network.png")

##Dal grafo orientato, costruisco un grafo semplice non orientato, eliminando i self-loop e aggiungendo i collegamenti bidirezionali.
def build_adjacency_list():
       
    if not os.path.exists('soc-redditHyperlinks-body.tsv'):
        print("Il file 'soc-redditHyperlinks-body.tsv' non esiste nella directory corrente.")
        return {}

    df = pd.read_csv('soc-redditHyperlinks-body.tsv', sep='\t')

    # Rimuoviamo eventuali righe con valori mancanti
    df = df.dropna(subset=['SOURCE_SUBREDDIT', 'TARGET_SUBREDDIT'])

    # Insieme di tutti i nodi (sia sorgenti che destinazioni)
    links = set(df['SOURCE_SUBREDDIT']) | set(df['TARGET_SUBREDDIT'])

    # Inizializzazione della lista di adiacenza
    adjacency_list = {link: set() for link in links}

    # Costruzione del grafo semplice non orientato
    for source, target in zip(df['SOURCE_SUBREDDIT'], df['TARGET_SUBREDDIT']):

        # Eliminazione dei self-loop e aggiunta dei collegamenti bidirezionali
        if source != target:
            adjacency_list[source].add(target)
            adjacency_list[target].add(source)

    print("Grado Medio del grafo:", sum(len(neighbors) for neighbors in adjacency_list.values()) / len(adjacency_list))
    
    
    
    # # LIMITAZIONE PER TESTING
    # selected_nodes = set(list(adjacency_list.keys())[:10000])

    # adjacency_list = {
    #     node: adjacency_list[node] & selected_nodes
    #     for node in selected_nodes
    # }
    
    plot_network(adjacency_list)
    return adjacency_list

# Selezione del budget k in base al numero di nodi nel grafo.
def select_budget(adjacency_list, costs, budget_strategy=1):

    total_cost = sum(costs.values())
    print(total_cost)
    nodes = len(adjacency_list.keys())


    k = total_cost * (0.01 * budget_strategy)
    

    if budget_strategy is None:
       budget_strategy= int(input(f"Seleziona il budget k (k sarà moltiplicato per il 2,5% del costo totale della rete):\n"))
       
    return int(k)


#Selezione della funzione di costo e calcolo dei costi per ogni nodo in base alla funzione selezionata.
def select_cost_function(adjacency_list, input_cost_function=None):
    if input_cost_function is None:
        print("Seleziona la funzione di costo:")
        print("1. Valore randomico da 1 a 10")
        print("2. Grado del nodo diviso 2")

        input_cost_function = int(input("Inserisci il numero corrispondente alla funzione di costo desiderata (1 0 2): ")   )
    
    costs = {}

    if input_cost_function not in [1, 2 ]:
        print("Input non valido. Verrà selezionata la prima funzione di costo.")
        input_cost_function = 1 

    if input_cost_function == 1:
       for node in adjacency_list:
           costs[node] = random.randint(1, 10)
    elif input_cost_function == 2:
        for node in adjacency_list:
            costs[node] = len(adjacency_list[node]) / 2

    return costs


# Selezione della strategia di selezione del seed set e calcolo del seed set in base alla strategia selezionata.
def calculate_seed_set(adjacency_list, costs, k, algorithm_strategy=None):
 

    if algorithm_strategy is None:
        print("Scelta della strategia di selezione del seed set:")
        print("1. Algoritmo Greedy")
        print("2. WTSS (Weighted Target Set Selection)")
        print("3. Algoritmo Da Implementare")
        algorithm_strategy = int(input("Inserisci il numero corrispondente alla strategia desiderata"))  

        
    # Se l'input non è valido si ricade su Greedy. 
    if algorithm_strategy not in [1, 2, 3]:
        print("Input non valido. Verrà selezionata la prima strategia.")
        algorithm_strategy = 1

    if algorithm_strategy == 1:
        seedSet = algorithms.greedy_algorithm(adjacency_list, costs, k)
    elif algorithm_strategy == 2:
        seedSet = algorithms.wtss_algorithm(adjacency_list, costs, k)
    elif algorithm_strategy == 3:
        seedSet = algorithms.custom_algorithm(adjacency_list, costs, k)
    return seedSet

def print_graph(algorithm_strategy, cost_function, adjacency_list,
                activated_nodes_for_budget, 
                removed_edges,activated_nodes_for_budget_edge,
                removed_vertex, activated_nodes_for_budget_vertex):

    if algorithm_strategy == 1:
        algorithm_name = "Greedy"
    elif algorithm_strategy == 2:
        algorithm_name = "WTSS"
    elif algorithm_strategy == 3:
        algorithm_name = "CADS"

    if cost_function == 1:
        cost_function_name = "Random Cost"
    elif cost_function == 2:
        cost_function_name = "Degree Cost"

    total_nodes = len(adjacency_list)
    yaxis = len(adjacency_list) + 1000


    budgets = list(activated_nodes_for_budget.keys())
    active_nodes = list(activated_nodes_for_budget.values())
    active_nodes_edge = list(activated_nodes_for_budget_edge.values())
    active_nodes_vertex = list(activated_nodes_for_budget_vertex.values())
    total_edges = algorithms.get_total_edges(adjacency_list)
    
    plt.figure()

    # Grafo originale
    plt.plot(
        budgets,
        active_nodes,
        marker='o',
        linestyle="-",
        label="Grafo originale"
    )

    # Grafo con archi rimossi
    plt.plot(
        budgets,
        active_nodes_edge,
        marker='s',
        linestyle="--",
        label="Grafo con archi rimossi"
    )

    # Grafo con nodi rimossi
    plt.plot(
            budgets,
            active_nodes_vertex,
            marker='X',
            linestyle="--",
            label="Grafo con nodi rimossi"
        )
    

    plt.xlabel("Budget k")
    plt.ylabel("Numero di nodi attivati")
    plt.title(
        f"{algorithm_name} - {cost_function_name}\n"
        f"Archi rimossi: {removed_edges} / {total_edges} "
        f"Nodi rimossi: {removed_vertex} / {total_nodes}"
    )

    plt.ylim(0, yaxis)

    plt.legend()
    plt.grid(True)

    plt.savefig(
        f"img/algorithm_{algorithm_name}_cost_{cost_function_name}.png"
    )

    plt.close()

def cascade(adjacency_list, cost_array, cost_function = None, algorithm_strategy=None):

    activated_nodes_for_budget ={}
    activated_nodes_for_budget_edge={}
    removed_edges,modified_graph_edges = algorithms.remove_random_edges(adjacency_list)
    activated_nodes_for_budget_vertex={}

    for budget_strategy in range(1, 11):
        budget = select_budget(adjacency_list, cost_array, budget_strategy)
       
        seedSet = calculate_seed_set(adjacency_list, cost_array, budget,algorithm_strategy)
       
        actual_cost = sum(cost_array[node] for node in seedSet)

        print(f"Seed selezionati: {len(seedSet)}")
        print(f"Budget disponibile: {budget}")
        print(f"Costo effettivo: {actual_cost}")
        print(f"Budget rispettato: {actual_cost <= budget}")


        active_nodes = algorithms.majority_cascade(adjacency_list, seedSet)
        activated_nodes_for_budget[budget] = active_nodes
        print(f"Numero di nodi attivi dopo la cascata: {active_nodes}")    

        modified_activated_edges = algorithms.majority_cascade(modified_graph_edges, seedSet)
        activated_nodes_for_budget_edge[budget] = modified_activated_edges
        print(f"Numero di nodi attivi dopo la cascata per {removed_edges} archi rimossi: {modified_activated_edges}")    

        removed_vertex,modified_graph_vertex = algorithms.remove_random_vertex(adjacency_list,seedSet)

        modified_activated_vertex = algorithms.majority_cascade(modified_graph_vertex, seedSet)
        activated_nodes_for_budget_vertex[budget] = modified_activated_vertex
        print(f"Numero di nodi attivi dopo la cascata per {removed_vertex} nodi rimossi: {modified_activated_vertex}")    


    print_graph(algorithm_strategy, cost_function,
                adjacency_list, activated_nodes_for_budget,
                removed_edges,activated_nodes_for_budget_edge,
                removed_vertex,activated_nodes_for_budget_vertex)

    return adjacency_list,activated_nodes_for_budget

def main():
    for cost in range(1, 3):
        activated_for_algs = {}
        adjacency_list = build_adjacency_list()
        costs = select_cost_function(adjacency_list, cost)

        for alg in range(1, 4):
            adjacency_list, activated_nodes_for_budget = cascade(
                adjacency_list, 
                costs, 
                cost_function=cost,
                algorithm_strategy=alg
            )
            activated_for_algs[alg] = activated_nodes_for_budget

        if cost == 1:
            cost_function_name = "Random Cost"
        elif cost == 2:
            cost_function_name = "Degree Cost"

        total_nodes = len(adjacency_list)
        yaxis = len(adjacency_list) + 1000

        #Budget (keys) uguali per ogni alg
        budgets = list(activated_for_algs[1].keys())

        plt.figure()

        plt.plot(
            budgets,
            list(activated_for_algs[1].values()),
            marker='o',
            linestyle="-",
            label="Algoritmo Greedy"
        )

        plt.plot(
            budgets,
            list(activated_for_algs[2].values()),
            marker='s',
            linestyle="--",
            label="Algoritmo WTSS"
        )

        plt.plot(
            budgets,
            list(activated_for_algs[3].values()),
            marker='X',
            linestyle="--",
            label="Algoritmo CADS"
        )

        plt.xlabel("Budget k")
        plt.ylabel("Numero di nodi attivati")
        plt.title(f"Comparazione algoritmi, {cost_function_name}")

        plt.ylim(0, yaxis)
        plt.legend()
        plt.grid(True)

        plt.savefig(f"img/Comparazione algoritmi,{cost_function_name}.png")
        plt.close()


if __name__ == "__main__":
    main()
