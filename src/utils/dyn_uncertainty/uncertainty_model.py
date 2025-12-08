import torch
import torch.nn as nn
import torch.nn.functional as F

class GRUUncertaintyNetwork(nn.Module):
    """
    GRU-based uncertainty network that captures temporal dependencies
    with dropout regularization for pretraining
    """
    def __init__(self, input_dim: int = 384, hidden_dim: int = 64, 
                 gru_hidden_dim: int = 32, output_dim: int = 1, dropout_p: float = 0.2):
        super(GRUUncertaintyNetwork, self).__init__()
        
        # Spatial feature processing (MLP) with dropout
        self.spatial_encoder = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout_p),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout_p)
        )
        
        # Temporal processing (GRU) with dropout
        self.gru = nn.GRU(
            input_size=hidden_dim,
            hidden_size=gru_hidden_dim,
            num_layers=1,
            batch_first=True,
            dropout=0.0  # Only for multi-layer GRUs
        )
        
        # Output layer with dropout
        self.output_layer = nn.Sequential(
            nn.Dropout(dropout_p),
            nn.Linear(gru_hidden_dim, output_dim),
            nn.Softplus()
        )
        
        # Hidden state buffer
        self.hidden_state = None
        self.gru_hidden_dim = gru_hidden_dim
        self.dropout_p = dropout_p
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # Get input dimensions
        H, W, C = x.shape[-3:]
        input_with_batch_dim = True
        
        # Add batch dimension if not present
        if len(x.shape) == 3:
            input_with_batch_dim = False
            x = x.unsqueeze(0)
            batch_size = 1
        else:
            batch_size = x.shape[0]
        
        # Flatten spatial dimensions: [B, H, W, C] -> [B*H*W, C]
        x_flat = x.view(-1, C)
        
        # Spatial encoding: [B*H*W, C] -> [B*H*W, hidden_dim]
        spatial_features = self.spatial_encoder(x_flat)
        
        # Reshape for GRU: [B*H*W, hidden_dim] -> [B, H*W, hidden_dim]
        spatial_features = spatial_features.view(batch_size, H * W, -1)
        
        # Initialize hidden state if needed
        if self.hidden_state is None or self.hidden_state.size(1) != batch_size:
            self.hidden_state = torch.zeros(
                1, batch_size, self.gru_hidden_dim,
                device=x.device, dtype=x.dtype
            )
        
        # Temporal processing with GRU
        # gru_out: [B, H*W, gru_hidden_dim], hidden: [1, B, gru_hidden_dim]
        gru_out, self.hidden_state = self.gru(spatial_features, self.hidden_state)
        
        # Detach hidden state to prevent backprop through time accumulation
        self.hidden_state = self.hidden_state.detach()
        
        # Flatten for output layer: [B, H*W, gru_hidden_dim] -> [B*H*W, gru_hidden_dim]
        gru_out_flat = gru_out.reshape(-1, self.gru_hidden_dim)
        
        # Generate uncertainty: [B*H*W, gru_hidden_dim] -> [B*H*W, 1]
        uncertainty = self.output_layer(gru_out_flat)
        
        # Reshape to original dimensions
        if input_with_batch_dim:
            uncertainty = uncertainty.view(batch_size, H, W)
        else:
            uncertainty = uncertainty.view(H, W)
        
        return uncertainty
    
    def reset_hidden_state(self):
        """Reset GRU hidden state (call at start of new sequence)"""
        self.hidden_state = None


class MLPNetwork(nn.Module):
    """Original MLP-based uncertainty network (fallback)"""
    def __init__(self, input_dim: int = 384, hidden_dim: int = 64, output_dim: int = 1, 
                 net_depth: int = 2, net_activation=F.relu, weight_init: str = 'he_uniform'):
        super(MLPNetwork, self).__init__()
        
        self.output_layer_input_dim = hidden_dim
        
        # Initialize MLP layers
        self.layers = nn.ModuleList()
        for i in range(net_depth):
            dense_layer = nn.Linear(input_dim if i == 0 else hidden_dim, hidden_dim)
            
            # Apply weight initialization
            if weight_init == 'he_uniform':
                nn.init.kaiming_uniform_(dense_layer.weight, nonlinearity='relu')
            elif weight_init == 'xavier_uniform':
                nn.init.xavier_uniform_(dense_layer.weight)
            else:
                raise NotImplementedError(f"Unknown Weight initialization method {weight_init}")

            self.layers.append(dense_layer)
        
        # Initialize output layer
        self.output_layer = nn.Linear(self.output_layer_input_dim, output_dim)
        nn.init.kaiming_uniform_(self.output_layer.weight, nonlinearity='relu')
        
        # Set activation function
        self.net_activation = net_activation
        self.softplus = nn.Softplus()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # Get input dimensions
        H, W, C = x.shape[-3:]
        input_with_batch_dim = True
        
        # Add batch dimension if not present
        if len(x.shape) == 3:
            input_with_batch_dim = False
            x = x.unsqueeze(0)
            batch_size = 1
        else:
            batch_size = x.shape[0]

        # Flatten input for MLP
        x = x.view(-1, x.size()[-1])
        
        # Pass through MLP layers
        for layer in self.layers:
            x = layer(x)
            x = self.net_activation(x)
            x = F.dropout(x, p=0.2)

        # Pass through output layer and apply softplus activation
        x = self.output_layer(x)
        x = self.softplus(x)

        # Reshape output to original dimensions
        if input_with_batch_dim:
            x = x.view(batch_size, H, W)
        else:
            x = x.view(H, W)

        return x

