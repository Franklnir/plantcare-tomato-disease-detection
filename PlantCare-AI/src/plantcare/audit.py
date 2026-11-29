"""Audit system environment, configs, manifests and data integrity."""

import hashlib
import json
import platform
import sys
from pathlib import Path
from typing import Any, Dict


def get_environment_info(config_path: Path, manifests_dir: Path) -> Dict[str, Any]:
    """Capture full runtime environment, versions and hashes."""
    info = {
        "python_version": sys.version,
        "platform": platform.platform(),
        "processor": platform.processor(),
        "tensorflow_version": None,
        "gpus": [],
        "config_sha256": None,
        "manifests_sha256": {},
    }

    try:
        import tensorflow as tf
        info["tensorflow_version"] = tf.__version__
        info["gpus"] = [g.name for g in tf.config.list_physical_devices("GPU")]
    except ImportError:
        pass

    if config_path.exists():
        with open(config_path, "rb") as f:
            info["config_sha256"] = hashlib.sha256(f.read()).hexdigest()

    if manifests_dir.exists():
        for m in manifests_dir.glob("*.csv"):
            with open(m, "rb") as f:
                info["manifests_sha256"][m.name] = hashlib.sha256(f.read()).hexdigest()

    return info
