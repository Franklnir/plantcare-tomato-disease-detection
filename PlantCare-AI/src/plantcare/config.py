"""Configuration loader and validator for PlantCare-AI."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional
import yaml
import json
import hashlib


@dataclass
class DatasetConfig:
    source: str = "mohanty/PlantVillage"
    revision: Optional[str] = None
    variant: str = "color"
    crop: str = "Tomato"
    validation_fraction_of_official_train: float = 0.20
    preserve_official_test: bool = True


@dataclass
class ModelTrainConfig:
    epochs: int = 30
    learning_rate: float = 0.001
    unfreeze_last_layers: Optional[int] = None


@dataclass
class TrainingConfig:
    optimizer: str = "adam"
    loss: str = "sparse_categorical_crossentropy"
    selection_metric: str = "val_macro_f1"
    tie_breaker: str = "val_loss"
    patience: int = 5
    min_delta: float = 0.0
    dropout: float = 0.3
    class_weight: str = "none"
    custom_cnn: ModelTrainConfig = field(default_factory=lambda: ModelTrainConfig(epochs=30, learning_rate=0.001))
    b2_head: ModelTrainConfig = field(default_factory=lambda: ModelTrainConfig(epochs=10, learning_rate=0.001))
    b2_finetune: ModelTrainConfig = field(default_factory=lambda: ModelTrainConfig(epochs=20, learning_rate=0.00001, unfreeze_last_layers=30))


@dataclass
class ExperimentConfig:
    seed: int = 42
    image_size: List[int] = field(default_factory=lambda: [260, 260])
    num_classes: int = 10
    batch_size: int = 16
    dataset: DatasetConfig = field(default_factory=DatasetConfig)
    training: TrainingConfig = field(default_factory=TrainingConfig)
    raw_dict: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def load(cls, path: str | Path) -> "ExperimentConfig":
        p = Path(path)
        if not p.exists():
            raise FileNotFoundError(f"Config file not found: {p}")
        with open(p, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}

        ds_data = data.get("dataset", {})
        ds_cfg = DatasetConfig(
            source=ds_data.get("source", "mohanty/PlantVillage"),
            revision=ds_data.get("revision"),
            variant=ds_data.get("variant", "color"),
            crop=ds_data.get("crop", "Tomato"),
            validation_fraction_of_official_train=float(ds_data.get("validation_fraction_of_official_train", 0.20)),
            preserve_official_test=bool(ds_data.get("preserve_official_test", True)),
        )

        tr_data = data.get("training", {})
        cnn_data = tr_data.get("custom_cnn", {})
        b2_head_data = tr_data.get("b2_head", {})
        b2_fine_data = tr_data.get("b2_finetune", {})

        tr_cfg = TrainingConfig(
            optimizer=tr_data.get("optimizer", "adam"),
            loss=tr_data.get("loss", "sparse_categorical_crossentropy"),
            selection_metric=tr_data.get("selection_metric", "val_macro_f1"),
            tie_breaker=tr_data.get("tie_breaker", "val_loss"),
            patience=int(tr_data.get("patience", 5)),
            min_delta=float(tr_data.get("min_delta", 0.0)),
            dropout=float(tr_data.get("dropout", 0.3)),
            class_weight=str(tr_data.get("class_weight", "none")),
            custom_cnn=ModelTrainConfig(
                epochs=int(cnn_data.get("epochs", 30)),
                learning_rate=float(cnn_data.get("learning_rate", 0.001)),
            ),
            b2_head=ModelTrainConfig(
                epochs=int(b2_head_data.get("epochs", 10)),
                learning_rate=float(b2_head_data.get("learning_rate", 0.001)),
            ),
            b2_finetune=ModelTrainConfig(
                epochs=int(b2_fine_data.get("epochs", 20)),
                learning_rate=float(b2_fine_data.get("learning_rate", 0.00001)),
                unfreeze_last_layers=int(b2_fine_data.get("unfreeze_last_layers", 30)),
            ),
        )

        return cls(
            seed=int(data.get("seed", 42)),
            image_size=list(data.get("image_size", [260, 260])),
            num_classes=int(data.get("num_classes", 10)),
            batch_size=int(data.get("batch_size", 16)),
            dataset=ds_cfg,
            training=tr_cfg,
            raw_dict=data,
        )

    def compute_sha256(self) -> str:
        content = json.dumps(self.raw_dict, sort_keys=True)
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def validate(self, strict_revision: bool = False):
        if self.image_size != [260, 260]:
            raise ValueError(f"image_size must be [260, 260], got {self.image_size}")
        if self.num_classes != 10:
            raise ValueError(f"num_classes must be 10, got {self.num_classes}")
        if strict_revision and not self.dataset.revision:
            raise ValueError("dataset.revision must not be null for final run!")
