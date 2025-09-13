import pickle
import networkx as nx
import pandas as pd
from networkx.algorithms import community

def load_graph(path="knowledge_graph.gpickle"):
    """Loads a NetworkX graph from a pickle file."""
    print(f"Loading knowledge graph from {path}...")
    with open(path, "rb") as f:
        return pickle.load(f)

def calculate_pagerank(G):
    """Calculates PageRank for all nodes in the graph."""
    print("Calculating PageRank...")
    return nx.pagerank(G)

def calculate_degree_centrality(G):
    """Calculates Degree Centrality for all nodes in the graph."""
    print("Calculating Degree Centrality...")
    return nx.degree_centrality(G)

def calculate_betweenness_centrality(G):
    """Calculates Betweenness Centrality for all nodes."""
    print("Calculating Betweenness Centrality...")
    return nx.betweenness_centrality(G)

def calculate_clustering_coefficient(G):
    """Calculates the Clustering Coefficient for all nodes."""
    print("Calculating Clustering Coefficient... (This might take a while)")
    return nx.clustering(G)

def detect_communities(G):
    """Detects communities using the Louvain method."""
    print("Detecting communities using Louvain method...")
    communities = community.louvain_communities(G)
    # Create a mapping from node to community id
    node_community = {}
    for i, comm in enumerate(communities):
        for node in comm:
            node_community[node] = i
    return node_community

def generate_graph_features(G):
    """
    Generates a DataFrame with graph-based features for nodes.
    """
    # Calculate individual features
    pagerank = calculate_pagerank(G)
    degree_centrality = calculate_degree_centrality(G)
    betweenness_centrality = calculate_betweenness_centrality(G)
    clustering_coefficient = calculate_clustering_coefficient(G)
    communities = detect_communities(G)

    # Create DataFrames from dictionaries
    pagerank_df = pd.DataFrame.from_dict(pagerank, orient='index', columns=['pagerank'])
    degree_centrality_df = pd.DataFrame.from_dict(degree_centrality, orient='index', columns=['degree_centrality'])
    betweenness_centrality_df = pd.DataFrame.from_dict(betweenness_centrality, orient='index', columns=['betweenness_centrality'])
    clustering_coefficient_df = pd.DataFrame.from_dict(clustering_coefficient, orient='index', columns=['clustering_coefficient'])
    community_df = pd.DataFrame.from_dict(communities, orient='index', columns=['community'])

    # Combine all features
    print("Combining features...")
    features_df = pagerank_df.join(degree_centrality_df)\
                             .join(betweenness_centrality_df)\
                             .join(clustering_coefficient_df)\
                             .join(community_df)

    return features_df

def filter_nodes_by_type(G, features_df, node_types_to_keep=['User', 'Product']):
    """Filters the features DataFrame to keep only specified node types."""
    print(f"Filtering for {', '.join(node_types_to_keep)} nodes...")
    node_types = nx.get_node_attributes(G, 'node_type')
    nodes_to_keep = [node for node, ntype in node_types.items() if ntype in node_types_to_keep]
    return features_df.loc[features_df.index.isin(nodes_to_keep)]

def save_features_to_csv(features_df, path="graph_features.csv"):
    """Saves the features DataFrame to a CSV file."""
    print(f"Saving features to {path}...")
    features_df.to_csv(path)
    print("Graph features saved successfully.")

if __name__ == '__main__':
    # Load the graph
    G = load_graph()

    # Generate features
    features_df = generate_graph_features(G)

    # Filter for only User and Product nodes
    filtered_features_df = filter_nodes_by_type(G, features_df)

    # Save to CSV
    save_features_to_csv(filtered_features_df)