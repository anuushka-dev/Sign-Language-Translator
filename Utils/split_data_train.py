import os
import shutil

BASE_PATH = "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/Root" 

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

print("\n Dataset successfully restored to original structure!")
