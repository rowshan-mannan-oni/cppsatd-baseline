"""Single training entrypoint for B4 and M1-M4.

Owner: Hamim. Week 0. Consumed by scripts/runner.py, never invoked by hand for a
reported run (a hand-invoked run tends not to reach the registry).

    python -m src.train --config configs/m2_t1b_c0_s42.yaml

Roster (§3.3):
  B4  CNN over word embeddings   -- pre-LLM DL reference
  M1  BERT-base                  -- isolates the effect of code pretraining
  M2  CodeBERT                   -- primary
  M3  CodeT5-base                -- primary
  M4  Flan-T5-base               -- Sheikhaei et al. comparability

Neither CodeBERT nor CodeT5 saw C++ in pretraining. M1 exists precisely to measure what
code pretraining buys on a language the code models never saw; that comparison is a
result, not filler, and it is named as an explicit construct threat in the paper.

MODEL ADAPTER SEAM. Only the encoder-classification path (B4/M1/M2) is implemented.
M3/M4 are seq2seq and can be run either as encoder+classification head or as
text-to-text label generation -- and which one is correct depends on Sheikhaei protocol
fidelity, which is Mainul's area and a W2 decision. Register a new adapter in ADAPTERS
rather than branching inside build_model().

CONTEXT CONDITIONS. C0 runs today. C1-C4/C2p/C2s route through src.data.model_input to
src/context.py, which Mainul owns (W0 item 3).

On an 8 GB card (risk R9 fallback): batch 8 + gradient accumulation.
"""

import argparse
import hashlib
import json
import time
from pathlib import Path

import numpy as np
import torch
import yaml
from transformers import (
    AutoConfig,
    AutoModelForSequenceClassification,
    AutoTokenizer,
    EarlyStoppingCallback,
    Trainer,
    TrainingArguments,
    set_seed,
)

from src import data, metrics, registry

REPO_ROOT = Path(__file__).resolve().parents[1]
LOGS_DIR = REPO_ROOT / "runs" / "logs"

# T2 label order is fixed here so per-class columns line up across every run and fold.
T2_LABELS = list(data.SATD_CLASSES)
T1_LABELS = ["NON-SATD", "SATD"]


def task_labels(task):
    return T2_LABELS if task == "t2" else T1_LABELS


