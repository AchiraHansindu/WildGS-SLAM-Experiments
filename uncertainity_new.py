import torch
import torch.nn as nn
import torch.nn.functional as F

class LearnableDropout(nn.Module):
    """Learnable dropout rate that adapts during training"""
    def __init__(self, initial_p: float = 0.15):
        super(LearnableDropout, self).__init__()
        # Initialize dropout rate as a learnable parameter (in logit space for stability)
        # logit(p) = log(p / (1-p))
        initial_logit = torch.log(torch.tensor(initial_p / (1.0 - initial_p)))
        self.dropout_logit = nn.Parameter(initial_logit)
        
    def get_dropout_rate(self):
        """Convert logit to probability using sigmoid"""
        # p = sigmoid(logit) = 1 / (1 + exp(-logit))
        return torch.sigmoid(self.dropout_logit)
    
    def forward(self, x):
        """Apply dropout with learnable rate"""
        if self.training:
            dropout_rate = self.get_dropout_rate()
            # Clamp dropout rate to reasonable range [0.05, 0.5]
            dropout_rate = torch.clamp(dropout_rate, 0.05, 0.5)
            
            # Manual dropout implementation to preserve gradient flow
            # We can't use F.dropout with a tensor p value, so we implement it manually
            mask = torch.bernoulli(torch.ones_like(x) * (1 - dropout_rate))
            # Scale by 1/(1-p) during training to maintain expected value
            return x * mask / (1 - dropout_rate)
        else:
            return x

class MLPNetwork(nn.Module):
    def __init__(self, input_dim: int = 384, hidden_dim: int = 64, output_dim: int = 1, 
                 net_depth: int = 2, net_activation=F.relu, weight_init: str = 'he_uniform',
                 initial_dropout: float = 0.15):
        super(MLPNetwork, self).__init__()
        
        self.output_layer_input_dim = hidden_dim
        self.net_depth = net_depth
        
        # Initialize MLP layers with LayerNorm for better stability
        self.layers = nn.ModuleList()
        self.norms = nn.ModuleList()
        self.dropouts = nn.ModuleList()  # NEW: Learnable dropout layers
        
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
            self.norms.append(nn.LayerNorm(hidden_dim))
            # NEW: Add learnable dropout for each layer
            self.dropouts.append(LearnableDropout(initial_p=initial_dropout))
        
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
        
        # Pass through MLP layers with layer normalization and learnable dropout
        for layer, norm, dropout in zip(self.layers, self.norms, self.dropouts):
            x = layer(x)
            x = norm(x)
            x = self.net_activation(x)
            x = dropout(x)  # NEW: Apply learnable dropout

        # Pass through output layer and apply softplus activation
        x = self.output_layer(x)
        x = self.softplus(x)

        # Reshape output to original dimensions
        if input_with_batch_dim:
            x = x.view(batch_size, H, W)
        else:
            x = x.view(H, W)

        return x
    
    def get_dropout_rates(self):
        """Get current dropout rates for all layers"""
        rates = []
        for dropout in self.dropouts:
            rate = torch.sigmoid(dropout.dropout_logit).item()
            rates.append(rate)
        return rates
    
    def print_dropout_info(self):
        """Print current dropout rates for monitoring"""
        rates = self.get_dropout_rates()
        print(f"Learned Dropout Rates: ", end="")
        for i, rate in enumerate(rates):
            print(f"Layer{i+1}={rate:.4f} ", end="")
        print()

def generate_uncertainty_mlp(n_features: int) -> MLPNetwork:
    # Create and return an MLP network with the specified input dimensions
    network = MLPNetwork(input_dim=n_features).cuda()
    return network