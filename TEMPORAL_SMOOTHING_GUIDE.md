# Temporal Smoothing Implementation for Uncertainty Estimation

## Overview
Added **Exponential Moving Average (EMA)** temporal smoothing to the uncertainty estimation network to reduce flickering and improve temporal consistency.

## Implementation Details

### Key Features:
1. **Exponential Moving Average (EMA)**
   - Formula: `smoothed = α * current + (1-α) * previous`
   - Default α = 0.3 (30% current frame, 70% history)
   - Smooth temporal transitions without heavy computation

2. **Online Processing**
   - No buffering required (memory efficient)
   - Single previous frame stored
   - Compatible with real-time SLAM

3. **Automatic State Management**
   - Auto-initializes on first frame
   - Handles shape mismatches gracefully
   - Detached gradients to avoid backprop issues

### Parameters:
- `temporal_smoothing`: bool = True (enable/disable)
- `temporal_alpha`: float = 0.3 (EMA weight, range 0-1)
  - Lower α → more smoothing (slower response)
  - Higher α → less smoothing (faster response)
- `temporal_window`: int = 5 (reserved for future moving average)

### Methods:
- `reset_temporal_state()`: Clear history (call at sequence start)
- `get_temporal_info()`: Check current temporal state

## Usage

### Test on existing dataset:
```bash
python run.py ./configs/Dynamic/Wild_SLAM_Mocap/person_tracking_temporal.yaml
```

### Compare with baseline:
```bash
# Original (no temporal smoothing)
python run.py ./configs/Dynamic/Wild_SLAM_Mocap/person_tracking.yaml

# With temporal smoothing
python run.py ./configs/Dynamic/Wild_SLAM_Mocap/person_tracking_temporal.yaml

# Evaluate
python scripts_run/summarize_pose_eval.py
```

### Adjust smoothing strength:
Modify in `uncertainty_model.py`:
```python
# More aggressive smoothing (smoother but slower response)
network = MLPNetwork(input_dim=n_features, temporal_alpha=0.1)

# Less smoothing (faster response)
network = MLPNetwork(input_dim=n_features, temporal_alpha=0.5)

# Disable smoothing
network = MLPNetwork(input_dim=n_features, temporal_smoothing=False)
```

## Expected Benefits:
1. **Smoother uncertainty maps** - reduced flickering between frames
2. **Better dynamic object tracking** - temporal consistency helps identify persistent motion
3. **Improved reconstruction** - more stable uncertainty → better Gaussian filtering
4. **No performance cost** - minimal computational overhead

## Potential Trade-offs:
- Slightly delayed response to sudden changes
- May smooth out rapid motion (can adjust α)

## Next Steps:
If temporal smoothing helps:
1. Try different α values (0.1, 0.3, 0.5)
2. Implement learnable α (parameter that adapts during training)
3. Add attention mechanism for weighted temporal fusion
4. Implement full GRU/LSTM for complex temporal patterns

## Comparison Matrix:
| Method | Complexity | Memory | Speed | Temporal Context |
|--------|-----------|--------|-------|------------------|
| **EMA (current)** | Low | O(1) | Fast | 1-frame history |
| Moving Average | Low | O(k) | Fast | k-frame window |
| GRU/LSTM | High | O(h) | Slow | Full sequence |
| Attention | Medium | O(k) | Medium | k-frame weighted |
