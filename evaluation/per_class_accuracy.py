import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import torch
from torch.utils.data import DataLoader
from sklearn.metrics import confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

from models.multimodal import ASLMultimodalModel
from train import ASLDataset

# ========================================
# CONFIG
# ========================================
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
NUM_CLASSES = 28
BATCH_SIZE = 32

# Change to your best checkpoint
MODEL_PATH = (
    "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/training_output/checkpoints/stage3/epoch10_acc0.9677.pth"
)

val_rgb_root = "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/Dataset/Type_01_(Raw_Gesture)/val"
val_skel_root = "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/Dataset/Type_05_(Enhanced_Skeleton)/val"

# Create graph directory
os.makedirs("evaluation/graphs", exist_ok=True)

# ========================================
# LOAD DATASET
# ========================================
val_dataset = ASLDataset(val_rgb_root, val_skel_root, train=False)
val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE, shuffle=False)

class_names = val_dataset.classes  # A-Z + DEL + SPACE

# ========================================
# LOAD MODEL
# ========================================
model = ASLMultimodalModel(num_classes=NUM_CLASSES).to(DEVICE)
model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
model.eval()

true_labels = []
pred_labels = []

# ========================================
# INFERENCE
# ========================================
with torch.no_grad():
    for rgb, skel, labels in val_loader:
        rgb, skel = rgb.to(DEVICE), skel.to(DEVICE)
        outputs = model(rgb, skel)
        _, preds = torch.max(outputs, 1)

        true_labels.extend(labels.numpy())
        pred_labels.extend(preds.cpu().numpy())

# ========================================
# CONFUSION MATRIX
# ========================================
cm = confusion_matrix(true_labels, pred_labels)
per_class_acc = cm.diagonal() / cm.sum(axis=1)

# ========================================
# PRINT PER CLASS ACCURACY
# ========================================
print("\n===== PER CLASS ACCURACY =====")
for cls, acc in zip(class_names, per_class_acc):
    print(f"{cls}: {acc:.4f}")

# Save to file
with open("training_output/per_class_accuracy.txt", "w") as f:
    for cls, acc in zip(class_names, per_class_acc):
        f.write(f"{cls}: {acc:.4f}\n")

print("\nSaved per-class accuracy to training_output/per_class_accuracy.txt")

# ========================================
# GRAPH 1 — Per Class Accuracy Bar Chart
# ========================================
plt.figure(figsize=(12, 6))
plt.bar(class_names, per_class_acc, color="skyblue")
plt.xticks(rotation=90)
plt.ylabel("Accuracy")
plt.title("Per-Class Validation Accuracy")
plt.tight_layout()
plt.savefig("evaluation/graphs/per_class_accuracy.png")
plt.close()

print("Saved graph → evaluation/graphs/per_class_accuracy.png")

# ========================================
# GRAPH 2 — Confusion Matrix Heatmap
# ========================================
plt.figure(figsize=(14, 12))
sns.heatmap(cm, annot=False, cmap="Blues", fmt="d",
            xticklabels=class_names, yticklabels=class_names)
plt.xlabel("Predicted Label")
plt.ylabel("True Label")
plt.title("Confusion Matrix")
plt.tight_layout()
plt.savefig("evaluation/graphs/confusion_matrix.png")
plt.close()

print("Saved confusion matrix → evaluation/graphs/confusion_matrix.png")

