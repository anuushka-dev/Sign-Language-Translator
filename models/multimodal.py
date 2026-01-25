import torch
import torch.nn as nn
from torchvision.models import efficientnet_b0, EfficientNet_B0_Weights

class ASLMultimodalModel(nn.Module):
    def __init__(self, num_classes=26):
        super().__init__()

        # IMAGE BRANCH (EfficientNetB0)
        self.img_model = efficientnet_b0(weights=EfficientNet_B0_Weights.IMAGENET1K_V1)
        self.img_model.classifier = nn.Identity()  # remove final classifier

        self.img_fc = nn.Sequential(
            nn.Linear(1280, 256),
            nn.ReLU(),
            nn.BatchNorm1d(256),
            nn.Dropout(0.3),
            nn.Linear(256, 128),
            nn.ReLU()
        )

        # SKELETON IMAGE BRANCH (CNN)
        self.skel_cnn = nn.Sequential(
            nn.Conv2d(3, 32, 3, padding=1), nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Conv2d(32, 64, 3, padding=1), nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Conv2d(64, 128, 3, padding=1), nn.ReLU(),
            nn.AdaptiveAvgPool2d((1, 1)),
        )

        self.skel_fc = nn.Sequential(
            nn.Flatten(),
            nn.Dropout(0.3),
            nn.Linear(128, 128),
            nn.ReLU()
        )
        # FUSION + CLASSIFIER

        # 128 (img) + 128 (skeleton) = 256
        self.fc = nn.Sequential(
            nn.Linear(256, 512),
            nn.ReLU(),
            nn.Dropout(0.3),

            nn.Linear(512, 256),
            nn.ReLU(),
            nn.Dropout(0.3),

            nn.Linear(256, num_classes)
        )

    def forward(self, img, skel):
        # IMAGE BRANCH
        x1 = self.img_model(img)     # shape: (B, 1280)
        x1 = self.img_fc(x1)         # shape: (B, 128)

        # SKELETON BRANCH
        x2 = self.skel_cnn(skel)     # shape: (B, 128, 1, 1)
        x2 = self.skel_fc(x2)        # shape: (B, 128)

        # FUSION
        fused = torch.cat([x1, x2], dim=1)   # shape: (B, 256)

        # CLASSIFIER
        out = self.fc(fused)

        return out

