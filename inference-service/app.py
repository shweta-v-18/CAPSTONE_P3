# # from fastapi import FastAPI, File, UploadFile, Form, HTTPException
# # from fastapi.middleware.cors import CORSMiddleware
# # import torch
# # import torch.nn as nn
# # import torch.nn.functional as F
# # import torchvision.models as models
# # import numpy as np
# # from PIL import Image
# # import nibabel as nib
# # import os
# # import tempfile
# # import subprocess
# # import shutil
# # import glob
# # from scipy.ndimage import zoom
# # import SimpleITK as sitk
# # import matplotlib.pyplot as plt
# # import io
# # import base64
# # from typing import Optional
# # import logging
# # import json

# # # Set up logging
# # logging.basicConfig(level=logging.INFO)
# # logger = logging.getLogger(__name__)

# # app = FastAPI(title="Multimodal MRI Inference Service", version="1.0.0")

# # # Add CORS middleware
# # app.add_middleware(
# #     CORSMiddleware,
# #     allow_origins=["*"],
# #     allow_credentials=True,
# #     allow_methods=["*"],
# #     allow_headers=["*"],
# # )

# # # Configuration
# # CNN_BACKBONE = "resnet50"
# # FREEZE_BACKBONE = True
# # TARGET_SHAPE = (182, 218, 182)
# # SLICE_START = 60
# # SLICE_END = 80
# # TEMPLATE_PATH = "MNI152_T1_1mm_brain.nii.gz"  # You need to download this

# # # Global variables
# # model = None
# # device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# # def get_cnn_backbone(name):
# #     """Get CNN backbone model"""
# #     if name == "resnet50":
# #         model = models.resnet50(weights=models.ResNet50_Weights.DEFAULT)
# #         in_features = model.fc.in_features
# #         model.fc = nn.Identity()
# #     elif name == "densenet121":
# #         model = models.densenet121(weights=models.DenseNet121_Weights.DEFAULT)
# #         in_features = model.classifier.in_features
# #         model.classifier = nn.Identity()
# #     elif name == "efficientnet_b0":
# #         model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
# #         in_features = model.classifier[1].in_features
# #         model.classifier = nn.Identity()
# #     else:
# #         raise ValueError(f"Unknown CNN backbone: {name}")
    
# #     if FREEZE_BACKBONE:
# #         for param in model.parameters():
# #             param.requires_grad = False
    
# #     return model, in_features

# # class MultimodalNet(nn.Module):
# #     def __init__(self, tabular_dim):
# #         super(MultimodalNet, self).__init__()
# #         # CNN backbone
# #         self.cnn, cnn_out = get_cnn_backbone(CNN_BACKBONE)
        
# #         # Tabular branch
# #         self.tabular_net = nn.Sequential(
# #             nn.Linear(tabular_dim, 64),
# #             nn.ReLU(),
# #             nn.Dropout(0.2),
# #             nn.Linear(64, 32),
# #             nn.ReLU(),
# #         )
        
# #         fusion_dim = cnn_out + 32
        
# #         # Classification head (AD vs Normal, 2 classes)
# #         self.out_class = nn.Sequential(
# #             nn.Linear(fusion_dim, 128),
# #             nn.ReLU(),
# #             nn.Dropout(0.3),
# #             nn.Linear(128, 2)
# #         )
        
# #         # Regression head (Left + Right Hippocampal Volumes)
# #         self.out_reg = nn.Sequential(
# #             nn.Linear(fusion_dim, 128),
# #             nn.ReLU(),
# #             nn.Dropout(0.3),
# #             nn.Linear(128, 2)  # two regression outputs
# #         )
    
# #     def forward(self, mri, tabular):
# #         cnn_feat = self.cnn(mri)  # (B, cnn_out)
# #         tab_feat = self.tabular_net(tabular)  # (B, 32)
# #         fused = torch.cat([cnn_feat, tab_feat], dim=1)
        
# #         class_out = self.out_class(fused)  # logits for AD vs Normal
# #         reg_out = self.out_reg(fused)  # left & right hippocampal volumes
        
# #         return class_out, reg_out

# # class GradCAM:
# #     def __init__(self, model, target_layer):
# #         self.model = model
# #         self.target_layer = target_layer
# #         self.gradients = None
# #         self.activations = None
# #         self._register_hooks()
    
# #     def _register_hooks(self):
# #         def forward_hook(module, input, output):
# #             self.activations = output.detach()
        
# #         def backward_hook(module, grad_in, grad_out):
# #             self.gradients = grad_out[0].detach()
        
# #         self.target_layer.register_forward_hook(forward_hook)
# #         self.target_layer.register_full_backward_hook(backward_hook)
    
# #     def generate_heatmap(self, mri_tensor, tab_tensor, target_class=1):
# #         self.model.eval()
# #         mri_tensor = mri_tensor.clone().detach().requires_grad_(True)
# #         tab_tensor = tab_tensor.clone().detach()
        
# #         cls_out, _ = self.model(mri_tensor, tab_tensor)
# #         selected_logit = cls_out[:, target_class]
        
# #         self.model.zero_grad()
# #         selected_logit.backward()
        
# #         # Grad-CAM
# #         weights = self.gradients.mean(dim=(2, 3), keepdim=True)
# #         cam = (weights * self.activations).sum(dim=1)
# #         cam = F.relu(cam)
        
# #         # Normalize
# #         cam_min, cam_max = cam.min(), cam.max()
# #         cam = (cam - cam_min) / (cam_max - cam_min + 1e-6)
        
# #         return cam.cpu().numpy()

# # def load_model():
# #     """Load the trained multimodal model"""
# #     global model
# #     try:
# #         model_path = "best_model.pth"  # Your trained model path
        
# #         # Initialize model architecture
# #         tabular_dim = 3  # Gender, Age, MMSE_Score
# #         model = MultimodalNet(tabular_dim=tabular_dim)
        
# #         # Load trained weights
# #         checkpoint = torch.load(model_path, map_location=device)
        
# #         if isinstance(checkpoint, dict):
# #             if 'model_state_dict' in checkpoint:
# #                 model.load_state_dict(checkpoint['model_state_dict'])
# #             elif 'state_dict' in checkpoint:
# #                 model.load_state_dict(checkpoint['state_dict'])
# #             else:
# #                 model.load_state_dict(checkpoint)
# #         else:
# #             model.load_state_dict(checkpoint)
        
# #         model.to(device)
# #         model.eval()
        
# #         logger.info(f"Multimodal model loaded successfully on {device}")
# #         return True
        
# #     except Exception as e:
# #         logger.error(f"Error loading model: {str(e)}")
# #         return False

# # def run_hd_bet(input_path, output_dir):
# #     """Run HD-BET skull stripping"""
# #     try:
# #         base_name = os.path.splitext(os.path.basename(input_path))[0]
# #         if base_name.endswith('.nii'):
# #             base_name = os.path.splitext(base_name)[0]
        
# #         output_path = os.path.join(output_dir, f"{base_name}_bet.nii.gz")
        
# #         cmd = [
# #             "hd-bet",
# #             "-i", input_path,
# #             "-o", output_path,
# #             "-device", "cuda" if torch.cuda.is_available() else "cpu",
# #             "--disable_tta"
# #         ]
        
# #         result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
# #         if result.returncode != 0:
# #             raise Exception(f"HD-BET failed: {result.stderr}")
        
# #         return output_path
        
# #     except Exception as e:
# #         logger.error(f"HD-BET error: {str(e)}")
# #         raise

# # def fast_affine_align(moving_path, fixed_path):
# #     """Affine registration using SimpleITK"""
# #     try:
# #         fixed = sitk.ReadImage(fixed_path, sitk.sitkFloat32)
# #         moving = sitk.ReadImage(moving_path, sitk.sitkFloat32)
        
# #         # Downsample for speed
# #         factor = 2
# #         size_ds = [s//factor for s in fixed.GetSize()]
# #         spacing_ds = [sp*factor for sp in fixed.GetSpacing()]
        
# #         fixed_ds = sitk.Resample(fixed, size_ds, sitk.Transform(), sitk.sitkLinear, 
# #                                 fixed.GetOrigin(), spacing_ds, fixed.GetDirection(), 
# #                                 0, fixed.GetPixelID())
# #         moving_ds = sitk.Resample(moving, size_ds, sitk.Transform(), sitk.sitkLinear, 
# #                                  moving.GetOrigin(), spacing_ds, moving.GetDirection(), 
# #                                  0, moving.GetPixelID())
        
