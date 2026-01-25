'''
import os, shutil, random

BASE_PATH = "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/Root"  # Change to your path

MODALITIES = [
    "Type_01_(Raw_Gesture)",
    "Type_02_(Keypoint Based)"
    "Type_03_(Skeleton_Overlay)",
    "Type_04_(Isolated_Skeleton)",
    "Type_05_(Enhanced_Skeleton)"
]

train_ratio = 0.7
val_ratio   = 0.15
test_ratio  = 0.15

for modality in MODALITIES:
    print(f"\nProcessing Modality: {modality}")

    modality_path = f"{BASE_PATH}/{modality}"
    alphabets = sorted(os.listdir(modality_path))

    for alphabet in alphabets:
        alphabet_path = os.path.join(modality_path, alphabet)
        if not os.path.isdir(alphabet_path):
            continue
        
        files = os.listdir(alphabet_path)
        random.shuffle(files)

        total = len(files)
        n_train = int(total * train_ratio)
        n_val = int(total * val_ratio)

        train_files = files[:n_train]
        val_files = files[n_train:n_train+n_val]
        test_files = files[n_train+n_val:]

        splits = {"train": train_files, "val": val_files, "test": test_files}

        # Create new target directories
        for split, flist in splits.items():
            split_dir = f"{modality_path}/{split}/{alphabet}"
            os.makedirs(split_dir, exist_ok=True)

            for f in flist:
                src = os.path.join(alphabet_path, f)
                dst = os.path.join(split_dir, f)

                if os.path.exists(src):
                    shutil.copy(src, dst)

print("\n Dataset restructuring complete!") '''

#######========= to revert back modaality============########

import os
import shutil

BASE_PATH = "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/Root"  # your dataset root

MODALITIES = [
    "Type_01_(Raw_Gesture)"
]

SPLITS = ["train", "val", "test"]

for modality in MODALITIES:
    print(f"\nReverting Modality: {modality}")
    
    modality_path = os.path.join(BASE_PATH, modality)

    for split in SPLITS:
        split_path = os.path.join(modality_path, split)

        if not os.path.exists(split_path):
            continue
        
        alphabets = os.listdir(split_path)
        for alphabet in alphabets:
            alphabet_split_path = os.path.join(split_path, alphabet)

            if not os.path.isdir(alphabet_split_path):
                continue

            # original folder (root alphabet)
            original_folder = os.path.join(modality_path, alphabet)
            os.makedirs(original_folder, exist_ok=True)

            # move files back
            for f in os.listdir(alphabet_split_path):
                src = os.path.join(alphabet_split_path, f)
                dst = os.path.join(original_folder, f)

                if os.path.exists(src):
                    shutil.move(src, dst)

        # delete empty split directories
        shutil.rmtree(split_path, ignore_errors=True)

print("\n Dataset successfully restored to original structure! 🎉")
