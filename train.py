"""
ASL MULTIMODAL TRAINING PIPELINE
--------------------------------
• RGB + Skeleton based sign recognition
• Confusion-aware curriculum training
• Auxiliary supervision using sign groups & finger structure
"""

import os
import cv2
import torch
import random
import numpy as np
import matplotlib.pyplot as plt

import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from tqdm import tqdm
import torchvision.transforms as T

from models.multimodal import ASLMultimodalModel


# REPRODUCIBILITY

SEED = 42
torch.manual_seed(SEED)
np.random.seed(SEED)
random.seed(SEED)


# CONFIGURATION

IMG_SIZE   = 128
BATCH_SIZE = 32
DEVICE     = "cuda" if torch.cuda.is_available() else "cpu"

EPOCHS_STAGE1 = 6
EPOCHS_STAGE2 = 6
EPOCHS_STAGE3 = 6

# CONFUSION GROUPS (DOMAIN KNOWLEDGE)
# Similar hand shapes that are often confused

CONFUSION_GROUPS = {
    0: ["A","S","E","M","N","T"],        # closed fist
    1: ["U","V","K","R"],                # two-finger
    2: ["C","O"],                        # curved palm
    3: ["D","I","J","L"],                # index dominant
    4: ["B","W"],                        # flat palm
    5: ["F","Y","P","Q"],                # thumb dominant
    6: ["G","H","X","Z","DEL","SPACE"]   # distinct shapes
}


# FINGER STRUCTURE SUPERVISION
# Forces anatomical consistency

FIST  = {"A","S","E","M","N","T"}
OPEN  = {"B","C","O","W"}
THUMB = {"F","P","Q"}
INDEX = {"D","I","J","L"}

def finger_target(sign):
    if sign in FIST:  return 0
    if sign in OPEN:  return 1
    if sign in THUMB: return 2
    if sign in INDEX: return 3
    return 4


# DATA PATHS

RGB_ROOT  = "C:\MYDOWNLOADS\MYPROJECT\SIGN-LANGUAGE-TRANSLATOR-V3\Dataset\ASL_Dataset"
SKEL_ROOT = "C:\MYDOWNLOADS\MYPROJECT\SIGN-LANGUAGE-TRANSLATOR-V3\Dataset\Type_05_(Enhanced_Skeleton)"

OUT_DIR   = "Results\training_results"
CKPT_DIR  = f"{OUT_DIR}/checkpoints"
GRAPH_DIR = f"{OUT_DIR}/graphs"

os.makedirs(CKPT_DIR, exist_ok=True)
os.makedirs(GRAPH_DIR, exist_ok=True)


# DATA AUGMENTATION

rgb_transform = T.Compose([
    T.ToPILImage(),
    T.ColorJitter(0.25, 0.25, 0.25),
    T.RandomRotation(8),
    T.ToTensor()
])

skel_transform = T.Compose([
    T.ToPILImage(),
    T.RandomAffine(
        degrees=0,
        translate=(0.03, 0.03),
        scale=(0.97, 1.03)
    ),
    T.RandomRotation(8),
    T.ToTensor()
])

# DATASET

