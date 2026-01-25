import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import torch
from torch.utils.data import DataLoader
from sklearn.metrics import classification_report
import matplotlib.pyplot as plt
import numpy as np

from models.multimodal import ASLMultimodalModel
from train import ASLDataset

# =============================
# CONFIG
# =============================
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
NUM_CLASSES = 28
BATCH_SIZE = 32

MODEL_PATH = (
    "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/"
    "training_output/checkpoints/stage3/epoch10_acc0.9677.pth"
)

val_rgb_root = (
    "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/"
    "Dataset/Type_01_(Raw_Gesture)/val"
)

val_skel_root = (
    "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/"
    "Dataset/Type_05_(Enhanced_Skeleton)/val"
)

OUTPUT_DIR = "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/training_output"
os.makedirs(OUTPUT_DIR, exist_ok=True)


# =============================
# LOAD DATASET
# =============================
val_dataset = ASLDataset(val_rgb_root, val_skel_root, train=False)
val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE, shuffle=False)
class_names = val_dataset.classes


# =============================
# LOAD MODEL
# =============================
model = ASLMultimodalModel(num_classes=NUM_CLASSES).to(DEVICE)
model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
model.eval()


# =============================
# INFERENCE
# =============================
all_preds, all_labels = [], []

with torch.no_grad():
    for rgb, skel, labels in val_loader:
        rgb, skel = rgb.to(DEVICE), skel.to(DEVICE)
        outputs = model(rgb, skel)
        _, preds = torch.max(outputs, 1)

        all_preds.extend(preds.cpu().numpy())
        all_labels.extend(labels.numpy())


# =============================
# CLASSIFICATION REPORT
# =============================
print("\n=== CLASSIFICATION REPORT ===\n")
report = classification_report(
    all_labels, all_preds, target_names=class_names, output_dict=True
)

for c in class_names:
    r = report[c]
    print(f"{c}:  Precision={r['precision']:.2f}, Recall={r['recall']:.2f}, F1={r['f1-score']:.2f}, Support={r['support']}")


# =============================
# PLOT: Precision, Recall, F1
# =============================
precisions = [report[c]["precision"] for c in class_names]
recalls    = [report[c]["recall"] for c in class_names]
f1_scores  = [report[c]["f1-score"] for c in class_names]

x = np.arange(len(class_names))
width = 0.25

plt.figure(figsize=(20, 8))
plt.bar(x - width, precisions, width=width, label='Precision')
plt.bar(x, recalls, width=width, label='Recall')
plt.bar(x + width, f1_scores, width=width, label='F1-score')
plt.xticks(x, class_names, rotation=90)
plt.ylim(0, 1.1)
plt.title("Classification Report Metrics")
plt.legend()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/classification_report_metrics.png")

print("\nSaved graph: classification_report_metrics.png")


# =============================
# PLOT: Support per class
# =============================
supports = [report[c]["support"] for c in class_names]

plt.figure(figsize=(20, 6))
plt.bar(class_names, supports, color="skyblue")
plt.title("Support (Samples per Class)")
plt.xlabel("Class")
plt.ylabel("Number of Samples")
plt.xticks(rotation=90)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/classification_support.png")

print("Saved graph: classification_support.png")
print("\nAll graphs saved successfully!")


