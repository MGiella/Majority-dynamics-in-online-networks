import os
import random
import sys  
import matplotlib.pyplot as plt

import pandas as pd

import algorithms


##Dal grafo orientato, costruisco un grafo semplice non orientato, eliminando i self-loop e aggiungendo i collegamenti bidirezionali.
def build_adjacency_list():

    # Controllo se il file 'adjacency_list.pkl' esiste nella directory corrente.
    # Se non esiste, creo la lista di adiacenza dal tsv e la salvo in un file pickle per usi futuri.
    # Altrimenti, carico la lista di adiacenza dal file pickle.
    if not os.path.exists('adjacency_list.pkl'):
        print("Il file 'adjacency_list.pkl' non esiste nella directory corrente. Creazione della lista di adiacenza...")
    else:
        print("Caricamento della lista di adiacenza dal file 'adjacency_list.pkl'...")
        adjacency_list = pd.read_pickle('adjacency_list.pkl')
        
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

    pd.to_pickle(adjacency_list, 'adjacency_list.pkl')
    print("Grado Medio del grafo:", sum(len(neighbors) for neighbors in adjacency_list.values()) / len(adjacency_list))
    return adjacency_list

# Selezione del budget k in base al numero di nodi nel grafo.
def select_budget(adjacency_list, budget_strategy=None):

    nodes = len(adjacency_list.keys())

    k1 = nodes * 0.1 * 3
    k2 = nodes * 0.1 * 2   
    k3 = nodes * 0.1 * 1

    if budget_strategy is None:
       budget_strategy= int(input(f"Seleziona il budget k (1, 2 o 3):\n1. {int(k1)}\n2. {int(k2)}\n3. {int(k3)}\n"))
       
    if budget_strategy == 1:
        return int(k1)
    elif budget_strategy == 2:
        return int(k2)
    elif budget_strategy == 3:
        return int(k3)
    else:
        print("Input non valido. Verrà selezionato il primo budget.")
        return int(k1)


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
            costs[node] = len(adjacency_list[node]) // 2

    return costs


# Selezione della strategia di selezione del seed set e calcolo del seed set in base alla strategia selezionata.
def calculate_seed_set(adjacency_list, costs, k, algorithm_strategy=None):
    print("Scelta della strategia di selezione del seed set:")
    print("1. Algoritmo Greedy")
    print("2. WTSS (Weighted Target Set Selection)")
    print("3. Algoritmo Da Implementare")

    if algorithm_strategy is None:
        algorithm_strategy = int(input("Inserisci il numero corrispondente alla strategia desiderata"))  

        
    if algorithm_strategy not in [1, 2, 3]:
        print("Input non valido. Verrà selezionata la prima strategia.")
        algorithm_strategy = 1
    elif algorithm_strategy == 1:
        seedSet = algorithms.greedy_algorithm(adjacency_list, costs, k)
    elif algorithm_strategy == 2:
        seedSet = algorithms.wtss_algorithm(adjacency_list, costs, k)
    elif algorithm_strategy == 3:
        seedSet = algorithms.custom_algorithm(adjacency_list, costs, k)
    return seedSet

def print_graph(adjacency_list, seed_set, active_nodes, budget):   
   # Creazione del grafico

    plt.plot([budget], [active_nodes], marker='o',linestyle="-")

    plt.xlabel("Budget k")
    plt.ylabel("Numero di nodi attivati")
    plt.title("Majority Cascade - Influence Diffusion")

    plt.grid(True)
    plt.show()
    plt.savefig(f"graph_budget_{budget}.png")



def main(cost_function=None, algorithm_strategy=None):

    adjacency_list = build_adjacency_list()

    #CUT FOR TESTING PURPOSES: Limit the adjacency list to the first 1000 nodes for testing purposes.
    adjacency_list = dict(list(adjacency_list.items())[:10000])
    for node in adjacency_list:
        adjacency_list[node] &= adjacency_list.keys()

    for budget_strategy in [1, 2, 3]:
        budget = select_budget(adjacency_list, budget_strategy)
        costs = select_cost_function(adjacency_list,cost_function)
        seedSet = calculate_seed_set(adjacency_list, costs, budget,algorithm_strategy)
        active_nodes = algorithms.majority_cascade(adjacency_list, seedSet)
        print(f"Numero di nodi attivi dopo la cascata: {active_nodes}")    

        print_graph(adjacency_list, seedSet, active_nodes, budget)

if __name__ == "__main__":
    cost= int(sys.argv[1])
    algorithm_strategy= int(sys.argv[2])
    main(cost_function=cost, algorithm_strategy=algorithm_strategy)
