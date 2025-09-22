#!/bin/bash

# Setup script for multimodal MRI inference service

echo "Setting up Multimodal MRI Inference Service..."

# Create directories
mkdir -p inference-service
mkdir -p models
mkdir -p templates

# Install system dependencies (Ubuntu/Debian)
echo "Installing system dependencies..."
sudo apt-get update
sudo apt-get install -y python3-pip git wget

# Install HD-BET
echo "Installing HD-BET..."
cd inference-service
git clone https://github.com/MIC-DKFZ/HD-BET.git
cd HD-BET
pip install -e .
cd ..

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Download MNI template (try multiple sources)
echo "Downloading MNI template..."

# Method 1: Try FSL's MNI template
wget -O MNI152_T1_1mm_brain.nii.gz \
    "https://fsl.fmrib.ox.ac.uk/fsldownloads/fsldownloads/MNI152_T1_1mm_brain.nii.gz" || \
    echo "FSL download failed, trying alternative..."

# Method 2: If FSL fails, try NITRC
if [ ! -f "MNI152_T1_1mm_brain.nii.gz" ]; then
    wget -O MNI152_T1_1mm_brain.nii.gz \
        "https://www.nitrc.org/frs/download.php/7418/MNI152_T1_1mm_brain.nii.gz" || \
        echo "NITRC download failed, trying alternative..."
fi

# Method 3: If both fail, create a simple template placeholder
if [ ! -f "MNI152_T1_1mm_brain.nii.gz" ]; then
    echo "All template downloads failed. The system will work without registration."
    echo "For better results, manually download MNI152_T1_1mm_brain.nii.gz and place it in this directory."
fi

# Copy your trained model
echo "Please copy your trained model file (best_model.pth) to the inference-service directory"

echo "Setup complete!"
echo ""
echo "To run the service:"
echo "cd inference-service"
echo "python app.py"
echo ""
echo "The service will be available at http://localhost:8000"