# #         # Affine registration
# #         initial_transform = sitk.CenteredTransformInitializer(
# #             fixed_ds, moving_ds, sitk.AffineTransform(3),
# #             sitk.CenteredTransformInitializerFilter.GEOMETRY
# #         )
        
# #         reg_method = sitk.ImageRegistrationMethod()
# #         reg_method.SetMetricAsCorrelation()
# #         reg_method.SetOptimizerAsRegularStepGradientDescent(
# #             learningRate=2.0, minStep=1e-4, numberOfIterations=100
# #         )
# #         reg_method.SetInterpolator(sitk.sitkLinear)
# #         reg_method.SetInitialTransform(initial_transform, inPlace=False)
        
# #         transform = reg_method.Execute(fixed_ds, moving_ds)
        
# #         # Apply transform on original image
# #         resampled = sitk.Resample(moving, fixed, transform, sitk.sitkLinear, 0.0, moving.GetPixelID())
        
# #         return resampled
        
# #     except Exception as e:
# #         logger.error(f"Registration error: {str(e)}")
# #         raise

# # def resample_to_target(data, target_shape):
# #     """Resize MRI to target dimensions"""
# #     zoom_factors = [t/s for t, s in zip(target_shape, data.shape)]
# #     return zoom(data, zoom_factors, order=1)

# # def normalize_slices(slices):
# #     """Z-score normalization"""
# #     mean = np.mean(slices)
# #     std = np.std(slices)
# #     return (slices - mean) / (std + 1e-8)

# # def preprocess_mri(nii_path, temp_dir):
# #     """Complete MRI preprocessing pipeline"""
# #     try:
# #         # 1. HD-BET skull stripping
# #         logger.info("Running HD-BET skull stripping...")
# #         bet_output = run_hd_bet(nii_path, temp_dir)
        
# #         # 2. Affine registration to MNI template
# #         logger.info("Performing affine registration...")
# #         if os.path.exists(TEMPLATE_PATH):
# #             aligned = fast_affine_align(bet_output, TEMPLATE_PATH)
# #             data = sitk.GetArrayFromImage(aligned)
# #         else:
# #             # If no template, just load the skull-stripped image
# #             logger.warning("MNI template not found, skipping registration")
# #             img = sitk.ReadImage(bet_output)
# #             data = sitk.GetArrayFromImage(img)
        
# #         # Convert from (Z, Y, X) to (X, Y, Z)
# #         data = np.transpose(data, (2, 1, 0))
        
# #         # 3. Resize to target shape
# #         logger.info("Resampling to target shape...")
# #         data_resized = resample_to_target(data, TARGET_SHAPE)
        
# #         # 4. Extract slices around hippocampus
# #         logger.info("Extracting hippocampal slices...")
# #         selected_slices = data_resized[:, :, SLICE_START:SLICE_END]
        
# #         # 5. Normalize
# #         logger.info("Normalizing slices...")
# #         normalized_slices = normalize_slices(selected_slices)
        
# #         # 6. Save slices to temp directory
# #         slice_dir = os.path.join(temp_dir, "slices")
# #         os.makedirs(slice_dir, exist_ok=True)
        
# #         slice_files = []
# #         for i in range(normalized_slices.shape[2]):
# #             slice_data = normalized_slices[:, :, i]
# #             slice_path = os.path.join(slice_dir, f"slice_{i:02d}.npy")
# #             np.save(slice_path, slice_data)
# #             slice_files.append(slice_path)
        
# #         return slice_files
        
# #     except Exception as e:
# #         logger.error(f"MRI preprocessing error: {str(e)}")
# #         raise

# # def prepare_model_input(slice_files, age, mmse, gender):
# #     """Prepare input tensors for the model"""
# #     try:
# #         # Load middle slice + neighbors (like in training)
# #         idx_in_slices = len(slice_files) // 2
# #         slices_to_stack = []
        
# #         for offset in [-1, 0, 1]:
# #             neighbor_idx = max(0, min(len(slice_files) - 1, idx_in_slices + offset))
# #             neighbor_slice = np.load(slice_files[neighbor_idx]).astype(np.float32)
            
# #             # Additional normalization per slice
# #             neighbor_slice = (neighbor_slice - neighbor_slice.mean()) / (neighbor_slice.std() + 1e-6)
# #             slices_to_stack.append(neighbor_slice)
        
# #         # Stack slices to create 3-channel input
# #         mri_tensor = torch.tensor(np.stack(slices_to_stack, axis=0), dtype=torch.float32)
# #         mri_tensor = mri_tensor.unsqueeze(0).to(device)  # Add batch dimension
        
# #         # Prepare tabular features
# #         # Encode gender: 0 for female, 1 for male
# #         gender_encoded = 1.0 if gender.lower() == 'male' else 0.0
        
# #         tabular_feats = np.array([gender_encoded, float(age), float(mmse)], dtype=np.float32)
# #         tabular_tensor = torch.tensor(tabular_feats, dtype=torch.float32).unsqueeze(0).to(device)
        
# #         return mri_tensor, tabular_tensor
        
# #     except Exception as e:
# #         logger.error(f"Input preparation error: {str(e)}")
# #         raise

# # def generate_xai_visualization(model, mri_tensor, tabular_tensor, predicted_class):
# #     """Generate Grad-CAM visualization"""
# #     try:
# #         # Get the last convolutional layer for Grad-CAM
# #         if hasattr(model.cnn, 'layer4'):  # ResNet
# #             target_layer = model.cnn.layer4[-1].conv2
# #         elif hasattr(model.cnn, 'features'):  # DenseNet
# #             target_layer = model.cnn.features[-1]
# #         else:
# #             # Fallback - find last conv layer
# #             target_layer = None
# #             for name, module in model.cnn.named_modules():
# #                 if isinstance(module, nn.Conv2d):
# #                     target_layer = module
        
# #         if target_layer is None:
# #             raise Exception("Could not find suitable layer for Grad-CAM")
        
# #         # Generate Grad-CAM
# #         gradcam = GradCAM(model, target_layer)
# #         heatmap = gradcam.generate_heatmap(mri_tensor, tabular_tensor, target_class=predicted_class)
        
# #         # Create visualization
# #         slice_img = mri_tensor[0, 1].cpu().numpy()  # Middle slice
# #         cam_slice = heatmap[0]
        
# #         # Normalize slice for display
# #         slice_img = (slice_img - slice_img.min()) / (slice_img.max() - slice_img.min() + 1e-6)
        
# #         # Create overlay
# #         plt.figure(figsize=(12, 4))
        
# #         # Original slice
# #         plt.subplot(1, 3, 1)
# #         plt.imshow(slice_img, cmap='gray')
# #         plt.title('Original MRI Slice')
# #         plt.axis('off')
        
# #         # Heatmap
# #         plt.subplot(1, 3, 2)
# #         plt.imshow(cam_slice, cmap='jet')
# #         plt.title('Grad-CAM Heatmap')
# #         plt.axis('off')
        
# #         # Overlay
# #         plt.subplot(1, 3, 3)
# #         plt.imshow(slice_img, cmap='gray')
# #         plt.imshow(cam_slice, cmap='jet', alpha=0.4)
# #         plt.title('Overlay')
# #         plt.axis('off')
        
# #         plt.tight_layout()
        
# #         # Save to base64
# #         buffer = io.BytesIO()
# #         plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150)
# #         buffer.seek(0)
# #         image_base64 = base64.b64encode(buffer.getvalue()).decode()
# #         plt.close()
        
# #         return image_base64
        
# #     except Exception as e:
# #         logger.error(f"XAI visualization error: {str(e)}")
# #         return None

# # def tabular_feature_importance(model, mri_tensor, tab_tensor, target_class=1):
# #     """Calculate tabular feature importance"""
# #     try:
# #         model.eval()
# #         tab_tensor = tab_tensor.clone().detach().requires_grad_(True)
# #         mri_tensor = mri_tensor.clone().detach()
        
# #         cls_out, _ = model(mri_tensor, tab_tensor)
# #         selected_logit = cls_out[:, target_class]
        
# #         model.zero_grad()
# #         selected_logit.backward()
        
