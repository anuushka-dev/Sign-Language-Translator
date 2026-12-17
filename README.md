# ASL alphabet recognition

This prototype combines an RGB frame with a drawing of hand landmarks to classify the 26 letters of the American Sign Language alphabet and two editing symbols. It handles isolated signs. Continuous signing, grammar and sentence translation are outside its scope.

[Case study](https://anushkadev.vercel.app/sign-language) · [Per-class results](Results/evaluation-output/per_class_accuracy.txt) · [Confusion matrix](Results/evaluation-output/confusion_matrix_normalized.png) · [First version](https://github.com/anuushka-dev/Sign-Language-translator-v1)

## Run in GitHub Codespaces

[Open ASL alphabet explorer in Codespaces](https://codespaces.new/anuushka-dev/Sign-Language-Translator). Choose `main`, click **Create codespace**, then open **Terminal → New Terminal** and run this from the repository root.

```sh
bash .devcontainer/run.sh
```

When the server is ready, open **Ports → 5173 → Open in Browser**. Inspect the recorded per-letter results and select symbols to build a sentence. This client works without camera access or a checkpoint. Follow [local recognition](#local-recognition) for the separate inference service.

Press **Ctrl+C** to stop the server. Save your changes and [stop the codespace](https://github.com/codespaces) to end compute usage.

## What the model sees

The [PyTorch model](models/multimodal.py) uses EfficientNet-B0 for RGB images and a smaller convolutional network for skeleton images. Each branch produces 128 features. A classifier combines the two vectors into 28 scores.

A single frame can confuse similar hand shapes. The [WebSocket service](backend/app.py) looks at a one-second window, requires at least five predictions and accepts a symbol when it has at least 60% of the votes. It then holds that symbol briefly.

## Results

The recorded evaluation shows where the model still struggles. For example, K scored 88.89% and V scored 89.19% on their respective samples. These figures describe the saved evaluation split. They do not measure recognition for a new signer, camera or background.

![Accuracy by symbol in the original evaluation](Results/evaluation-output/per_class_accuracy.png)

## Explore without a model

The [React client](frontend/) lets you inspect all 28 recorded scores and try the text builder with manually selected symbols. It runs without a camera, server or model. Use Node.js 22.12 or later.

```sh
cd frontend
npm ci
npm run dev
```

## Local recognition

The public repository excludes the training data and weights. For live inference, provide a trusted 28-class PyTorch state dictionary at `checkpoints/stage3_FINAL.pth` or set `ASL_MODEL_PATH`. The [label order](inference_config.py) matches the sorted uppercase training folders, including `DEL` and `SPACE`.

From the repository root, use a Python 3.11 virtual environment and choose one of the following interfaces. Torchvision may download ImageNet weights on first use.

**Webcam and speech** · The [Streamlit interface](run.py) uses the camera and speech engine on the machine running Python. On Linux, pyttsx3 may require eSpeak.

```sh
python -m pip install -r backend/requirements.txt
python -m pip install streamlit pyttsx3
python -m streamlit run run.py
```

**WebSocket API** · To integrate your own local client, run the following commands.

```sh
python -m pip install -r backend/requirements.txt
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

Send JPEG data URLs as text frames to `ws://127.0.0.1:8000/ws`. A reply such as `{"symbol":"A"}` represents one recognition result. A dash means that no stable symbol is available. The client handles text assembly.

## Training notes

[train.py](train.py) expects paired RGB and skeleton images under `Dataset/ASL_Dataset/train` and `Dataset/Type_05_(Enhanced_Skeleton)/train` with matching filenames in each class directory. Set `ASL_DATASET` to change the dataset root. Install Matplotlib and tqdm in addition to the backend requirements for training. Checkpoints are written under `Results/training_results/checkpoints/`.

[Anushka](https://github.com/anuushka-dev) · MIT License
