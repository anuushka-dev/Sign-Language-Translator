import os, shutil, random

SOURCE_BASE = "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/Root" 
DEST_BASE   = "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/Dataset"

MODALITIES = [
    "Type_01_(Raw_Gesture)",
    "Type_02_(Keypoint Based)",
    "Type_03_(Skeleton_Overlay)",
    "Type_04_(Isolated_Skeleton)",
    "Type_05_(Enhanced_Skeleton)"
]

train_ratio = 0.7
val_ratio   = 0.15
test_ratio  = 0.15

for modality in MODALITIES:
    print(f"\nProcessing Modality: {modality}")

    src_modality_path = os.path.join(SOURCE_BASE, modality)
    dst_modality_path = os.path.join(DEST_BASE, modality)

    # Create modality folder at destination
    os.makedirs(dst_modality_path, exist_ok=True)

    alphabets = sorted(os.listdir(src_modality_path))

    for alphabet in alphabets:
        alphabet_path = os.path.join(src_modality_path, alphabet)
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

        for split, flist in splits.items():
            split_dir = f"{dst_modality_path}/{split}/{alphabet}"
            os.makedirs(split_dir, exist_ok=True)

            for f in flist:
                src = os.path.join(alphabet_path, f)
                dst = os.path.join(split_dir, f)

                if os.path.exists(src):
                    shutil.move(src, dst)

print("\n Dataset successfully restructured into separate directory! ")