class ASLDataset(Dataset):
    """
    Loads paired RGB + Skeleton samples.
    Automatically mirrors left-hand samples for consistency.
    """

    def __init__(self, split, active_groups):
        self.samples = []

        self.classes = sorted([
            d for d in os.listdir(f"{RGB_ROOT}/{split}")
            if d.isalpha() or d.upper() in ["DEL", "SPACE"]
        ])

        self.cls2idx = {c: i for i, c in enumerate(self.classes)}
        self.cls2grp = {
            sign: grp
            for grp, signs in CONFUSION_GROUPS.items()
            for sign in signs
        }

        for cls in self.classes:
            if self.cls2grp[cls] not in active_groups:
                continue

            rgb_dir  = f"{RGB_ROOT}/{split}/{cls}"
            skel_dir = f"{SKEL_ROOT}/{split}/{cls}"

            for file in os.listdir(rgb_dir):
                if file in os.listdir(skel_dir):
                    self.samples.append((
                        f"{rgb_dir}/{file}",
                        f"{skel_dir}/{file}",
                        self.cls2idx[cls],
                        self.cls2grp[cls],
                        finger_target(cls)
                    ))

    def __len__(self):
        return len(self.samples)

    def _is_left_hand(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        xs = np.where(gray > 10)[1]
        return len(xs) and xs.mean() < IMG_SIZE / 2

    def _load_img(self, path, transform, flip):
        img = cv2.imread(path)
        img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        if flip:
            img = cv2.flip(img, 1)
        return transform(img)

    def __getitem__(self, idx):
        rgb_p, skel_p, y, grp, fing = self.samples[idx]

        skel_img = cv2.imread(skel_p)
        skel_img = cv2.resize(skel_img, (IMG_SIZE, IMG_SIZE))
        skel_img = cv2.cvtColor(skel_img, cv2.COLOR_BGR2RGB)

        flip = self._is_left_hand(skel_img)

        return (
            self._load_img(rgb_p,  rgb_transform,  flip),
            self._load_img(skel_p, skel_transform, flip),
            torch.tensor(y),
            torch.tensor(grp),
            torch.tensor(fing)
        )

# MODEL & AUXILIARY HEADS

model = ASLMultimodalModel(num_classes=28).to(DEVICE)

group_head  = nn.Linear(28, len(CONFUSION_GROUPS)).to(DEVICE)
finger_head = nn.Linear(28, 5).to(DEVICE)

# LOSSES

ALL_SIGNS = sorted(sum(CONFUSION_GROUPS.values(), []))
class_weights = [
    2.5 if s in CONFUSION_GROUPS[0]
    else 1.6 if s in CONFUSION_GROUPS[1]
    else 1.0
    for s in ALL_SIGNS
]

sign_loss   = nn.CrossEntropyLoss(weight=torch.tensor(class_weights).to(DEVICE))
group_loss  = nn.CrossEntropyLoss()
finger_loss = nn.CrossEntropyLoss()

# TRAINING STAGE

def train_stage(stage_id, active_groups, group_lambda, epochs):
    print(f"\n=== TRAINING STAGE {stage_id} ===")

    dataset = ASLDataset("train", active_groups)
    loader  = DataLoader(dataset, BATCH_SIZE, shuffle=True, num_workers=2)

    optimizer = optim.AdamW(
        list(model.parameters()) +
        list(group_head.parameters()) +
        list(finger_head.parameters()),
        lr=1e-4
    )

    epoch_losses = []

    for epoch in range(epochs):
        model.train()
        running_loss = 0.0

        loop = tqdm(loader, desc=f"Stage {stage_id} | Epoch {epoch+1}")

        for rgb, skel, y, grp, fing in loop:
            rgb, skel = rgb.to(DEVICE), skel.to(DEVICE)
            y, grp, fing = y.to(DEVICE), grp.to(DEVICE), fing.to(DEVICE)

            logits = model(rgb, skel)

            loss = (
                sign_loss(logits, y) +
                group_lambda * group_loss(group_head(logits), grp) +
                0.7 * finger_loss(finger_head(logits), fing)
            )

            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

            running_loss += loss.item()
            loop.set_postfix(loss=loss.item())

        avg_loss = running_loss / len(loader)
        epoch_losses.append(avg_loss)

        torch.save(
            model.state_dict(),
            f"{CKPT_DIR}/stage{stage_id}_epoch{epoch+1}.pth"
        )

    torch.save(
        model.state_dict(),
        f"{CKPT_DIR}/stage{stage_id}_FINAL.pth"
    )

    plt.plot(epoch_losses)
    plt.grid()
    plt.title(f"Stage {stage_id} Loss")
    plt.savefig(f"{GRAPH_DIR}/stage{stage_id}_loss.png")
    plt.close()

# CURRICULUM TRAINING
train_stage(1, [0,1,2],         0.6, EPOCHS_STAGE1)
train_stage(2, [0,1,2,3,4,5],   0.4, EPOCHS_STAGE2)
train_stage(3, list(CONFUSION_GROUPS.keys()), 0.2, EPOCHS_STAGE3)

print("\n TRAINING COMPLETE — CONFUSION-AWARE CURRICULUM FINISHED")
