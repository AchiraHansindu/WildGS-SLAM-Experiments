# WildGS-SLAM Experiments

This repository contains my experiments and results with [WildGS-SLAM](https://github.com/GradientSpaces/WildGS-SLAM) - Monocular Gaussian Splatting SLAM in Dynamic Environments.

## 📄 Paper
**WildGS-SLAM: Monocular Gaussian Splatting SLAM in Dynamic Environments**  
Jianhao Zheng*, Zihan Zhu*, Valentin Bieri, Marc Pollefeys, Songyou Peng, Iro Armeni  
CVPR 2025

[Paper](https://github.com/GradientSpaces/WildGS-SLAM) | [Video](https://github.com/GradientSpaces/WildGS-SLAM) | [Project Page](https://github.com/GradientSpaces/WildGS-SLAM)

## 🎯 About

WildGS-SLAM accurately tracks camera trajectory and reconstructs 3D Gaussian maps for static elements while effectively removing dynamic components from monocular video sequences captured in the wild.

## 📊 My Experiments

### Datasets Tested

#### Wild-SLAM Mocap Dataset
- ✅ **basketball** - RMSE: 0.22 cm
- ✅ **person_tracking** - RMSE: 2.11 cm
- ⏳ **racket** - In progress
- ⏳ **stones** - Pending
- ⏳ **table_tracking1** - Pending
- ⏳ **table_tracking2** - Pending
- ⏳ **umbrella** - Pending
- ⏳ **ANYmal1** - Pending
- ⏳ **ANYmal2** - Pending

#### Wild-SLAM iPhone Dataset
- 🔄 **piano** - Partial (93% completed, OOM at frame 765/824)
- ⏳ **parking** - Pending
- ⏳ **shopping** - Pending
- ⏳ **street** - Pending

### Results Summary

| Dataset | Scene | RMSE (cm) | Frames | Status |
|---------|-------|-----------|--------|--------|
| Mocap | basketball | 0.22 | 1268 | ✅ Complete |
| Mocap | person_tracking | 2.11 | 985 | ✅ Complete |
| iPhone | piano | - | 765/824 | 🔄 Partial |

## 🚀 Setup

### Prerequisites
- CUDA 11.8
- Python 3.10
- 8GB+ GPU (recommended)

### Installation

```bash
# Clone the repository
git clone --recursive https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME

# Create conda environment
conda create --name wildgs-slam python=3.10
conda activate wildgs-slam

# Install dependencies (see INSTALLATION.md for full details)
pip install numpy==1.26.3
conda install --channel "nvidia/label/cuda-11.8.0" cuda-toolkit
pip install torch==2.1.0 torchvision==0.16.0 torchaudio==2.1.0 --index-url https://download.pytorch.org/whl/cu118
# ... (see full installation in INSTALLATION.md)
```

### Download Pretrained Models

Download `droid.pth` from the [original repository](https://github.com/GradientSpaces/WildGS-SLAM) and place it in `pretrained/` folder.

## 📖 Running Experiments

### On Provided Datasets

```bash
# Wild-SLAM Mocap Dataset
python run.py ./configs/Dynamic/Wild_SLAM_Mocap/basketball.yaml

# Wild-SLAM iPhone Dataset
python run.py ./configs/Dynamic/Wild_SLAM_iPhone/piano.yaml
```

### On Custom Dataset

1. Extract frames from your video:
```bash
bash scripts/extract_frames.sh your_video.mp4 datasets/my_custom_data
```

2. Update config file with your camera intrinsics:
```bash
# Edit configs/Custom/my_custom_dataset.yaml
# Update fx, fy, cx, cy values
```

3. Run:
```bash
python run.py ./configs/Custom/my_custom_dataset.yaml
```

See `CUSTOM_DATASET_GUIDE.md` for detailed instructions.

## 🔧 Configuration Tips

### For Low GPU Memory (8GB)
```yaml
cam:
  H_out: 240
  W_out: 400

gui: False
mapping:
  online_plotting: False
  densify_until_iter: 10000
  densification_interval: 150
```

### For Better Results
- Use smooth camera motion
- 30fps video
- Good lighting conditions
- Mix of static and dynamic elements

## 📊 Evaluation

Results are automatically evaluated after each run:

```bash
# Summarize all results
python scripts_run/summarize_pose_eval.py

# Check individual sequence
cat output/Wild_SLAM_Mocap/basketball/traj/metrics_full_traj.txt
```

## 📁 Repository Structure

```
.
├── configs/              # Configuration files
│   ├── Dynamic/         # Provided datasets
│   └── Custom/          # Custom dataset configs
├── datasets/            # Input data (not tracked)
├── output/              # Results (not tracked)
├── scripts/             # Utility scripts
├── src/                 # Source code
└── thirdparty/          # Dependencies
```

## 🎓 Key Findings

- **Accuracy**: Sub-centimeter to 2cm average tracking error on Mocap sequences
- **Memory**: 8GB GPU can handle 240x400 resolution with reduced Gaussian density
- **Performance**: ~15-20 minutes per sequence (depends on length and resolution)
- **Challenges**: iPhone sequences require more memory due to longer duration and scene complexity

## 📝 Notes

- Results are saved to `output/` directory
- Each run generates:
  - `final_gs.ply` - 3D Gaussian model
  - `traj/est_poses_full.txt` - Camera trajectory
  - `video.npz` - Depth video
  - `plots_after_refine/output.gif` - Rendered views

## 🙏 Acknowledgements

This work is based on [WildGS-SLAM](https://github.com/GradientSpaces/WildGS-SLAM) by Zheng et al.

```bibtex
@inproceedings{Zheng2025WildGS,
  author={Zheng, Jianhao and Zhu, Zihan and Bieri, Valentin and Pollefeys, Marc and Peng, Songyou and Armeni Iro},
  title={WildGS-SLAM: Monocular Gaussian Splatting SLAM in Dynamic Environments},
  booktitle={Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)},
  year={2025}
}
```

## 📧 Contact

For questions about this repository, please open an issue.

For questions about WildGS-SLAM itself, contact the [original authors](https://github.com/GradientSpaces/WildGS-SLAM).

## 📜 License

This repository follows the license of the original WildGS-SLAM project.
