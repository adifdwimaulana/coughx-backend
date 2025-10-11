import numpy as np
import librosa
import matplotlib.pyplot as plt
from tensorflow.keras.models import load_model
from src.utils import preprocess_audio   # your existing function

cnn = load_model("models/cnn_coughx_v1.h5", compile=False)
stats = np.load("models/cnn_coughx_v1_norm_stats.npz")
X_mean, X_std = stats["mean"], stats["std"]

filename = "husein-5.wav"
VALIDATION_AUDIO_DIR = "data/validation/audio"
audio_path = f"{VALIDATION_AUDIO_DIR}/{filename}"

# ---------------------------------------------------------------------------
# Helper: segmentation-based inference (frame-based, not duration-based)
# ---------------------------------------------------------------------------
def infer_long_audio_segments(
    audio_path: str,
    model,
    X_mean: float,
    X_std: float,
    sr_target: int = 22050,
    n_mels: int = 64,
    hop_length: int = 512,
    target_size: tuple = (64, 64),
    hop_ratio: float = 0.5,
    show_plot: bool = True,
):
    """
    Splits long audio into overlapping mel patches of width=target_size[1] (e.g. 64 frames),
    runs CNN on each patch, and aggregates the probabilities.
    """

    # 1️⃣ Load and trim the full audio
    y, sr = librosa.load(audio_path, sr=sr_target)
    y, _ = librosa.effects.trim(y)

    # 2️⃣ Compute mel-spectrogram for the entire audio
    mel_spec = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=n_mels, hop_length=hop_length)
    mel_db = librosa.power_to_db(mel_spec, ref=np.max)

    H, W_total = mel_db.shape
    W_train = target_size[1]       # expected CNN width (64)
    hop = int(W_train * hop_ratio) # 50% overlap

    probs, frame_idx = [], []

    # 3️⃣ Slide across mel frames
    for start in range(0, max(1, W_total - W_train + 1), hop):
        mel_slice = mel_db[:, start:start + W_train]

        # Pad last slice if shorter than 64 frames
        if mel_slice.shape[1] < W_train:
            pad_w = W_train - mel_slice.shape[1]
            mel_slice = np.pad(mel_slice, ((0, 0), (0, pad_w)), mode="constant")

        # Normalize with training stats
        mel_slice = (mel_slice - X_mean) / X_std

        # Reshape for CNN
        mel_input = mel_slice[np.newaxis, ..., np.newaxis]  # (1, 64, 64, 1)

        # Predict
        prob = float(model.predict(mel_input, verbose=0)[0, 0])
        probs.append(prob)
        frame_idx.append(start)

    probs = np.array(probs)
    mean_prob, max_prob = np.mean(probs), np.max(probs)

    # 4️⃣ Visualization
    # if show_plot and len(probs) > 1:
    #     plt.figure(figsize=(10, 4))
    #     plt.plot(frame_idx, probs, marker='o', label="Segment TB probability")
    #     plt.axhline(0.62, color="orange", ls="--", label="Inconclusive")
    #     plt.axhline(0.87, color="red", ls="--", label="TB+")
    #     plt.xlabel("Mel-frame start index")
    #     plt.ylabel("Predicted TB probability")
    #     plt.title(f"Segment-wise TB prediction — {audio_path.split('/')[-1]}")
    #     plt.legend()
    #     plt.tight_layout()
    #     plt.show()

    return mean_prob, max_prob, probs

# ---------------------------------------------------------------------------
#  Inference
# ---------------------------------------------------------------------------
mean_prob, max_prob, probs = infer_long_audio_segments(
    audio_path,
    model=cnn,
    X_mean=X_mean,
    X_std=X_std,
    target_size=(64, 64),
    hop_ratio=0.5,     # 50% overlap between 64-frame windows
)

# ---------------------------------------------------------------------------
#  Decision logic
# ---------------------------------------------------------------------------
if mean_prob < 0.62:
    label = "TB Negative"
elif mean_prob < 0.87:
    label = "Inconclusive"
else:
    label = "TB Positive"

print(f"\nFile: {filename}")
print(f"Mean probability: {mean_prob:.3f}")
print(f"Max probability: {max_prob:.3f}")
print(f"Decision: {label}")
