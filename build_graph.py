import pandas as pd
import networkx as nx
import ast

def build_knowledge_graph():
    G = nx.Graph()
    chunksize = 1000

    # Process Products
    print("Processing products...")
    products_df = pd.read_csv('products.csv')
    for _, row in products_df.iterrows():
        product_id = row['product_id']
        G.add_node(product_id, node_type='Product', **row.to_dict())

        # Add Category node and edge
        category = row['category']
        if pd.notna(category):
            G.add_node(category, node_type='Category')
            G.add_edge(product_id, category, relationship='BELONGS_TO_CATEGORY')

        # Add Tier node and edge
        tier = row['tier']
        if pd.notna(tier):
            G.add_node(tier, node_type='Tier')
            G.add_edge(product_id, tier, relationship='HAS_TIER')
            
        # Add Channel nodes and edges
        channels = row['channels']
        if pd.notna(channels):
            try:
                channel_list = ast.literal_eval(channels)
                for channel in channel_list:
                    G.add_node(channel, node_type='Channel')
                    G.add_edge(product_id, channel, relationship='OFFERED_THROUGH')
            except (ValueError, SyntaxError):
                pass # Ignore if channels are not in a valid list format

        # Add MerchantIndustry node and edge
        merchant_industry = row['merchant_industry']
        if pd.notna(merchant_industry):
            G.add_node(merchant_industry, node_type='MerchantIndustry')
            G.add_edge(product_id, merchant_industry, relationship='APPLIES_TO_INDUSTRY')


    # Process Customers
    print("Processing customers...")
    for chunk in pd.read_csv('customers.csv', chunksize=chunksize):
        for _, row in chunk.iterrows():
            user_id = row['user_id']
            G.add_node(user_id, node_type='User', **row.to_dict())

    # Process Adoption Logs
    print("Processing adoption logs...")
    for chunk in pd.read_csv('adoption_logs.csv', chunksize=chunksize):
        for _, row in chunk.iterrows():
            user_id = row['user_id']
            product_id = row['product_id']
            
            # Ensure user and product nodes exist before adding an edge
            if G.has_node(user_id) and G.has_node(product_id):
                # Add edge with all log data as attributes
                edge_data = row.to_dict()
                
                # Add a general relationship type
                edge_data['relationship'] = 'INTERACTED_WITH'
                if edge_data['adopted']:
                    edge_data['relationship'] = 'ADOPTED'

                # Remove redundant keys if they are already node identifiers
                if 'user_id' in edge_data:
                    del edge_data['user_id']
                if 'product_id' in edge_data:
                    del edge_data['product_id']

                G.add_edge(user_id, product_id, **edge_data)

    print(f"Graph built with {G.number_of_nodes()} nodes and {G.number_of_edges()} edges.")
    
    # Save the graph
    import pickle
    print("Saving graph to knowledge_graph.gpickle...")
    with open("knowledge_graph.gpickle", "wb") as f:
        pickle.dump(G, f)
    print("Graph saved successfully.")

if __name__ == '__main__':
    build_knowledge_graph()