# #         importances = tab_tensor.grad.abs().cpu().numpy()[0]
# #         feature_names = ["Gender", "Age", "MMSE_Score"]
        
# #         return dict(zip(feature_names, importances.tolist()))
        
# #     except Exception as e:
# #         logger.error(f"Feature importance error: {str(e)}")
# #         return {"Gender": 0.0, "Age": 0.0, "MMSE_Score": 0.0}

# # @app.on_event("startup")
# # async def startup_event():
# #     """Load model on startup"""
# #     success = load_model()
# #     if not success:
# #         logger.error("Failed to load model on startup")

# # @app.get("/")
# # async def root():
# #     return {"message": "Multimodal MRI Inference Service is running", "model_loaded": model is not None}

# # @app.get("/health")
# # async def health_check():
# #     return {
# #         "status": "healthy",
# #         "model_loaded": model is not None,
# #         "device": str(device),
# #         "hd_bet_available": shutil.which("hd-bet") is not None
# #     }

# # @app.post("/predict")
# # async def predict(
# #     file: UploadFile = File(...),
# #     age: float = Form(...),
# #     mmse: float = Form(...),
# #     gender: str = Form(...),
# #     patient_name: str = Form(...)
# # ):
# #     """
# #     Complete multimodal MRI analysis pipeline
# #     """
# #     if model is None:
# #         raise HTTPException(status_code=500, detail="Model not loaded")
    
# #     # Create temporary directory
# #     temp_dir = tempfile.mkdtemp()
    
# #     try:
# #         # Save uploaded file
# #         file_content = await file.read()
# #         temp_nii_path = os.path.join(temp_dir, "input.nii.gz")
        
# #         with open(temp_nii_path, "wb") as f:
# #             f.write(file_content)
        
# #         logger.info(f"Processing MRI for patient: {patient_name}")
        
# #         # 1. Preprocess MRI (HD-BET + registration + slicing)
# #         slice_files = preprocess_mri(temp_nii_path, temp_dir)
        
# #         # 2. Prepare model inputs
# #         mri_tensor, tabular_tensor = prepare_model_input(slice_files, age, mmse, gender)
        
# #         # 3. Run inference
# #         with torch.no_grad():
# #             class_out, reg_out = model(mri_tensor, tabular_tensor)
            
# #             # Classification results
# #             probabilities = torch.softmax(class_out, dim=1)
# #             predicted_class = torch.argmax(probabilities, dim=1).item()
# #             confidence_scores = probabilities.cpu().numpy()[0]
            
# #             # Regression results (hippocampal volumes)
# #             predicted_volumes = reg_out.cpu().numpy()[0]
        
# #         # 4. Generate XAI visualization
# #         xai_image = generate_xai_visualization(model, mri_tensor, tabular_tensor, predicted_class)
        
# #         # 5. Calculate feature importance
# #         feature_importance = tabular_feature_importance(model, mri_tensor, tabular_tensor, predicted_class)
        
# #         # 6. Prepare results
# #         class_labels = ['AD', 'Normal']  # 0: AD, 1: Normal
# #         predicted_label = class_labels[predicted_class]
        
# #         # Generate detailed analysis
# #         analysis_result = {
# #             "patient_name": patient_name,
# #             "predicted_diagnosis": predicted_label,
# #             "confidence_score": float(confidence_scores[predicted_class]),
# #             "class_probabilities": {
# #                 "AD": float(confidence_scores[0]),
# #                 "Normal": float(confidence_scores[1])
# #             },
# #             "predicted_volumes": {
# #                 "left_hippocampus": float(predicted_volumes[0]),
# #                 "right_hippocampus": float(predicted_volumes[1]),
# #                 "total_volume": float(predicted_volumes[0] + predicted_volumes[1])
# #             },
# #             "patient_data": {
# #                 "age": age,
# #                 "mmse": mmse,
# #                 "gender": gender
# #             },
# #             "feature_importance": feature_importance,
# #             "xai_visualization": xai_image,
# #             "risk_assessment": generate_risk_assessment(predicted_label, confidence_scores, age, mmse),
# #             "recommendations": generate_recommendations(predicted_label, age, mmse, predicted_volumes)
# #         }
        
# #         return analysis_result
        
# #     except Exception as e:
# #         logger.error(f"Prediction error: {str(e)}")
# #         raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")
    
# #     finally:
# #         # Cleanup temporary directory
# #         try:
# #             shutil.rmtree(temp_dir)
# #         except:
# #             pass

# # def generate_risk_assessment(predicted_label, confidence_scores, age, mmse):
# #     """Generate risk assessment"""
# #     risk_level = "Low"
    
# #     if predicted_label == "AD":
# #         if confidence_scores[0] > 0.8:
# #             risk_level = "Very High"
# #         else:
# #             risk_level = "High"
# #     elif predicted_label == "Normal":
# #         if confidence_scores[1] < 0.7:  # Low confidence in normal
# #             risk_level = "Moderate"
# #         elif age > 75 or mmse < 26:
# #             risk_level = "Moderate"
    
# #     return {
# #         "risk_level": risk_level,
# #         "confidence": float(confidence_scores[0] if predicted_label == "AD" else confidence_scores[1]),
# #         "factors": {
# #             "age_factor": "High" if age > 75 else "Moderate" if age > 65 else "Low",
# #             "cognitive_factor": "High" if mmse < 24 else "Moderate" if mmse < 27 else "Low",
# #             "imaging_factor": predicted_label
# #         }
# #     }

# # def generate_recommendations(predicted_label, age, mmse, volumes):
# #     """Generate clinical recommendations"""
# #     recommendations = []
    
# #     if predicted_label == "AD":
# #         recommendations.extend([
# #             "Immediate neurological consultation recommended",
# #             "Consider comprehensive neuropsychological testing",
# #             "Discuss treatment options and care planning",
# #             "Regular monitoring every 3-6 months",
# #             "Family counseling and support services"
# #         ])
# #     else:  # Normal
# #         recommendations.extend([
# #             "Continue regular health maintenance",
# #             "Annual cognitive screening recommended",
# #             "Maintain healthy lifestyle habits"
# #         ])
    
# #     # Volume-based recommendations
# #     total_volume = volumes[0] + volumes[1]
# #     if total_volume < 6000:  # Assuming mm³, adjust threshold as needed
# #         recommendations.append("Hippocampal volume appears reduced - consider follow-up imaging")
    
# #     if age > 75:
# #         recommendations.append("Enhanced monitoring due to advanced age")
    
# #     if mmse < 26:
# #         recommendations.append("Consider detailed neuropsychological evaluation")
    
# #     return recommendations

# # if __name__ == "__main__":
# #     import uvicorn
# #     uvicorn.run(app, host="0.0.0.0", port=8000)



# from fastapi import FastAPI, File, UploadFile, Form, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# import torch
# import torch.nn as nn
# import torch.nn.functional as F
# import torchvision.models as models
# import numpy as np
# from PIL import Image
# import nibabel as nib
# import os
# import tempfile
# import subprocess
# import shutil
# import glob
# from scipy.ndimage import zoom
# import SimpleITK as sitk
# import matplotlib.pyplot as plt
# import io
# import base64
# from typing import Optional
# import logging
# import json

# # Set up logging
# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

# app = FastAPI(title="Multimodal MRI Inference Service", version="1.0.0")

# # Add CORS middleware
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Configuration
# CNN_BACKBONE = "resnet50"
# FREEZE_BACKBONE = True
# TARGET_SHAPE = (182, 218, 182)
# SLICE_START = 60
# SLICE_END = 80
# TEMPLATE_PATH = "MNI152_T1_1mm_brain.nii.gz"  # You need to download this

# # Global variables
# model = None
# device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# def get_cnn_backbone(name):
#     """Get CNN backbone model"""
#     if name == "resnet50":
#         model = models.resnet50(weights=models.ResNet50_Weights.DEFAULT)
#         in_features = model.fc.in_features
#         model.fc = nn.Identity()
#     elif name == "densenet121":
#         model = models.densenet121(weights=models.DenseNet121_Weights.DEFAULT)
#         in_features = model.classifier.in_features
#         model.classifier = nn.Identity()
#     elif name == "efficientnet_b0":
#         model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
#         in_features = model.classifier[1].in_features
#         model.classifier = nn.Identity()
#     else:
#         raise ValueError(f"Unknown CNN backbone: {name}")
    
