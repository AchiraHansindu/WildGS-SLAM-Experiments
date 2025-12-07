#!/bin/bash
# Extract frames from video using ffmpeg

# Usage: bash extract_frames.sh input_video.mp4 output_folder

VIDEO_PATH=$1
OUTPUT_DIR=$2

if [ -z "$VIDEO_PATH" ] || [ -z "$OUTPUT_DIR" ]; then
    echo "Usage: bash extract_frames.sh <video_path> <output_folder>"
    echo "Example: bash extract_frames.sh my_video.mp4 datasets/my_data"
    exit 1
fi

# Create output directory
mkdir -p ${OUTPUT_DIR}/rgb

# Extract frames at 30fps (adjust -r parameter for different fps)
ffmpeg -i ${VIDEO_PATH} -vf "fps=30" ${OUTPUT_DIR}/rgb/frame_%05d.png

echo "Frames extracted to: ${OUTPUT_DIR}/rgb/"
echo "Total frames: $(ls ${OUTPUT_DIR}/rgb/ | wc -l)"
