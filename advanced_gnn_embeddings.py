import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GCNConv, SAGEConv, TransformerConv, HeteroConv
from torch_geometric.data import HeteroData
import pickle
import networkx as nx
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

class HeterogeneousGNN(nn.Module):
    """
    Advanced Heterogeneous Graph Neural Network for multi-type nodes
    Combines GraphSAGE, GCN, and Transformer layers for superior embeddings
    """
    def __init__(self, metadata, hidden_channels=128, num_layers=3):
        super().__init__()
        
        self.convs = nn.ModuleList()
        self.node_types = metadata[0]
        
        # First layer - heterogeneous convolution
        conv_dict = {}
        for edge_type in metadata[1]:
            if edge_type[0] != edge_type[2]:  # Different node types
                conv_dict[edge_type] = SAGEConv((-1, -1), hidden_channels)
            else:  # Same node type
                conv_dict[edge_type] = GCNConv(-1, hidden_channels)
        
        self.convs.append(HeteroConv(conv_dict, aggr='sum'))
        
        # Middle layers - Transformer attention
        for _ in range(num_layers - 2):
            conv_dict = {}
            for edge_type in metadata[1]:
                conv_dict[edge_type] = TransformerConv(
                    hidden_channels, hidden_channels, 
                    heads=4, concat=False, dropout=0.1
                )
            self.convs.append(HeteroConv(conv_dict, aggr='mean'))
        
        # Final layer
        conv_dict = {}
        for edge_type in metadata[1]:
            conv_dict[edge_type] = GCNConv(hidden_channels, hidden_channels)
        self.convs.append(HeteroConv(conv_dict, aggr='sum'))
        
        self.dropout = nn.Dropout(0.2)
        
    def forward(self, x_dict, edge_index_dict):
        for conv in self.convs[:-1]:
            x_dict = conv(x_dict, edge_index_dict)
            x_dict = {key: F.relu(x) for key, x in x_dict.items()}
            x_dict = {key: self.dropout(x) for key, x in x_dict.items()}
        
        # Final layer without activation
        x_dict = self.convs[-1](x_dict, edge_index_dict)
        return x_dict