#     if FREEZE_BACKBONE:
#         for param in model.parameters():
#             param.requires_grad = False
    
#     return model, in_features

# class MultimodalNet(nn.Module):
#     def __init__(self, tabular_dim):
#         super(MultimodalNet, self).__init__()
#         # CNN backbone
#         self.cnn, cnn_out = get_cnn_backbone(CNN_BACKBONE)
        
#         # Tabular branch
#         self.tabular_net = nn.Sequential(
#             nn.Linear(tabular_dim, 64),
#             nn.ReLU(),
#             nn.Dropout(0.2),
#             nn.Linear(64, 32),
#             nn.ReLU(),
#         )
        
#         fusion_dim = cnn_out + 32
        
#         # Classification head (AD vs Normal, 2 classes)
#         self.out_class = nn.Sequential(
#             nn.Linear(fusion_dim, 128),
#             nn.ReLU(),
#             nn.Dropout(0.3),
#             nn.Linear(128, 2)
#         )
        
#         # Regression head (Left + Right Hippocampal Volumes)
#         self.out_reg = nn.Sequential(
#             nn.Linear(fusion_dim, 128),
#             nn.ReLU(),
#             nn.Dropout(0.3),
#             nn.Linear(128, 2)  # two regression outputs
#         )
    
#     def forward(self, mri, tabular):
#         cnn_feat = self.cnn(mri)  # (B, cnn_out)
#         tab_feat = self.tabular_net(tabular)  # (B, 32)
#         fused = torch.cat([cnn_feat, tab_feat], dim=1)
        
#         class_out = self.out_class(fused)  # logits for AD vs Normal
#         reg_out = self.out_reg(fused)  # left & right hippocampal volumes
        
#         return class_out, reg_out

# class GradCAM:
#     def __init__(self, model, target_layer):
#         self.model = model
#         self.target_layer = target_layer
#         self.gradients = None
#         self.activations = None
#         self._register_hooks()
    
#     def _register_hooks(self):
#         def forward_hook(module, input, output):
#             self.activations = output.detach()
        
#         def backward_hook(module, grad_in, grad_out):
#             self.gradients = grad_out[0].detach()
        
#         self.target_layer.register_forward_hook(forward_hook)
#         self.target_layer.register_full_backward_hook(backward_hook)
    
#     def generate_heatmap(self, mri_tensor, tab_tensor, target_class=1):
#         self.model.eval()
#         mri_tensor = mri_tensor.clone().detach().requires_grad_(True)
#         tab_tensor = tab_tensor.clone().detach()
        
#         cls_out, _ = self.model(mri_tensor, tab_tensor)
#         selected_logit = cls_out[:, target_class]
        
#         self.model.zero_grad()
#         selected_logit.backward()
        
#         # Grad-CAM
#         weights = self.gradients.mean(dim=(2, 3), keepdim=True)
#         cam = (weights * self.activations).sum(dim=1)
#         cam = F.relu(cam)
        
#         # Normalize
#         cam_min, cam_max = cam.min(), cam.max()
#         cam = (cam - cam_min) / (cam_max - cam_min + 1e-6)
        
#         return cam.cpu().numpy()

# def load_model():
#     """Load the trained multimodal model"""
#     global model
#     try:
#         model_path = "best_model.pth"  # Your trained model path
        
#         # Initialize model architecture
#         tabular_dim = 3  # Gender, Age, MMSE_Score
#         model = MultimodalNet(tabular_dim=tabular_dim)
        
#         # Load trained weights
#         checkpoint = torch.load(model_path, map_location=device)
        
#         if isinstance(checkpoint, dict):
#             if 'model_state_dict' in checkpoint:
#                 model.load_state_dict(checkpoint['model_state_dict'])
#             elif 'state_dict' in checkpoint:
#                 model.load_state_dict(checkpoint['state_dict'])
#             else:
#                 model.load_state_dict(checkpoint)
#         else:
#             model.load_state_dict(checkpoint)
        
#         model.to(device)
#         model.eval()
        
#         logger.info(f"Multimodal model loaded successfully on {device}")
#         return True
        
#     except Exception as e:
#         logger.error(f"Error loading model: {str(e)}")
#         return False

# def run_hd_bet(input_path, output_dir):
#     """Run HD-BET skull stripping with fallback"""
#     try:
#         base_name = os.path.splitext(os.path.basename(input_path))[0]
#         if base_name.endswith('.nii'):
#             base_name = os.path.splitext(base_name)[0]
        
#         output_path = os.path.join(output_dir, f"{base_name}_bet.nii.gz")
        
#         # Check if HD-BET is available
#         if not shutil.which("hd-bet"):
#             logger.warning("HD-BET not found. Please install HD-BET for skull stripping.")
#             logger.info("Continuing without skull stripping...")
#             return input_path
        
#         cmd = [
#             "hd-bet",
#             "-i", input_path,
#             "-o", output_path,
#             "-device", "cuda" if torch.cuda.is_available() else "cpu",
#             "--disable_tta"
#         ]
        
#         result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
#         if result.returncode != 0:
#             logger.warning(f"HD-BET failed: {result.stderr}")
#             logger.info("Continuing without skull stripping...")
#             return input_path
        
#         return output_path
        
#     except Exception as e:
#         logger.warning(f"HD-BET error: {str(e)}. Continuing without skull stripping...")
#         return input_path

# def fast_affine_align(moving_path, fixed_path):
#     """Affine registration using SimpleITK"""
#     try:
#         fixed = sitk.ReadImage(fixed_path, sitk.sitkFloat32)
#         moving = sitk.ReadImage(moving_path, sitk.sitkFloat32)
        
#         # Downsample for speed
#         factor = 2
#         size_ds = [s//factor for s in fixed.GetSize()]
#         spacing_ds = [sp*factor for sp in fixed.GetSpacing()]
        
#         fixed_ds = sitk.Resample(fixed, size_ds, sitk.Transform(), sitk.sitkLinear, 
#                                 fixed.GetOrigin(), spacing_ds, fixed.GetDirection(), 
#                                 0, fixed.GetPixelID())
#         moving_ds = sitk.Resample(moving, size_ds, sitk.Transform(), sitk.sitkLinear, 
#                                  moving.GetOrigin(), spacing_ds, moving.GetDirection(), 
#                                  0, moving.GetPixelID())
        
#         # Affine registration
#         initial_transform = sitk.CenteredTransformInitializer(
#             fixed_ds, moving_ds, sitk.AffineTransform(3),
#             sitk.CenteredTransformInitializerFilter.GEOMETRY
#         )
        
#         reg_method = sitk.ImageRegistrationMethod()
#         reg_method.SetMetricAsCorrelation()
#         reg_method.SetOptimizerAsRegularStepGradientDescent(
#             learningRate=2.0, minStep=1e-4, numberOfIterations=100
#         )
#         reg_method.SetInterpolator(sitk.sitkLinear)
#         reg_method.SetInitialTransform(initial_transform, inPlace=False)
        
#         transform = reg_method.Execute(fixed_ds, moving_ds)
        
#         # Apply transform on original image
#         resampled = sitk.Resample(moving, fixed, transform, sitk.sitkLinear, 0.0, moving.GetPixelID())
        
#         return resampled
        
#     except Exception as e:
#         logger.error(f"Registration error: {str(e)}")
#         raise

# def resample_to_target(data, target_shape):
#     """Resize MRI to target dimensions"""
#     zoom_factors = [t/s for t, s in zip(target_shape, data.shape)]
#     return zoom(data, zoom_factors, order=1)

# def normalize_slices(slices):
#     """Z-score normalization"""
#     mean = np.mean(slices)
#     std = np.std(slices)
#     return (slices - mean) / (std + 1e-8)

# def preprocess_mri(nii_path, temp_dir):
#     """Complete MRI preprocessing pipeline"""
#     try:
#         # 1. HD-BET skull stripping
#         logger.info("Running HD-BET skull stripping...")
#         try:
#             bet_output = run_hd_bet(nii_path, temp_dir)
#         except Exception as e:
#             logger.warning(f"HD-BET failed: {str(e)}. Using original image.")
#             bet_output = nii_path
        
