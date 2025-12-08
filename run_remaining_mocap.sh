#!/bin/bash
# Run remaining Wild-SLAM Mocap sequences without improvements

cd /home/achiraubuntu/WildGS-SLAM

scenes=("crowd" "stones" "table_tracking1" "table_tracking2" "umbrella" "ANYmal1" "ANYmal2")

for scene in "${scenes[@]}"; do
    echo ""
    echo "========================================="
    echo "Running: $scene"
    echo "========================================="
    python run.py ./configs/Dynamic/Wild_SLAM_Mocap/${scene}.yaml
    
    if [ $? -eq 0 ]; then
        echo "✓ Completed: $scene"
    else
        echo "✗ Failed: $scene"
    fi
    echo ""
done

echo ""
echo "========================================="
echo "All sequences completed!"
echo "========================================="
echo ""
echo "Running evaluation summary..."
python scripts_run/summarize_pose_eval.py
