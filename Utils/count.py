import os

BASE_PATH = "C:\MYDOWNLOADS\MYPROJECT\SIGN-LANGUAGE-TRANSLATOR-V3\Dataset"

MODALITIES = [
    "ASL_Dataset",
    "Type_02_(Keypoint Based)",
    "Type_03_(Skeleton_Overlay)",
    "Type_04_(Isolated_Skeleton)",
    "Type_05_(Enhanced_Skeleton)"
]

splits = ["train", "val", "test"]

total_count = 0

for modality in MODALITIES:
    print(f"\n===== {modality} =====")

    modality_path = os.path.join(BASE_PATH, modality)

    for split in splits:
        split_path = os.path.join(modality_path, split)
        if not os.path.exists(split_path):
            print(f"  {split}: folder missing")
            continue

        split_total = 0

        for alphabet in sorted(os.listdir(split_path)):
            alphabet_path = os.path.join(split_path, alphabet)
            if not os.path.isdir(alphabet_path):
                continue

            num_images = len(os.listdir(alphabet_path))
            split_total += num_images
            total_count += num_images

            print(f"    {split}/{alphabet}: {num_images} images")

        print(f"  ➤ Total in {split}: {split_total}")

print("\n Grand Total Images Across All Modalities:", total_count)