def _record_path(path):
    """Repo-relative when possible, absolute otherwise.

    Registry paths should be portable across checkouts, but a run whose logs are
    directed outside the repo must still record a usable path rather than crash
    after the training has already been paid for.
    """
    path = Path(path)
    try:
        return str(path.relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def config_hash(config):
    """Stable hash of the config, so a registry row traces back to exact settings."""
    return hashlib.sha256(
        json.dumps(config, sort_keys=True, default=str).encode()
    ).hexdigest()[:12]


class TorchTextDataset(torch.utils.data.Dataset):
    def __init__(self, encodings, labels):
        self.encodings = encodings
        self.labels = labels

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        item = {k: torch.tensor(v[idx]) for k, v in self.encodings.items()}
        item["labels"] = torch.tensor(self.labels[idx])
        return item


def encode(rows, labels, tokenizer, context, max_length):
    """Rows -> tokenised dataset. Context assembly is delegated to src.data."""
    texts = [data.model_input(row, context) for row in rows]
    encodings = tokenizer(
        texts,
        truncation=True,
        padding="max_length",
        max_length=max_length,
    )
    return TorchTextDataset(encodings, labels)


def build_encoder_classifier(model_name, num_labels):
    return AutoModelForSequenceClassification.from_pretrained(
        model_name, num_labels=num_labels
    )


def build_tiny_encoder_classifier(model_name, num_labels):
    """Randomly-initialised 2-layer encoder for fast offline tests. Never for a result."""
    config = AutoConfig.from_pretrained(
        model_name,
        num_labels=num_labels,
        num_hidden_layers=2,
        num_attention_heads=2,
        hidden_size=128,
        intermediate_size=256,
    )
    return AutoModelForSequenceClassification.from_config(config)


# Model-adapter registry. M3/M4 (seq2seq) are deliberately absent -- see module docstring.
ADAPTERS = {
    "B4": build_encoder_classifier,
    "M1": build_encoder_classifier,
    "M2": build_encoder_classifier,
    "_TINY": build_tiny_encoder_classifier,
}


def build_model(config, num_labels):
    model_id = config["model"]
    if model_id not in ADAPTERS:
        raise NotImplementedError(
            f"no adapter registered for model {model_id!r}. Encoder-classification "
            f"models are {sorted(k for k in ADAPTERS if not k.startswith('_'))}; "
            "M3/M4 are seq2seq and need an adapter added to ADAPTERS (W2 decision, "
            "coordinate with Mainul on Sheikhaei protocol fidelity)"
        )
    return ADAPTERS[model_id](config["model_name"], num_labels)


def compute_metrics_fn(label_names):
    def _compute(eval_pred):
        logits, y_true_idx = eval_pred
        y_pred_idx = np.argmax(logits, axis=-1)
        y_true = [label_names[i] for i in y_true_idx]
        y_pred = [label_names[i] for i in y_pred_idx]
        report = metrics.classification_report(y_true, y_pred)
        return {
            "macro_f1": report["macro_f1"],
            "macro_f1_no_doc": report["macro_f1_no_doc"],
            "accuracy": report["accuracy"],
            "mcc": report["mcc"],
        }

    return _compute


def run_from_config(config, *, splits=None):
    """Execute one run and return a registry record. The runner's executor contract.

    `splits` is {"train": [row dicts], "val": [...], "test": [...]} with each row
    carrying the raw fields plus an integer "label". When None, it is loaded from
    the frozen JSON named by config["split"] -- not implemented until Rowshan's
    splits land, so the harness is exercised by passing `splits` directly.
    """
    started = time.time()
    set_seed(config["seed"])

    if splits is None:
        raise NotImplementedError(
            "loading frozen splits from data/splits/ is not wired up yet (Rowshan, W0). "
            "Pass splits= explicitly until the JSON lands."
        )

    label_names = task_labels(config["task"])
    train_cfg = config["train"]

    tokenizer = AutoTokenizer.from_pretrained(config["model_name"])
    model = build_model(config, num_labels=len(label_names))

    datasets = {
        name: encode(
            [r for r in rows],
            [r["label"] for r in rows],
            tokenizer,
            config["context"],
            train_cfg["max_length"],
        )
        for name, rows in splits.items()
    }

    run_dir = LOGS_DIR / config["run_id"]
    run_dir.mkdir(parents=True, exist_ok=True)

    # fp16 is CUDA-only; on the server it is on, on a Mac/CPU box it must be off or
    # Trainer raises. Honour the config but never let it break a non-CUDA smoke test.
    use_fp16 = bool(train_cfg.get("fp16", False)) and torch.cuda.is_available()

    args = TrainingArguments(
        output_dir=str(run_dir / "checkpoints"),
        seed=config["seed"],
        data_seed=config["seed"],
        learning_rate=train_cfg["lr"],
        per_device_train_batch_size=train_cfg["batch_size"],
        per_device_eval_batch_size=train_cfg["batch_size"],
        gradient_accumulation_steps=train_cfg.get("grad_accum", 1),
        num_train_epochs=train_cfg["epochs"],
        warmup_ratio=train_cfg.get("warmup_ratio", 0.1),
        weight_decay=train_cfg.get("weight_decay", 0.01),
        fp16=use_fp16,
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="macro_f1",
        greater_is_better=True,
        save_total_limit=1,
        logging_dir=str(run_dir / "logs"),
        report_to=[],
        disable_tqdm=True,
    )

    callbacks = []
    patience = train_cfg.get("early_stopping_patience")
    if patience:
        callbacks.append(EarlyStoppingCallback(early_stopping_patience=patience))

    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=datasets["train"],
        eval_dataset=datasets["val"],
        compute_metrics=compute_metrics_fn(label_names),
        callbacks=callbacks,
    )
    trainer.train()

    predictions = trainer.predict(datasets["test"])
    y_pred_idx = np.argmax(predictions.predictions, axis=-1)
    y_true_idx = predictions.label_ids
    y_true = [label_names[i] for i in y_true_idx]
    y_pred = [label_names[i] for i in y_pred_idx]

    report = metrics.classification_report(y_true, y_pred)

    # McNemar needs the paired per-example predictions; an F1 score cannot be
    # un-baked into them. Saved from W0, non-negotiable.
    predictions_path = run_dir / "predictions.jsonl"
    with open(predictions_path, "w") as f:
        for row, true_label, pred_label in zip(splits["test"], y_true, y_pred):
            f.write(
                json.dumps(
                    {
                        "projectname": row.get("projectname"),
                        "comment_id": row.get("comment_id"),
                        "y_true": true_label,
                        "y_pred": pred_label,
                    }
                )
                + "\n"
            )

    return {
        "run_id": config["run_id"],
        "task": config["task"],
        "model": config["model"],
        "context": config["context"],
        "imbalance": config.get("imbalance", "I0"),
        "split": config["split"],
        "seed": config["seed"],
        "macro_f1": report["macro_f1"],
        "macro_f1_no_doc": report["macro_f1_no_doc"],
        "per_class_f1_json": json.dumps(report["per_class_f1"]),
        "per_class_p_json": json.dumps(report["per_class_precision"]),
        "per_class_r_json": json.dumps(report["per_class_recall"]),
        "mcc": report["mcc"],
        "accuracy": report["accuracy"],
        "config_hash": config_hash(config),
        "wall_clock_s": round(time.time() - started, 2),
        "predictions_path": _record_path(predictions_path),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument(
        "--allow-dirty",
        action="store_true",
        help="append even with uncommitted changes under src/, configs/, scripts/",
    )
    args = parser.parse_args()

    config = yaml.safe_load(args.config.read_text())
    record = run_from_config(config)
    registry.append(record, allow_dirty=args.allow_dirty)
    print(f"{record['run_id']}: macro_f1={record['macro_f1']:.4f}")


if __name__ == "__main__":
    main()
