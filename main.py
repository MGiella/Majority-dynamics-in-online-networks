import pandas as pd


##Dal grafo orientato, costruisco un grafo semplice non orientato, eliminando i self-loop e aggiungendo i collegamenti bidirezionali.
def build_adjacency_list():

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

    return adjacency_list

def main():
    adjacency_list = build_adjacency_list()
