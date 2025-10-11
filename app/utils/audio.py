import numpy as np
import librosa

def preprocess_audio(
    audio_path: str,
    sr: int = 22050,
    n_mels: int = 64,
    hop_length: int = 512,
    target_size: tuple = (64, 64),
    X_mean: float = 0.0,
    X_std: float = 1.0,
):
    """
    Preprocess a single audio file into a normalized Mel-spectrogram input for CNN inference.

    Steps:
      1. Load mono audio (sr=22.05 kHz)
      2. Trim silence
      3. Extract 64x64 Mel-spectrogram (same as training)
      4. Convert to decibel scale (dB)
      5. Pad or crop to target size
      6. Normalize using training mean/std
      7. Reshape to (1, 64, 64, 1)
    """
    # 1. Load audio and trim silence
    y, sr = librosa.load(audio_path, sr=sr)
    y, _ = librosa.effects.trim(y)

    # 2. Extract mel spectrogram
    mel_spec = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=n_mels, hop_length=hop_length)
    mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)

    # 3. Resize/pad to target (64x64)
    mel_padded = mel_spec_db
    if mel_spec_db.shape[1] < target_size[1]:
        pad_width = target_size[1] - mel_spec_db.shape[1]
        mel_padded = np.pad(mel_spec_db, ((0, 0), (0, pad_width)), mode='constant')
    elif mel_spec_db.shape[1] > target_size[1]:
        mel_padded = mel_spec_db[:, :target_size[1]]

    # 4. Normalize (use same X_mean and X_std as training)
    mel_normalized = (mel_padded - X_mean) / X_std

    # 5. Reshape for CNN input
    mel_input = mel_normalized.reshape(1, target_size[0], target_size[1], 1)

    return mel_input

def inference_short_audio(model, audio_path: str, X_mean: float, X_std: float):
    """
    Inference on a short audio file (less than 10 seconds).
    Returns the predicted probability and label.
    """
    mel_input = preprocess_audio(audio_path, X_mean=X_mean, X_std=X_std)
    probability = model.predict(mel_input)[0][0]

    if probability < 0.62:
        label = "TB Negative"
    elif probability >= 0.62 and probability < 0.87:
        label = "Inconclusive"
    else:
        label = "TB Positive"

    return probability, label
