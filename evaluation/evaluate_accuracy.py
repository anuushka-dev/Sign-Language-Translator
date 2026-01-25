import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import torch
from torch.utils.data import DataLoader
import matplotlib.pyplot as plt

from models.multimodal import ASLMultimodalModel
from train import ASLDataset

# ============================
# CONFIG
# ============================
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
NUM_CLASSES = 28
BATCH_SIZE = 32

# Change to any checkpoint you want
MODEL_PATH = (
    "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/training_output/checkpoints/stage3/epoch10_acc0.9677.pth"
)

val_rgb_root = "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/Dataset/Type_01_(Raw_Gesture)/val"
val_skel_root = "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/Dataset/Type_05_(Enhanced_Skeleton)/val"

# ============================
# LOAD DATASET
# ============================
val_dataset = ASLDataset(val_rgb_root, val_skel_root, train=False)
val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE, shuffle=False)

# ============================
# LOAD MODEL
# ============================
model = ASLMultimodalModel(num_classes=NUM_CLASSES).to(DEVICE)
model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
model.eval()

# ============================
# EVALUATION
# ============================
correct = 0
total = 0

with torch.no_grad():
    for rgb, skel, labels in val_loader:
        rgb, skel, labels = rgb.to(DEVICE), skel.to(DEVICE), labels.to(DEVICE)

        outputs = model(rgb, skel)
        _, preds = torch.max(outputs, 1)

        correct += (preds == labels).sum().item()
        total += labels.size(0)

accuracy = correct / total

print(f"\nValidation Accuracy = {accuracy:.4f}")

# ============================
# GRAPH: Single Accuracy Bar
# ============================
plt.figure(figsize=(4, 6))
plt.bar(["Validation Accuracy"], [accuracy], color="purple")
plt.ylim(0, 1)
plt.ylabel("Accuracy")
plt.title("Model Validation Accuracy")

os.makedirs("evaluation/graphs", exist_ok=True)
plt.savefig("evaluation/graphs/validation_accuracy.png")
plt.close()

print("Saved accuracy graph → evaluation/graphs/validation_accuracy.png")

# ============================
# OPTIONAL: Plot accuracy trend (multiple checkpoints)
# Detect epoch...acc naming automatically.
# ============================
import re

stage3_dir = "training_output/checkpoints/stage3"
epoch_acc_pairs = []

for file in os.listdir(stage3_dir):
    match = re.search(r"epoch(\d+)_acc([0-9.]+)", file)
    if match:
        epoch = int(match.group(1))
        acc = float(match.group(2))
        epoch_acc_pairs.append((epoch, acc))

if epoch_acc_pairs:
    epoch_acc_pairs.sort()
    epochs = [e for e, _ in epoch_acc_pairs]
    accs = [a for _, a in epoch_acc_pairs]

    plt.figure()
    plt.plot(epochs, accs, marker="o")
    plt.xlabel("Epoch")
    plt.ylabel("Accuracy")
    plt.title("Validation Accuracy Trend (Stage 3)")
    plt.grid(True)

    plt.savefig("evaluation/graphs/stage3_accuracy_trend.png")
    plt.close()

    print("Saved accuracy trend graph → evaluation/graphs/stage3_accuracy_trend.png")

