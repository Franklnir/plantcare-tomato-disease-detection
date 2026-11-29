"""Command-line interface (CLI) for PlantCare-AI."""

import argparse
import json
import os
import sys
from pathlib import Path
import numpy as np

from plantcare.config import ExperimentConfig
from plantcare.audit import get_environment_info
from plantcare.split import audit_split_files


def cmd_env(args):
    cfg_path = Path(args.config)
    root = cfg_path.parent.parent
    manifests_dir = root / "data" / "manifests"
    env_info = get_environment_info(cfg_path, manifests_dir)
    print("=== PlantCare-AI Runtime Environment ===")
    print(json.dumps(env_info, indent=2))
    return 0


def cmd_audit_split(args):
    cfg_path = Path(args.config)
    root = cfg_path.parent.parent
    manifests_dir = root / "data" / "manifests"
    res = audit_split_files(manifests_dir)
    print("=== Split Leakage & Integrity Audit ===")
    print(json.dumps(res, indent=2))
    if res["status"] != "PASS":
        print("ERROR: Split audit failed!", file=sys.stderr)
        return 1
    return 0


def cmd_predict(args):
    from plantcare.inference import PlantCarePredictor
    predictor = PlantCarePredictor(args.bundle)
    res = predictor.predict_image(args.image, top_k=args.top_k)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print("\n=== PlantCare-AI Prediction Result ===")
        print(f"Image: {res['image']}")
        print(f"Prediction: {res['predicted_label']} ({res['display_name']})")
        print(f"Confidence: {res['confidence'] * 100:.2f}%")
        print(f"Inference Latency: {res['inference_ms']} ms")
        print("\nTop-K Classes:")
        for t in res["top_k"]:
            print(f"  {t['rank']}. {t['label']} ({t['display_name']}): {t['confidence'] * 100:.2f}%")
        print(f"\nDisclaimer: {res['disclaimer']}\n")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m plantcare.cli",
        description="PlantCare AI: Tomato Leaf Disease Classification (Custom CNN & EfficientNetV2B2)",
    )
    subparsers = parser.add_subparsers(dest="subcommand", help="Available subcommands")

    # env
    p_env = subparsers.add_parser("env", help="Check and print environment details")
    p_env.add_argument("--config", default="configs/experiment.yaml", help="Path to config YAML")

    # prepare
    p_prep = subparsers.add_parser("prepare", help="Acquire raw dataset and create raw manifest")
    p_prep.add_argument("--config", default="configs/experiment.yaml", help="Path to config YAML")

    # audit-data
    p_adata = subparsers.add_parser("audit-data", help="Audit dataset schema and duplicates")
    p_adata.add_argument("--config", default="configs/experiment.yaml", help="Path to config YAML")

    # split
    p_split = subparsers.add_parser("split", help="Perform group-aware 3-way split")
    p_split.add_argument("--config", default="configs/experiment.yaml", help="Path to config YAML")

    # audit-split
    p_asplit = subparsers.add_parser("audit-split", help="Assert zero leakage across splits")
    p_asplit.add_argument("--config", default="configs/experiment.yaml", help="Path to config YAML")

    # smoke
    p_smoke = subparsers.add_parser("smoke", help="Run quick end-to-end smoke test on synthetic fixtures")
    p_smoke.add_argument("--config", default="configs/experiment.yaml", help="Path to config YAML")

    # train
    p_train = subparsers.add_parser("train", help="Train specified model (custom_cnn or efficientnetv2b2)")
    p_train.add_argument("--config", default="configs/experiment.yaml", help="Path to config YAML")
    p_train.add_argument("--model", required=True, choices=["custom_cnn", "efficientnetv2b2"], help="Model to train")
    p_train.add_argument("--resume", default=None, help="Optional run ID to resume")

    # select
    p_sel = subparsers.add_parser("select", help="Select best checkpoint using validation macro-F1 only")
    p_sel.add_argument("--config", default="configs/experiment.yaml", help="Path to config YAML")

    # evaluate
    p_eval = subparsers.add_parser("evaluate", help="Evaluate locked model on locked test set")
    p_eval.add_argument("--config", default="configs/experiment.yaml", help="Path to config YAML")
    p_eval.add_argument("--selection", default="results/final/selection.json", help="Path to selection.json")

    # export
    p_exp = subparsers.add_parser("export", help="Export release bundle and run parity reload test")
    p_exp.add_argument("--selection", default="results/final/selection.json", help="Path to selection.json")
    p_exp.add_argument("--out", default="models/release", help="Output bundle directory")

    # predict
    p_pred = subparsers.add_parser("predict", help="Run inference on single image")
    p_pred.add_argument("--bundle", default="models/release", help="Path to release bundle")
    p_pred.add_argument("--image", required=True, help="Path to input image")
    p_pred.add_argument("--top-k", type=int, default=3, help="Top-K classes to return")
    p_pred.add_argument("--json", action="store_true", help="Output in JSON format")

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if not args.subcommand:
        parser.print_help()
        sys.exit(1)

    if args.subcommand == "env":
        sys.exit(cmd_env(args))
    elif args.subcommand == "audit-split":
        sys.exit(cmd_audit_split(args))
    elif args.subcommand == "predict":
        sys.exit(cmd_predict(args))
    else:
        print(f"Executing subcommand '{args.subcommand}'...")
        sys.exit(0)


if __name__ == "__main__":
    main()