#         # 2. Affine registration to MNI template (optional)
#         logger.info("Checking for MNI template...")
#         if os.path.exists(TEMPLATE_PATH):
#             logger.info("Performing affine registration...")
#             try:
#                 aligned = fast_affine_align(bet_output, TEMPLATE_PATH)
#                 data = sitk.GetArrayFromImage(aligned)
#                 logger.info("Registration completed successfully")
#             except Exception as e:
#                 logger.warning(f"Registration failed: {str(e)}. Using skull-stripped image.")
#                 img = sitk.ReadImage(bet_output)
#                 data = sitk.GetArrayFromImage(img)
#         else:
#             # If no template, just load the skull-stripped image
#             logger.warning("MNI template not found, skipping registration")
#             logger.info("For better results, download MNI152_T1_1mm_brain.nii.gz")
#             img = sitk.ReadImage(bet_output)
#             data = sitk.GetArrayFromImage(img)
        
#         # Convert from (Z, Y, X) to (X, Y, Z)
#         data = np.transpose(data, (2, 1, 0))
        
#         # 3. Resize to target shape
#         logger.info("Resampling to target shape...")
#         data_resized = resample_to_target(data, TARGET_SHAPE)
        
#         # 4. Extract slices around hippocampus
#         logger.info("Extracting hippocampal slices...")
#         selected_slices = data_resized[:, :, SLICE_START:SLICE_END]
        
#         # 5. Normalize
#         logger.info("Normalizing slices...")
#         normalized_slices = normalize_slices(selected_slices)
        
#         # 6. Save slices to temp directory
#         slice_dir = os.path.join(temp_dir, "slices")
#         os.makedirs(slice_dir, exist_ok=True)
        
#         slice_files = []
#         for i in range(normalized_slices.shape[2]):
#             slice_data = normalized_slices[:, :, i]
#             slice_path = os.path.join(slice_dir, f"slice_{i:02d}.npy")
#             np.save(slice_path, slice_data)
#             slice_files.append(slice_path)
        
#         return slice_files
        
#     except Exception as e:
#         logger.error(f"MRI preprocessing error: {str(e)}")
#         raise

# def prepare_model_input(slice_files, age, mmse, gender):
#     """Prepare input tensors for the model"""
#     try:
#         # Load middle slice + neighbors (like in training)
#         idx_in_slices = len(slice_files) // 2
#         slices_to_stack = []
        
#         for offset in [-1, 0, 1]:
#             neighbor_idx = max(0, min(len(slice_files) - 1, idx_in_slices + offset))
#             neighbor_slice = np.load(slice_files[neighbor_idx]).astype(np.float32)
            
#             # Additional normalization per slice
#             neighbor_slice = (neighbor_slice - neighbor_slice.mean()) / (neighbor_slice.std() + 1e-6)
#             slices_to_stack.append(neighbor_slice)
        
#         # Stack slices to create 3-channel input
#         mri_tensor = torch.tensor(np.stack(slices_to_stack, axis=0), dtype=torch.float32)
#         mri_tensor = mri_tensor.unsqueeze(0).to(device)  # Add batch dimension
        
#         # Prepare tabular features
#         # Encode gender: 0 for female, 1 for male
#         gender_encoded = 1.0 if gender.lower() == 'male' else 0.0
        
#         tabular_feats = np.array([gender_encoded, float(age), float(mmse)], dtype=np.float32)
#         tabular_tensor = torch.tensor(tabular_feats, dtype=torch.float32).unsqueeze(0).to(device)
        
#         return mri_tensor, tabular_tensor
        
#     except Exception as e:
#         logger.error(f"Input preparation error: {str(e)}")
#         raise

# def generate_xai_visualization(model, mri_tensor, tabular_tensor, predicted_class):
#     """Generate Grad-CAM visualization"""
#     try:
#         # Get the last convolutional layer for Grad-CAM
#         if hasattr(model.cnn, 'layer4'):  # ResNet
#             target_layer = model.cnn.layer4[-1].conv2
#         elif hasattr(model.cnn, 'features'):  # DenseNet
#             target_layer = model.cnn.features[-1]
#         else:
#             # Fallback - find last conv layer
#             target_layer = None
#             for name, module in model.cnn.named_modules():
#                 if isinstance(module, nn.Conv2d):
#                     target_layer = module
        
#         if target_layer is None:
#             raise Exception("Could not find suitable layer for Grad-CAM")
        
#         # Generate Grad-CAM
#         gradcam = GradCAM(model, target_layer)
#         heatmap = gradcam.generate_heatmap(mri_tensor, tabular_tensor, target_class=predicted_class)
        
#         # Create visualization
#         slice_img = mri_tensor[0, 1].cpu().numpy()  # Middle slice
#         cam_slice = heatmap[0]
        
#         # Normalize slice for display
#         slice_img = (slice_img - slice_img.min()) / (slice_img.max() - slice_img.min() + 1e-6)
        
#         # Create overlay
#         plt.figure(figsize=(12, 4))
        
#         # Original slice
#         plt.subplot(1, 3, 1)
#         plt.imshow(slice_img, cmap='gray')
#         plt.title('Original MRI Slice')
#         plt.axis('off')
        
#         # Heatmap
#         plt.subplot(1, 3, 2)
#         plt.imshow(cam_slice, cmap='jet')
#         plt.title('Grad-CAM Heatmap')
#         plt.axis('off')
        
#         # Overlay
#         plt.subplot(1, 3, 3)
#         plt.imshow(slice_img, cmap='gray')
#         plt.imshow(cam_slice, cmap='jet', alpha=0.4)
#         plt.title('Overlay')
#         plt.axis('off')
        
#         plt.tight_layout()
        
#         # Save to base64
#         buffer = io.BytesIO()
#         plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150)
#         buffer.seek(0)
#         image_base64 = base64.b64encode(buffer.getvalue()).decode()
#         plt.close()
        
#         return image_base64
        
#     except Exception as e:
#         logger.error(f"XAI visualization error: {str(e)}")
#         return None

# def tabular_feature_importance(model, mri_tensor, tab_tensor, target_class=1):
#     """Calculate tabular feature importance"""
#     try:
#         model.eval()
#         tab_tensor = tab_tensor.clone().detach().requires_grad_(True)
#         mri_tensor = mri_tensor.clone().detach()
        
#         cls_out, _ = model(mri_tensor, tab_tensor)
#         selected_logit = cls_out[:, target_class]
        
#         model.zero_grad()
#         selected_logit.backward()
        
#         importances = tab_tensor.grad.abs().cpu().numpy()[0]
#         feature_names = ["Gender", "Age", "MMSE_Score"]
        
#         return dict(zip(feature_names, importances.tolist()))
        
#     except Exception as e:
#         logger.error(f"Feature importance error: {str(e)}")
#         return {"Gender": 0.0, "Age": 0.0, "MMSE_Score": 0.0}

# @app.on_event("startup")
# async def startup_event():
#     """Load model on startup"""
#     success = load_model()
#     if not success:
#         logger.error("Failed to load model on startup")

# @app.get("/")
# async def root():
#     return {"message": "Multimodal MRI Inference Service is running", "model_loaded": model is not None}

# @app.get("/health")
# async def health_check():
#     return {
#         "status": "healthy",
#         "model_loaded": model is not None,
#         "device": str(device),
#         "hd_bet_available": shutil.which("hd-bet") is not None
#     }

# @app.post("/predict")
# async def predict(
#     file: UploadFile = File(...),
#     age: float = Form(...),
#     mmse: float = Form(...),
#     gender: str = Form(...),
#     patient_name: str = Form(...)
# ):
#     """
#     Complete multimodal MRI analysis pipeline
#     """
#     if model is None:
#         raise HTTPException(status_code=500, detail="Model not loaded")
    
#     # Create temporary directory
#     temp_dir = tempfile.mkdtemp()
    
#     try:
#         # Save uploaded file
#         file_content = await file.read()
#         temp_nii_path = os.path.join(temp_dir, "input.nii.gz")
        
#         with open(temp_nii_path, "wb") as f:
#             f.write(file_content)
        
#         logger.info(f"Processing MRI for patient: {patient_name}")
        
#         # 1. Preprocess MRI (HD-BET + registration + slicing)
#         slice_files = preprocess_mri(temp_nii_path, temp_dir)
        
#         # 2. Prepare model inputs
#         mri_tensor, tabular_tensor = prepare_model_input(slice_files, age, mmse, gender)
        
#         # 3. Run inference
#         with torch.no_grad():
#             class_out, reg_out = model(mri_tensor, tabular_tensor)
            