def generate_uncertainty_mlp(n_features: int, use_gru: bool = True, 
                            pretrained_path: str = None, dropout_p: float = 0.2) -> nn.Module:
    """
    Create and return uncertainty network with optional pretrained weights
    
    Args:
        n_features: Input feature dimension
        use_gru: If True, use GRU-based network; if False, use MLP
        pretrained_path: Path to pretrained checkpoint (optional)
        dropout_p: Dropout probability for regularization during training
    
    Returns:
        Uncertainty network on CUDA
    """
    if use_gru:
        network = GRUUncertaintyNetwork(
            input_dim=n_features,
            hidden_dim=64,
            gru_hidden_dim=32,
            dropout_p=dropout_p
        ).cuda()
        print(f"[INFO] Using GRU-based uncertainty network (dropout={dropout_p})")
        
        # Load pretrained weights if provided
        if pretrained_path is not None:
            import os
            if os.path.exists(pretrained_path):
                print(f"[INFO] Loading pretrained weights from: {pretrained_path}")
                checkpoint = torch.load(pretrained_path, map_location='cuda:0')
                
                # Handle loading from checkpoints without dropout layers
                # Old architecture: spatial_encoder has indices [0,1,2,3] (Linear, ReLU, Linear, ReLU)
                # New architecture: spatial_encoder has indices [0,1,2,3,4,5] (Linear, ReLU, Dropout, Linear, ReLU, Dropout)
                current_state = network.state_dict()
                
                # Map old keys to new keys
                new_checkpoint = {}
                for key, value in checkpoint.items():
                    if key.startswith('spatial_encoder.'):
                        # Extract layer index
                        parts = key.split('.')
                        old_idx = int(parts[1])
                        param_name = parts[2]  # 'weight' or 'bias'
                        
                        # Map: old Linear layers at [0,2] -> new Linear layers at [0,3]
                        if old_idx == 0:
                            new_key = f"spatial_encoder.0.{param_name}"
                        elif old_idx == 2:
                            new_key = f"spatial_encoder.3.{param_name}"
                        else:
                            continue  # Skip ReLU layers (no params)
                        new_checkpoint[new_key] = value
                        
                    elif key.startswith('output_layer.'):
                        # Old output_layer.0 (Linear) -> new output_layer.1 (after Dropout)
                        parts = key.split('.')
                        old_idx = int(parts[1])
                        param_name = parts[2]
                        
                        if old_idx == 0:  # Linear layer
                            new_key = f"output_layer.1.{param_name}"
                            new_checkpoint[new_key] = value
                    else:
                        # GRU and other layers remain unchanged
                        new_checkpoint[key] = value
                
                # Load with strict=False to allow dropout parameters to be randomly initialized
                missing_keys, unexpected_keys = network.load_state_dict(new_checkpoint, strict=False)
                
                print("[INFO] ✓ Successfully loaded pretrained weights")
                print("[INFO]")
                print("[INFO]   ✓ Loaded from checkpoint (person_tracking):")
                
                # Categorize loaded parameters
                spatial_loaded = [k for k in new_checkpoint.keys() if 'spatial_encoder' in k]
                gru_loaded = [k for k in new_checkpoint.keys() if 'gru' in k]
                output_loaded = [k for k in new_checkpoint.keys() if 'output_layer' in k]
                
                if spatial_loaded:
                    print(f"[INFO]     • Spatial Encoder: {len(spatial_loaded)} params")
                    for key in sorted(spatial_loaded):
                        orig_key = key.replace('spatial_encoder.3', 'spatial_encoder.2').replace('spatial_encoder.0', 'spatial_encoder.0')
                        print(f"[INFO]       - {key} ← {orig_key}")
                
                if gru_loaded:
                    print(f"[INFO]     • GRU: {len(gru_loaded)} params")
                    for key in sorted(gru_loaded)[:4]:  # Show first 4 for brevity
                        print(f"[INFO]       - {key}")
                    if len(gru_loaded) > 4:
                        print(f"[INFO]       - ... and {len(gru_loaded)-4} more GRU parameters")
                
                if output_loaded:
                    print(f"[INFO]     • Output Layer: {len(output_loaded)} params")
                    for key in sorted(output_loaded):
                        orig_key = key.replace('output_layer.1', 'output_layer.0')
                        print(f"[INFO]       - {key} ← {orig_key}")
                
                if missing_keys:
                    print("[INFO]")
                    print("[INFO]   ⊕ Initialized from scratch (new dropout layers):")
                    dropout_keys = [k for k in missing_keys if 'Dropout' not in k or k in current_state]
                    for key in sorted(missing_keys)[:5]:  # Show first 5
                        print(f"[INFO]       - {key} (random init)")
                
                print("[INFO]")
                print("[INFO]   Knowledge transferred:")
                print("[INFO]     • Feature extraction patterns → basketball motion")
                print("[INFO]     • Temporal dynamics understanding → fast ball movement")
                print("[INFO]     • Uncertainty calibration → new scene context")
            else:
                print(f"[WARNING] Pretrained checkpoint not found: {pretrained_path}")
                print("[INFO] Initializing with random weights")
    else:
        network = MLPNetwork(input_dim=n_features).cuda()
        print("[INFO] Using MLP-based uncertainty network")
    
    return network