"""Training pipeline with validation Macro-F1 tracking and checkpointing."""

import csv
import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
from sklearn.metrics import f1_score
import tensorflow as tf
from tensorflow import keras


class MacroF1Callback(keras.callbacks.Callback):
    """Callback computing true validation macro-F1 over the complete validation set at each epoch end."""

    def __init__(
        self,
        val_dataset: tf.data.Dataset,
        num_classes: int = 10,
        checkpoint_dir: Optional[Path] = None,
        patience: int = 5,
        min_delta: float = 0.0,
    ):
        super().__init__()
        self.val_dataset = val_dataset
        self.num_classes = num_classes
        self.checkpoint_dir = checkpoint_dir
        self.patience = patience
        self.min_delta = min_delta

        self.best_macro_f1 = -1.0
        self.best_val_loss = float("inf")
        self.best_epoch = -1
        self.wait = 0
        self.stopped_epoch = 0

        # Extract ground truth labels once
        y_true_list = []
        for _, y in val_dataset:
            y_true_list.extend(y.numpy())
        self.y_true = np.array(y_true_list)

    def on_epoch_end(self, epoch: int, logs: Optional[Dict[str, Any]] = None):
        logs = logs or {}
        # Predict on entire validation set
        preds = self.model.predict(self.val_dataset, verbose=0)
        y_pred = np.argmax(preds, axis=1)

        macro_f1 = float(f1_score(
            self.y_true, y_pred,
            labels=list(range(self.num_classes)),
            average="macro",
            zero_division=0,
        ))
        logs["val_macro_f1"] = macro_f1
        val_loss = float(logs.get("val_loss", float("inf")))

        # Check if new best checkpoint
        is_better = False
        if macro_f1 > self.best_macro_f1 + self.min_delta:
            is_better = True
        elif abs(macro_f1 - self.best_macro_f1) <= self.min_delta and val_loss < self.best_val_loss:
            is_better = True

        if is_better:
            self.best_macro_f1 = macro_f1
            self.best_val_loss = val_loss
            self.best_epoch = epoch
            self.wait = 0
            if self.checkpoint_dir:
                self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
                best_path = self.checkpoint_dir / "best_model.keras"
                self.model.save(best_path)
                print(f"\n[Epoch {epoch+1}] New best val_macro_f1: {macro_f1:.4f} (val_loss: {val_loss:.4f}) -> saved {best_path.name}")
        else:
            self.wait += 1
            if self.wait >= self.patience:
                self.stopped_epoch = epoch
                self.model.stop_training = True
                print(f"\n[Epoch {epoch+1}] Early stopping triggered (no improvement in {self.patience} epochs).")

        # Always save last checkpoint
        if self.checkpoint_dir:
            self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
            self.model.save(self.checkpoint_dir / "last_model.keras")


class EpochTimeCallback(keras.callbacks.Callback):
    """Log duration of each epoch."""
    def on_epoch_begin(self, epoch, logs=None):
        self.epoch_start_time = time.time()

    def on_epoch_end(self, epoch, logs=None):
        if logs is not None:
            logs["epoch_duration_sec"] = round(time.time() - self.epoch_start_time, 2)


def train_model(
    model: keras.Model,
    train_ds: tf.data.Dataset,
    val_ds: tf.data.Dataset,
    epochs: int,
    learning_rate: float,
    run_dir: Path,
    phase_name: str = "train",
    patience: int = 5,
    min_delta: float = 0.0,
    num_classes: int = 10,
) -> Dict[str, Any]:
    """Train given model with Adam optimizer and MacroF1Callback."""
    run_dir.mkdir(parents=True, exist_ok=True)
    checkpoints_dir = run_dir / "checkpoints" / phase_name
    checkpoints_dir.mkdir(parents=True, exist_ok=True)

    optimizer = keras.optimizers.Adam(learning_rate=learning_rate)
    loss_fn = keras.losses.SparseCategoricalCrossentropy(from_logits=False)
    model.compile(
        optimizer=optimizer,
        loss=loss_fn,
        metrics=["accuracy"],
    )

    macro_f1_cb = MacroF1Callback(
        val_dataset=val_ds,
        num_classes=num_classes,
        checkpoint_dir=checkpoints_dir,
        patience=patience,
        min_delta=min_delta,
    )
    time_cb = EpochTimeCallback()

    history_csv_path = run_dir / f"history_{phase_name}.csv"
    csv_logger = keras.callbacks.CSVLogger(str(history_csv_path), append=False)

    print(f"\n--- Starting Phase: {phase_name} (Max Epochs: {epochs}, LR: {learning_rate}) ---")
    start_time = time.time()
    history = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=epochs,
        callbacks=[macro_f1_cb, time_cb, csv_logger],
        verbose=1,
    )
    total_time = time.time() - start_time

    # Save summary
    summary_path = run_dir / f"model_summary_{phase_name}.txt"
    with open(summary_path, "w", encoding="utf-8") as f:
        model.summary(print_fn=lambda x: f.write(x + "\n"))

    result = {
        "phase": phase_name,
        "epochs_run": len(history.history["loss"]),
        "best_epoch": macro_f1_cb.best_epoch + 1,
        "best_val_macro_f1": macro_f1_cb.best_macro_f1,
        "best_val_loss": macro_f1_cb.best_val_loss,
        "total_time_seconds": round(total_time, 2),
        "best_checkpoint": str(checkpoints_dir / "best_model.keras"),
        "history": {k: [float(v) for v in vals] for k, vals in history.history.items()},
    }
    return result
