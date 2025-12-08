#!/bin/bash
# Script to create a fresh git history with only your commits

echo "This will create a new git history with only your work."
echo "Original WildGS-SLAM history will be removed."
echo ""
read -p "Are you sure? (yes/no): " confirm

if [ "$confirm" != "yes" ]; then
    echo "Cancelled."
    exit 0
fi

cd /home/achiraubuntu/WildGS-SLAM

# Backup current remote URL
REMOTE_URL=$(git remote get-url origin)
echo "Remote URL: $REMOTE_URL"

# Remove git history
rm -rf .git

# Initialize new repository
git init
git add .
git commit -m "Initial commit: WildGS-SLAM with learnable dropout improvements

- Implemented learnable dropout in uncertainty estimation network
- Added monitoring for dropout rates during training
- Tested on Wild-SLAM Mocap dataset (person_tracking, racket, basketball, etc.)
- Tested on custom iPhone video (IMG_9280)
- Evaluation results included"

# Add remote and push
git remote add origin $REMOTE_URL
git branch -M main

echo ""
echo "New history created. To push:"
echo "git push -u origin main --force"
echo ""
echo "WARNING: --force will overwrite remote history!"