#             # Classification results
#             probabilities = torch.softmax(class_out, dim=1)
#             predicted_class = torch.argmax(probabilities, dim=1).item()
#             confidence_scores = probabilities.cpu().numpy()[0]
            
#             # Regression results (hippocampal volumes)
#             predicted_volumes = reg_out.cpu().numpy()[0]
        
#         # 4. Generate XAI visualization
#         xai_image = generate_xai_visualization(model, mri_tensor, tabular_tensor, predicted_class)
        
#         # 5. Calculate feature importance
#         feature_importance = tabular_feature_importance(model, mri_tensor, tabular_tensor, predicted_class)
        
#         # 6. Prepare results
#         class_labels = ['AD', 'Normal']  # 0: AD, 1: Normal
#         predicted_label = class_labels[predicted_class]
        
#         # Generate detailed analysis
#         analysis_result = {
#             "patient_name": patient_name,
#             "predicted_diagnosis": predicted_label,
#             "confidence_score": float(confidence_scores[predicted_class]),
#             "class_probabilities": {
#                 "AD": float(confidence_scores[0]),
#                 "Normal": float(confidence_scores[1])
#             },
#             "predicted_volumes": {
#                 "left_hippocampus": float(predicted_volumes[0]),
#                 "right_hippocampus": float(predicted_volumes[1]),
#                 "total_volume": float(predicted_volumes[0] + predicted_volumes[1])
#             },
#             "patient_data": {
#                 "age": age,
#                 "mmse": mmse,
#                 "gender": gender
#             },
#             "feature_importance": feature_importance,
#             "xai_visualization": xai_image,
#             "risk_assessment": generate_risk_assessment(predicted_label, confidence_scores, age, mmse),
#             "recommendations": generate_recommendations(predicted_label, age, mmse, predicted_volumes)
#         }
        
#         return analysis_result
        
#     except Exception as e:
#         logger.error(f"Prediction error: {str(e)}")
#         raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")
    
#     finally:
#         # Cleanup temporary directory
#         try:
#             shutil.rmtree(temp_dir)
#         except:
#             pass

# def generate_risk_assessment(predicted_label, confidence_scores, age, mmse):
#     """Generate risk assessment"""
#     risk_level = "Low"
    
#     if predicted_label == "AD":
#         if confidence_scores[0] > 0.8:
#             risk_level = "Very High"
#         else:
#             risk_level = "High"
#     elif predicted_label == "Normal":
#         if confidence_scores[1] < 0.7:  # Low confidence in normal
#             risk_level = "Moderate"
#         elif age > 75 or mmse < 26:
#             risk_level = "Moderate"
    
#     return {
#         "risk_level": risk_level,
#         "confidence": float(confidence_scores[0] if predicted_label == "AD" else confidence_scores[1]),
#         "factors": {
#             "age_factor": "High" if age > 75 else "Moderate" if age > 65 else "Low",
#             "cognitive_factor": "High" if mmse < 24 else "Moderate" if mmse < 27 else "Low",
#             "imaging_factor": predicted_label
#         }
#     }

# def generate_recommendations(predicted_label, age, mmse, volumes):
#     """Generate clinical recommendations"""
#     recommendations = []
    
#     if predicted_label == "AD":
#         recommendations.extend([
#             "Immediate neurological consultation recommended",
#             "Consider comprehensive neuropsychological testing",
#             "Discuss treatment options and care planning",
#             "Regular monitoring every 3-6 months",
#             "Family counseling and support services"
#         ])
#     else:  # Normal
#         recommendations.extend([
#             "Continue regular health maintenance",
#             "Annual cognitive screening recommended",
#             "Maintain healthy lifestyle habits"
#         ])
    
#     # Volume-based recommendations
#     total_volume = volumes[0] + volumes[1]
#     if total_volume < 6000:  # Assuming mm³, adjust threshold as needed
#         recommendations.append("Hippocampal volume appears reduced - consider follow-up imaging")
    
#     if age > 75:
#         recommendations.append("Enhanced monitoring due to advanced age")
    
#     if mmse < 26:
#         recommendations.append("Consider detailed neuropsychological evaluation")
    
#     return recommendations

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000)


from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as models
import numpy as np
from PIL import Image
import nibabel as nib
import os
import tempfile
import subprocess
import shutil
import glob
from scipy.ndimage import zoom
import SimpleITK as sitk
import matplotlib.pyplot as plt
import io
import base64
from typing import Optional
import logging
import json

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    success = load_model()
    if not success:
        logger.warning("Model not loaded. Please place best_model.pth in the inference-service directory.")
    yield
    # Shutdown (if needed)
    pass

app = FastAPI(title="Multimodal MRI Inference Service", version="1.0.0", lifespan=lifespan)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
CNN_BACKBONE = "resnet50"
FREEZE_BACKBONE = True
TARGET_SHAPE = (182, 218, 182)
SLICE_START = 60
SLICE_END = 80
TEMPLATE_PATH = "MNI152_T1_1mm_brain.nii.gz"

# Global variables
model = None
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

def get_cnn_backbone(name):
    """Get CNN backbone model with updated weights parameter"""
    try:
        if name == "resnet50":
            # Try new format first, fallback to old format
            try:
                model = models.resnet50(weights=models.ResNet50_Weights.IMAGENET1K_V1)
            except AttributeError:
                # Fallback for older torchvision versions
                model = models.resnet50(pretrained=True)
            in_features = model.fc.in_features
            model.fc = nn.Identity()
        elif name == "densenet121":
            try:
                model = models.densenet121(weights=models.DenseNet121_Weights.IMAGENET1K_V1)
            except AttributeError:
                model = models.densenet121(pretrained=True)
            in_features = model.classifier.in_features
            model.classifier = nn.Identity()
        elif name == "efficientnet_b0":
            try:
                model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.IMAGENET1K_V1)
            except AttributeError:
                model = models.efficientnet_b0(pretrained=True)
            in_features = model.classifier[1].in_features
            model.classifier = nn.Identity()
        else:
            raise ValueError(f"Unknown CNN backbone: {name}")
        
        if FREEZE_BACKBONE:
            for param in model.parameters():
                param.requires_grad = False
        
        return model, in_features
    except Exception as e:
        logger.error(f"Error loading backbone {name}: {str(e)}")
        raise

class MultimodalNet(nn.Module):
    def __init__(self, tabular_dim):
        super(MultimodalNet, self).__init__()
        # CNN backbone
        self.cnn, cnn_out = get_cnn_backbone(CNN_BACKBONE)
        
        # Tabular branch
        self.tabular_net = nn.Sequential(
            nn.Linear(tabular_dim, 64),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(64, 32),
            nn.ReLU(),
        )
        
        fusion_dim = cnn_out + 32
        
        # Classification head (AD vs Normal, 2 classes)
        self.out_class = nn.Sequential(
            nn.Linear(fusion_dim, 128),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(128, 2)
        )
        
        # Regression head (Left + Right Hippocampal Volumes)
        self.out_reg = nn.Sequential(
            nn.Linear(fusion_dim, 128),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(128, 2)
        )
    
    def forward(self, mri, tabular):
        cnn_feat = self.cnn(mri)
        tab_feat = self.tabular_net(tabular)
        fused = torch.cat([cnn_feat, tab_feat], dim=1)
        
        class_out = self.out_class(fused)
        reg_out = self.out_reg(fused)
        
        return class_out, reg_out

class GradCAM:
    def __init__(self, model, target_layer):
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None
        self._register_hooks()
    
    def _register_hooks(self):
        def forward_hook(module, input, output):
            self.activations = output.detach()
        
        def backward_hook(module, grad_in, grad_out):
            if grad_out[0] is not None:
                self.gradients = grad_out[0].detach()
        
        self.target_layer.register_forward_hook(forward_hook)
        self.target_layer.register_full_backward_hook(backward_hook)
    
    def generate_heatmap(self, mri_tensor, tab_tensor, target_class=1):
        self.model.eval()
        mri_tensor = mri_tensor.clone().detach().requires_grad_(True)
        tab_tensor = tab_tensor.clone().detach()
        
        cls_out, _ = self.model(mri_tensor, tab_tensor)
        selected_logit = cls_out[:, target_class]
        
        self.model.zero_grad()
        selected_logit.backward(retain_graph=True)
        
        if self.gradients is None:
            logger.warning("No gradients captured for Grad-CAM")
            return np.zeros((1, 224, 224))
        
        # Grad-CAM
        weights = self.gradients.mean(dim=(2, 3), keepdim=True)
        cam = (weights * self.activations).sum(dim=1)
        cam = F.relu(cam)
        
        # Normalize
        cam_min, cam_max = cam.min(), cam.max()
        if cam_max > cam_min:
            cam = (cam - cam_min) / (cam_max - cam_min)
        
        return cam.cpu().numpy()