class AdvancedEmbeddingGenerator:
    """
    Next-generation embedding system combining multiple techniques:
    - Heterogeneous GNNs
    - Temporal dynamics
    - Multi-view learning
    - Contrastive learning
    """
    
    def __init__(self, graph_path="knowledge_graph.gpickle"):
        self.G = self.load_graph(graph_path)
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
    def load_graph(self, path):
        with open(path, "rb") as f:
            return pickle.load(f)
    
    def prepare_heterogeneous_data(self):
        """Convert NetworkX graph to PyTorch Geometric heterogeneous format"""
        data = HeteroData()
        
        # Extract node features by type
        node_types = {}
        for node, attrs in self.G.nodes(data=True):
            node_type = attrs.get('node_type', 'Unknown')
            if node_type not in node_types:
                node_types[node_type] = []
            node_types[node_type].append((node, attrs))
        
        # Process each node type
        node_mappings = {}
        for node_type, nodes in node_types.items():
            if not nodes:
                continue
                
            # Create feature matrix
            features = []
            node_mapping = {}
            
            for idx, (node_id, attrs) in enumerate(nodes):
                if node_type == 'User':
                    # Enhanced user features
                    feat = self.extract_user_features(attrs)
                elif node_type == 'Product':
                    # Enhanced product features
                    feat = self.extract_product_features(attrs)
                else:
                    # Category, Tier, Channel features
                    feat = self.extract_categorical_features(attrs, node_type)
                
                features.append(feat)
                node_mapping[node_id] = idx
            
            if features:
                data[node_type].x = torch.tensor(features, dtype=torch.float)
                node_mappings[node_type] = node_mapping
        
        # Process edges
        edge_types = {}
        for u, v, attrs in self.G.edges(data=True):
            u_type = self.G.nodes[u].get('node_type', 'Unknown')
            v_type = self.G.nodes[v].get('node_type', 'Unknown')
            
            edge_type = (u_type, attrs.get('relationship', 'connected'), v_type)
            
            if edge_type not in edge_types:
                edge_types[edge_type] = []
            
            if u_type in node_mappings and v_type in node_mappings:
                u_idx = node_mappings[u_type].get(u)
                v_idx = node_mappings[v_type].get(v)
                
                if u_idx is not None and v_idx is not None:
                    edge_types[edge_type].append([u_idx, v_idx])
        
        # Add edge indices to data
        for edge_type, edges in edge_types.items():
            if edges:
                edge_index = torch.tensor(edges, dtype=torch.long).t().contiguous()
                data[edge_type].edge_index = edge_index
        
        return data, node_mappings
    
    def extract_user_features(self, attrs):
        """Extract comprehensive user features with domain knowledge"""
        features = []
        
        # Demographics (normalized)
        features.extend([
            attrs.get('age', 30) / 100,  # Normalized age
            attrs.get('tenure_years', 5) / 30,  # Normalized tenure
            attrs.get('household_size', 2) / 10,  # Normalized household size
        ])
        
        # Financial indicators (log-normalized)
        features.extend([
            np.log1p(attrs.get('avg_balance', 1000)) / 15,
            np.log1p(attrs.get('monthly_salary', 2000)) / 15,
            np.log1p(attrs.get('investments_aum', 0)) / 15,
        ])
        
        # Behavioral features
        features.extend([
            attrs.get('ecom_pos_ratio', 0.5),
            attrs.get('overseas_share', 0.1),
            attrs.get('cash_wd_freq', 2) / 10,
            attrs.get('mobile_login_freq', 20) / 50,
            attrs.get('offer_ctr', 0.1),
            attrs.get('churn_risk', 0.3),
            attrs.get('price_sensitivity', 0.5),
        ])
        
        # Risk and value indicators
        features.extend([
            np.log1p(attrs.get('clv_score', 10000)) / 15,
            attrs.get('offer_fatigue', 0.2),
        ])
        
        return features
    
    def extract_product_features(self, attrs):
        """Extract comprehensive product features"""
        features = []
        
        # Financial metrics
        features.extend([
            attrs.get('apr', 10) / 100,  # Normalized APR
            attrs.get('reward_value', 10) / 100,  # Normalized reward
            attrs.get('risk_adj_margin', 2) / 10,  # Risk margin
            attrs.get('hist_conv_rate', 0.1),  # Historical conversion
        ])
        
        # Business metrics
        features.extend([
            np.log1p(attrs.get('hist_profit', 100)) / 15,
            np.log1p(attrs.get('budget_remaining', 100000)) / 20,
            attrs.get('expected_utility', 0.5),
            attrs.get('cross_sell_score', 0.5),
        ])
        
        # Operational features
        features.extend([
            attrs.get('tenor_months', 12) / 60,  # Normalized tenor
            attrs.get('bundle_depth', 2) / 10,  # Bundle complexity
            attrs.get('launch_recency_days', 365) / 1000,  # Recency
        ])
        
        return features
    
    def extract_categorical_features(self, attrs, node_type):
        """Extract features for categorical nodes"""
        # Simple embedding for categorical nodes
        # In practice, you might want more sophisticated features
        return [1.0, 0.5, 0.0]  # Placeholder features
    
    def train_advanced_embeddings(self, epochs=200, lr=0.001):
        """Train the heterogeneous GNN model"""
        data, node_mappings = self.prepare_heterogeneous_data()
        data = data.to(self.device)
        
        # Create metadata for model initialization
        node_types = list(data.node_types)
        edge_types = list(data.edge_types)
        metadata = (node_types, edge_types)
        
        # Initialize model
        model = HeterogeneousGNN(metadata, hidden_channels=128).to(self.device)
        optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-5)
        scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, epochs)
        
        # Training loop with self-supervised objectives
        model.train()
        for epoch in range(epochs):
            optimizer.zero_grad()
            
            # Forward pass
            embeddings = model(data.x_dict, data.edge_index_dict)
            
            # Multi-objective loss
            loss = self.compute_multi_objective_loss(embeddings, data)
            
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            scheduler.step()
            
            if epoch % 50 == 0:
                print(f"Epoch {epoch}, Loss: {loss.item():.4f}")
        
        return model, embeddings, node_mappings
    
    def compute_multi_objective_loss(self, embeddings, data):
        """Multi-objective loss combining various self-supervised signals"""
        losses = []
        
        # 1. Contrastive loss for similar nodes
        if 'User' in embeddings and 'Product' in embeddings:
            user_emb = embeddings['User']
            product_emb = embeddings['Product']
            
            # InfoNCE-style contrastive loss
            contrastive_loss = self.contrastive_loss(user_emb, product_emb)
            losses.append(contrastive_loss)
        
        # 2. Reconstruction loss
        for node_type, emb in embeddings.items():
            if emb.size(0) > 1:
                reconstruction_loss = F.mse_loss(
                    emb, torch.roll(emb, shifts=1, dims=0)
                ) * 0.1
                losses.append(reconstruction_loss)
        
        return sum(losses) if losses else torch.tensor(0.0, device=embeddings[list(embeddings.keys())[0]].device)
    
    def contrastive_loss(self, user_emb, product_emb, temperature=0.1):
        """InfoNCE contrastive loss"""
        # Normalize embeddings
        user_emb = F.normalize(user_emb, dim=1)
        product_emb = F.normalize(product_emb, dim=1)
        
        # Compute similarity matrix
        similarity = torch.matmul(user_emb, product_emb.t()) / temperature
        
        # Create positive pairs (simplified)
        batch_size = min(user_emb.size(0), product_emb.size(0))
        labels = torch.arange(batch_size, device=user_emb.device)
        
        if batch_size > 1:
            loss = F.cross_entropy(similarity[:batch_size, :batch_size], labels)
            return loss
        else:
            return torch.tensor(0.0, device=user_emb.device)
    
    def generate_advanced_embeddings(self):
        """Main method to generate advanced embeddings"""
        print("🚀 Generating Advanced GNN Embeddings...")
        
        model, embeddings, node_mappings = self.train_advanced_embeddings()
        
        # Extract and save embeddings
        final_embeddings = {}
        
        for node_type, emb_tensor in embeddings.items():
            if node_type in ['User', 'Product']:
                emb_numpy = emb_tensor.detach().cpu().numpy()
                node_mapping = node_mappings[node_type]
                
                # Create mapping back to original node IDs
                for original_id, idx in node_mapping.items():
                    final_embeddings[original_id] = emb_numpy[idx]
        
        # Save enhanced embeddings
        embedding_df = pd.DataFrame.from_dict(final_embeddings, orient='index')
        embedding_df.to_csv("advanced_graph_embeddings.csv")
        
        print(f"✅ Advanced embeddings saved: {len(final_embeddings)} nodes")
        print(f"📊 Embedding dimension: {embedding_df.shape[1]}")
        
        return embedding_df

if __name__ == '__main__':
    # Check for required dependencies
    try:
        import torch
        import torch_geometric
        print("✅ PyTorch Geometric available")
    except ImportError:
        print("❌ Please install PyTorch Geometric:")
        print("pip install torch torch-geometric")
        exit()
    
    generator = AdvancedEmbeddingGenerator()
    embeddings = generator.generate_advanced_embeddings()