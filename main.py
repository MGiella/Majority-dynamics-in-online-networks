import os
import random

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
def select_budget(adjacency_list):

    nodes = len(adjacency_list.keys())

    k1 = nodes * 0.1 * 3
    k2 = nodes * 0.1 * 2   
    k3 = nodes * 0.1 * 1

    input_k = input(f"Seleziona il budget k (1, 2 o 3):\n1. {int(k1)}\n2. {int(k2)}\n3. {int(k3)}\n")

    if input_k == "1":
        return int(k1)
    elif input_k == "2":
        return int(k2)
    elif input_k == "3":
        return int(k3)
    else:
        print("Input non valido. Verrà selezionato il primo budget.")
        return int(k1)


#Selezione della funzione di costo e calcolo dei costi per ogni nodo in base alla funzione selezionata.
def select_cost_function(adjacency_list):
    print("Seleziona la funzione di costo:")
    print("1. Valore randomico da 1 a 10")
    print("2. Grado del nodo diviso 2")

    input_cost_function = input("Inserisci il numero corrispondente alla funzione di costo desiderata (1 0 2): ")
    costs = {}

    if input_cost_function not in ["1", "2"]:
        print("Input non valido. Verrà selezionata la prima funzione di costo.")
        input_cost_function = "1"

    if input_cost_function == "1":
       for node in adjacency_list:
           costs[node] = random.randint(1, 10)
    elif input_cost_function == "2":
        for node in adjacency_list:
            costs[node] = len(adjacency_list[node]) // 2

    return costs


# Selezione della strategia di selezione del seed set e calcolo del seed set in base alla strategia selezionata.
def calculate_seed_set(adjacency_list, costs, k):
    print("Scelta della strategia di selezione del seed set:")
    print("1. Algoritmo Greedy")
    print("2. WTSS (Weighted Target Set Selection)")
    print("3. Algoritmo Da Implementare")

    input_strategy = input("Inserisci il numero corrispondente alla strategia desiderata")  
    if input_strategy not in ["1", "2", "3"]:
        print("Input non valido. Verrà selezionata la prima strategia.")
        input_strategy = "1"
    elif input_strategy == "1":
        seedSet = algorithms.greedy_algorithm(adjacency_list, costs, k)
    elif input_strategy == "2":
        seedSet = algorithms.wtss_algorithm(adjacency_list, costs, k)
    elif input_strategy == "3":
        seedSet = algorithms.custom_algorithm(adjacency_list, costs, k)
    return seedSet

def main():

    adjacency_list = build_adjacency_list()

    #CUT FOR TESTING PURPOSES: Limit the adjacency list to the first 1000 nodes for testing purposes.
    adjacency_list = dict(list(adjacency_list.items())[:1000])
    for node in adjacency_list:
        adjacency_list[node] &= adjacency_list.keys()


    k = select_budget(adjacency_list)
    costs = select_cost_function(adjacency_list)

    seedSet = calculate_seed_set(adjacency_list, costs, k)
    print("Seed set selezionato:", seedSet)

if __name__ == "__main__":
    main()