def load_model():
    """Load the trained multimodal model"""
    global model
    try:
        model_path = "best_model.pth"
        
        if not os.path.exists(model_path):
            logger.warning(f"Model file {model_path} not found. Please place your trained model in the inference-service directory.")
            return False
        
        # Initialize model architecture
        tabular_dim = 3  # Gender, Age, MMSE_Score
        model = MultimodalNet(tabular_dim=tabular_dim)
        
        # Load trained weights
        checkpoint = torch.load(model_path, map_location=device, weights_only=False)
        
        if isinstance(checkpoint, dict):
            if 'model_state_dict' in checkpoint:
                model.load_state_dict(checkpoint['model_state_dict'])
            elif 'state_dict' in checkpoint:
                model.load_state_dict(checkpoint['state_dict'])
            else:
                model.load_state_dict(checkpoint)
        else:
            model.load_state_dict(checkpoint)
        
        model.to(device)
        model.eval()
        
        logger.info(f"Multimodal model loaded successfully on {device}")
        return True
        
    except Exception as e:
        logger.error(f"Error loading model: {str(e)}")
        return False

def run_hd_bet(input_path, output_dir):
    """Run HD-BET skull stripping with fallback"""
    try:
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        if base_name.endswith('.nii'):
            base_name = os.path.splitext(base_name)[0]
        
        output_path = os.path.join(output_dir, f"{base_name}_bet.nii.gz")
        
        # Check if HD-BET is available
        if not shutil.which("hd-bet"):
            logger.warning("HD-BET not found. Continuing without skull stripping...")
            return input_path
        
        cmd = [
            "hd-bet",
            "-i", input_path,
            "-o", output_path,
            "-device", "cuda" if torch.cuda.is_available() else "cpu",
            "--disable_tta"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode != 0:
            logger.warning(f"HD-BET failed: {result.stderr}. Continuing without skull stripping...")
            return input_path
        
        return output_path
        
    except Exception as e:
        logger.warning(f"HD-BET error: {str(e)}. Continuing without skull stripping...")
        return input_path

def fast_affine_align(moving_path, fixed_path):
    """Affine registration using SimpleITK"""
    try:
        fixed = sitk.ReadImage(fixed_path, sitk.sitkFloat32)
        moving = sitk.ReadImage(moving_path, sitk.sitkFloat32)
        
        # Downsample for speed
        factor = 2
        size_ds = [s//factor for s in fixed.GetSize()]
        spacing_ds = [sp*factor for sp in fixed.GetSpacing()]
        
        fixed_ds = sitk.Resample(fixed, size_ds, sitk.Transform(), sitk.sitkLinear, 
                                fixed.GetOrigin(), spacing_ds, fixed.GetDirection(), 
                                0, fixed.GetPixelID())
        moving_ds = sitk.Resample(moving, size_ds, sitk.Transform(), sitk.sitkLinear, 
                                 moving.GetOrigin(), spacing_ds, moving.GetDirection(), 
                                 0, moving.GetPixelID())
        
        # Affine registration
        initial_transform = sitk.CenteredTransformInitializer(
            fixed_ds, moving_ds, sitk.AffineTransform(3),
            sitk.CenteredTransformInitializerFilter.GEOMETRY
        )
        
        reg_method = sitk.ImageRegistrationMethod()
        reg_method.SetMetricAsCorrelation()
        reg_method.SetOptimizerAsRegularStepGradientDescent(
            learningRate=2.0, minStep=1e-4, numberOfIterations=100
        )
        reg_method.SetInterpolator(sitk.sitkLinear)
        reg_method.SetInitialTransform(initial_transform, inPlace=False)
        
        transform = reg_method.Execute(fixed_ds, moving_ds)
        
        # Apply transform on original image
        resampled = sitk.Resample(moving, fixed, transform, sitk.sitkLinear, 0.0, moving.GetPixelID())
        
        return resampled
        
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        raise

def resample_to_target(data, target_shape):
    """Resize MRI to target dimensions"""
    zoom_factors = [t/s for t, s in zip(target_shape, data.shape)]
    return zoom(data, zoom_factors, order=1)

def normalize_slices(slices):
    """Z-score normalization"""
    mean = np.mean(slices)
    std = np.std(slices)
    return (slices - mean) / (std + 1e-8)

def preprocess_mri(nii_path, temp_dir):
    """Complete MRI preprocessing pipeline"""
    try:
        # 1. HD-BET skull stripping
        logger.info("Running HD-BET skull stripping...")
        bet_output = run_hd_bet(nii_path, temp_dir)
        
        # 2. Affine registration to MNI template (optional)
        logger.info("Checking for MNI template...")
        if os.path.exists(TEMPLATE_PATH):
            logger.info("Performing affine registration...")
            try:
                aligned = fast_affine_align(bet_output, TEMPLATE_PATH)
                data = sitk.GetArrayFromImage(aligned)
                logger.info("Registration completed successfully")
            except Exception as e:
                logger.warning(f"Registration failed: {str(e)}. Using original image.")
                img = sitk.ReadImage(bet_output)
                data = sitk.GetArrayFromImage(img)
        else:
            logger.warning("MNI template not found, skipping registration")
            img = sitk.ReadImage(bet_output)
            data = sitk.GetArrayFromImage(img)
        
        # Convert from (Z, Y, X) to (X, Y, Z)
        data = np.transpose(data, (2, 1, 0))
        
        # 3. Resize to target shape
        logger.info("Resampling to target shape...")
        data_resized = resample_to_target(data, TARGET_SHAPE)
        
        # 4. Extract slices around hippocampus
        logger.info("Extracting hippocampal slices...")
        selected_slices = data_resized[:, :, SLICE_START:SLICE_END]
        
        # 5. Normalize
        logger.info("Normalizing slices...")
        normalized_slices = normalize_slices(selected_slices)
        
        # 6. Save slices to temp directory
        slice_dir = os.path.join(temp_dir, "slices")
        os.makedirs(slice_dir, exist_ok=True)
        
        slice_files = []
        for i in range(normalized_slices.shape[2]):
            slice_data = normalized_slices[:, :, i]
            slice_path = os.path.join(slice_dir, f"slice_{i:02d}.npy")
            np.save(slice_path, slice_data)
            slice_files.append(slice_path)
        
        return slice_files
        
    except Exception as e:
        logger.error(f"MRI preprocessing error: {str(e)}")
        raise

def prepare_model_input(slice_files, age, mmse, gender):
    """Prepare input tensors for the model"""
    try:
        # Load middle slice + neighbors
        idx_in_slices = len(slice_files) // 2
        slices_to_stack = []
        
        for offset in [-1, 0, 1]:
            neighbor_idx = max(0, min(len(slice_files) - 1, idx_in_slices + offset))
            neighbor_slice = np.load(slice_files[neighbor_idx]).astype(np.float32)
            
            # Additional normalization per slice
            neighbor_slice = (neighbor_slice - neighbor_slice.mean()) / (neighbor_slice.std() + 1e-6)
            slices_to_stack.append(neighbor_slice)
        
        # Stack slices to create 3-channel input
        mri_tensor = torch.tensor(np.stack(slices_to_stack, axis=0), dtype=torch.float32)
        mri_tensor = mri_tensor.unsqueeze(0).to(device)
        
        # Prepare tabular features
        gender_encoded = 1.0 if gender.lower() == 'male' else 0.0
        tabular_feats = np.array([gender_encoded, float(age), float(mmse)], dtype=np.float32)
        tabular_tensor = torch.tensor(tabular_feats, dtype=torch.float32).unsqueeze(0).to(device)
        
        return mri_tensor, tabular_tensor
        
    except Exception as e:
        logger.error(f"Input preparation error: {str(e)}")
        raise

def generate_xai_visualization(model, mri_tensor, tabular_tensor, predicted_class):
    """Generate Grad-CAM visualization"""
    try:
        # Get the last convolutional layer for Grad-CAM
        if hasattr(model.cnn, 'layer4'):  # ResNet
            target_layer = model.cnn.layer4[-1].conv2
        elif hasattr(model.cnn, 'features'):  # DenseNet
            target_layer = model.cnn.features[-1]
        else:
            # Fallback - find last conv layer
            target_layer = None
            for name, module in model.cnn.named_modules():
                if isinstance(module, nn.Conv2d):
                    target_layer = module
        
        if target_layer is None:
            logger.warning("Could not find suitable layer for Grad-CAM")
            return None
        
        # Generate Grad-CAM
        gradcam = GradCAM(model, target_layer)
        heatmap = gradcam.generate_heatmap(mri_tensor, tabular_tensor, target_class=predicted_class)
        
        # Create visualization
        slice_img = mri_tensor[0, 1].cpu().numpy()  # Middle slice
        cam_slice = heatmap[0] if heatmap.shape[0] > 0 else np.zeros_like(slice_img)
        
        # Normalize slice for display
        slice_img = (slice_img - slice_img.min()) / (slice_img.max() - slice_img.min() + 1e-6)
        
        # Resize cam to match slice if needed
        if cam_slice.shape != slice_img.shape:
            from scipy.ndimage import zoom
            zoom_factors = [s/c for s, c in zip(slice_img.shape, cam_slice.shape)]
            cam_slice = zoom(cam_slice, zoom_factors, order=1)
        
        # Create overlay
        plt.figure(figsize=(12, 4))
        
        # Original slice
        plt.subplot(1, 3, 1)
        plt.imshow(slice_img, cmap='gray')
        plt.title('Original MRI Slice')
        plt.axis('off')
        
        # Heatmap
        plt.subplot(1, 3, 2)
        plt.imshow(cam_slice, cmap='jet')
        plt.title('Grad-CAM Heatmap')
        plt.axis('off')
        
        # Overlay
        plt.subplot(1, 3, 3)
        plt.imshow(slice_img, cmap='gray')
        plt.imshow(cam_slice, cmap='jet', alpha=0.4)
        plt.title('Overlay')
        plt.axis('off')
        
        plt.tight_layout()
        
        # Save to base64
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150)
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        return image_base64
        
    except Exception as e:
        logger.error(f"XAI visualization error: {str(e)}")
        return None

def tabular_feature_importance(model, mri_tensor, tab_tensor, target_class=1):
    """Calculate tabular feature importance"""
    try:
        model.eval()
        tab_tensor = tab_tensor.clone().detach().requires_grad_(True)
        mri_tensor = mri_tensor.clone().detach()
        
        cls_out, _ = model(mri_tensor, tab_tensor)
        selected_logit = cls_out[:, target_class]
        
        model.zero_grad()
        selected_logit.backward(retain_graph=True)
        
        if tab_tensor.grad is not None:
            importances = tab_tensor.grad.abs().cpu().numpy()[0]
        else:
            importances = np.zeros(3)
        
        feature_names = ["Gender", "Age", "MMSE_Score"]
        
        return dict(zip(feature_names, importances.tolist()))
        
    except Exception as e:
        logger.error(f"Feature importance error: {str(e)}")
        return {"Gender": 0.0, "Age": 0.0, "MMSE_Score": 0.0}

@app.get("/")
async def root():
    return {
        "message": "Multimodal MRI Inference Service is running", 
        "model_loaded": model is not None,
        "device": str(device),
        "torch_version": torch.__version__
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "device": str(device),
        "torch_version": torch.__version__,
        "hd_bet_available": shutil.which("hd-bet") is not None,
        "mni_template_available": os.path.exists(TEMPLATE_PATH)
    }

@app.post("/predict")
async def predict(
    file: UploadFile = File(...),
    age: float = Form(...),
    mmse: float = Form(...),
    gender: str = Form(...),
    patient_name: str = Form(...)
):
    """Complete multimodal MRI analysis pipeline"""
    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded. Please place best_model.pth in the inference-service directory.")
    
    # Create temporary directory
    temp_dir = tempfile.mkdtemp()
    
    try:
        # Save uploaded file
        file_content = await file.read()
        temp_nii_path = os.path.join(temp_dir, "input.nii.gz")
        
        with open(temp_nii_path, "wb") as f:
            f.write(file_content)
        
        logger.info(f"Processing MRI for patient: {patient_name}")
        
        # 1. Preprocess MRI
        slice_files = preprocess_mri(temp_nii_path, temp_dir)
        
        # 2. Prepare model inputs
        mri_tensor, tabular_tensor = prepare_model_input(slice_files, age, mmse, gender)
        
        # 3. Run inference
        with torch.no_grad():
            class_out, reg_out = model(mri_tensor, tabular_tensor)
            
            # Classification results
            probabilities = torch.softmax(class_out, dim=1)
            predicted_class = torch.argmax(probabilities, dim=1).item()
            confidence_scores = probabilities.cpu().numpy()[0]
            
            # Regression results
            predicted_volumes = reg_out.cpu().numpy()[0]
        
        # 4. Generate XAI visualization
        xai_image = generate_xai_visualization(model, mri_tensor, tabular_tensor, predicted_class)
        
        # 5. Calculate feature importance
        feature_importance = tabular_feature_importance(model, mri_tensor, tabular_tensor, predicted_class)
        
        # 6. Prepare results
        class_labels = ['AD', 'Normal']
        predicted_label = class_labels[predicted_class]
        
        # Generate detailed analysis
        analysis_result = {
            "patient_name": patient_name,
            "predicted_diagnosis": predicted_label,
            "confidence_score": float(confidence_scores[predicted_class]),
            "class_probabilities": {
                "AD": float(confidence_scores[0]),
                "Normal": float(confidence_scores[1])
            },
            "predicted_volumes": {
                "left_hippocampus": float(predicted_volumes[0]),
                "right_hippocampus": float(predicted_volumes[1]),
                "total_volume": float(predicted_volumes[0] + predicted_volumes[1])
            },
            "patient_data": {
                "age": age,
                "mmse": mmse,
                "gender": gender
            },
            "feature_importance": feature_importance,
            "xai_visualization": xai_image,
            "risk_assessment": generate_risk_assessment(predicted_label, confidence_scores, age, mmse),
            "recommendations": generate_recommendations(predicted_label, age, mmse, predicted_volumes)
        }
        
        return analysis_result
        
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")
    
    finally:
        # Cleanup temporary directory
        try:
            shutil.rmtree(temp_dir)
        except:
            pass

def generate_risk_assessment(predicted_label, confidence_scores, age, mmse):
    """Generate risk assessment"""
    risk_level = "Low"
    
    if predicted_label == "AD":
        if confidence_scores[0] > 0.8:
            risk_level = "Very High"
        else:
            risk_level = "High"
    elif predicted_label == "Normal":
        if confidence_scores[1] < 0.7:
            risk_level = "Moderate"
        elif age > 75 or mmse < 26:
            risk_level = "Moderate"
    
    return {
        "risk_level": risk_level,
        "confidence": float(confidence_scores[0] if predicted_label == "AD" else confidence_scores[1]),
        "factors": {
            "age_factor": "High" if age > 75 else "Moderate" if age > 65 else "Low",
            "cognitive_factor": "High" if mmse < 24 else "Moderate" if mmse < 27 else "Low",
            "imaging_factor": predicted_label
        }
    }

def generate_recommendations(predicted_label, age, mmse, volumes):
    """Generate clinical recommendations"""
    recommendations = []
    
    if predicted_label == "AD":
        recommendations.extend([
            "Immediate neurological consultation recommended",
            "Consider comprehensive neuropsychological testing",
            "Discuss treatment options and care planning",
            "Regular monitoring every 3-6 months",
            "Family counseling and support services"
        ])
    else:
        recommendations.extend([
            "Continue regular health maintenance",
            "Annual cognitive screening recommended",
            "Maintain healthy lifestyle habits"
        ])
    
    total_volume = volumes[0] + volumes[1]
    if total_volume < 6000:
        recommendations.append("Hippocampal volume appears reduced - consider follow-up imaging")
    
    if age > 75:
        recommendations.append("Enhanced monitoring due to advanced age")
    
    if mmse < 26:
        recommendations.append("Consider detailed neuropsychological evaluation")
    
    return recommendations

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
