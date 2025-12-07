# How to Create GitHub Repository for WildGS-SLAM Experiments

## Option 1: Create New Repository (Recommended)

### Step 1: Create Repository on GitHub
1. Go to https://github.com/new
2. Repository name: `WildGS-SLAM-Experiments` (or your preferred name)
3. Description: "My experiments with WildGS-SLAM - Monocular Gaussian Splatting SLAM"
4. Choose: **Private** or **Public**
5. **DO NOT** initialize with README (we already have one)
6. Click "Create repository"

### Step 2: Initialize Git and Push

```bash
cd /home/achiraubuntu/WildGS-SLAM

# Initialize git (if not already)
git init

# Add your files (respects .gitignore)
git add .

# First commit
git commit -m "Initial commit: WildGS-SLAM experiments setup"

# Add your GitHub repository as remote
git remote add origin https://github.com/YOUR_USERNAME/WildGS-SLAM-Experiments.git

# Push to GitHub
git branch -M main
git push -u origin main
```

### Step 3: What Gets Uploaded

✅ **Included:**
- Source code
- Configuration files
- Scripts
- Documentation (MY_EXPERIMENTS_README.md, CUSTOM_DATASET_GUIDE.md)
- Experiment configs

❌ **Excluded (via .gitignore):**
- Datasets (too large)
- Output results (too large)
- Pretrained models (too large)
- Python cache files

---

## Option 2: Fork Original Repository

### Step 1: Fork on GitHub
1. Go to https://github.com/GradientSpaces/WildGS-SLAM
2. Click "Fork" button
3. This creates a copy under your account

### Step 2: Clone Your Fork

```bash
cd ~
git clone https://github.com/YOUR_USERNAME/WildGS-SLAM.git
cd WildGS-SLAM

# Add original repo as upstream
git remote add upstream https://github.com/GradientSpaces/WildGS-SLAM.git
```

### Step 3: Add Your Experiments

```bash
# Copy your experiment files
cp /home/achiraubuntu/WildGS-SLAM/MY_EXPERIMENTS_README.md .
cp /home/achiraubuntu/WildGS-SLAM/CUSTOM_DATASET_GUIDE.md .
cp -r /home/achiraubuntu/WildGS-SLAM/configs/Custom configs/

# Commit and push
git add .
git commit -m "Add my experiments and custom dataset configs"
git push origin main
```

---

## Recommended: Option 1 (New Repository)

**Why?**
- Cleaner separation of your work
- Easier to manage your experiments
- Can still reference original repo
- Smaller repository size

---

## After Creating Repository

### 1. Update README

Replace `YOUR_USERNAME` and `YOUR_REPO_NAME` in `MY_EXPERIMENTS_README.md`:

```bash
# Use your actual GitHub username and repo name
sed -i 's/YOUR_USERNAME/your_github_username/g' MY_EXPERIMENTS_README.md
sed -i 's/YOUR_REPO_NAME/WildGS-SLAM-Experiments/g' MY_EXPERIMENTS_README.md
```

### 2. Organize Documentation

```bash
# Rename for main README
mv MY_EXPERIMENTS_README.md README.md

# Keep original docs
mkdir docs
mv CUSTOM_DATASET_GUIDE.md docs/
```

### 3. Add Experiment Results (Optional)

Store large files separately using:
- **Git LFS** (Large File Storage)
- **GitHub Releases** 
- **External storage** (Google Drive, Dropbox) with links in README

---

## Storing Large Files

### Option A: Git LFS (for .ply, .npz files)

```bash
# Install Git LFS
sudo apt install git-lfs
git lfs install

# Track large files
git lfs track "*.ply"
git lfs track "*.npz"
git lfs track "*.gif"

git add .gitattributes
git commit -m "Add Git LFS tracking"
git push
```

### Option B: External Links

In your README, add links to results:

```markdown
## Results

Full results available here:
- [Basketball Results](https://drive.google.com/...)
- [Person Tracking Results](https://drive.google.com/...)
```

---

## Quick Commands Summary

```bash
# Create new repo on GitHub first, then:
cd /home/achiraubuntu/WildGS-SLAM
git init
git add .
git commit -m "Initial commit: WildGS-SLAM experiments"
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git
git push -u origin main
```

---

## Troubleshooting

### "Repository already has a remote"
```bash
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/NEW_REPO.git
```

### "File too large"
```bash
# Remove from git
git rm --cached large_file.zip

# Add to .gitignore
echo "large_file.zip" >> .gitignore
```

### "Permission denied"
```bash
# Use SSH instead of HTTPS
git remote set-url origin git@github.com:YOUR_USERNAME/REPO_NAME.git
```

---

## Next Steps

1. ✅ Create GitHub repository
2. ✅ Push code to GitHub
3. 📝 Update README with your info
4. 📊 Add experiment results (via LFS or external links)
5. 🎯 Continue running experiments
6. 🔄 Regular commits as you progress
