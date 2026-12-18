from __future__ import annotations

import argparse
import json
import math
import random
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import accuracy_score, classification_report
from torch.nn.utils import clip_grad_norm_
from torch import nn
from torch.optim import AdamW
from torch.optim.lr_scheduler import CosineAnnealingLR
from tqdm.auto import tqdm

from src.config import CLASS_NAMES, MODELS_DIR, NUM_CLASSES, SEED, SPLITS_DIR
from src.torch_data import (
    ImageClassificationDataset,
    build_eval_transform,
    build_train_transform,
    make_loader,
)
from src.torch_model_factory import (
    DEFAULT_TORCH_MODELS,
    build_torch_model,
    count_trainable,
    freeze_backbone,
    get_model_data_config,
    trainable_parameters,
    unfreeze_all,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="PyTorch/timm 5-fold transfer-learning training.")
    parser.add_argument("--model", default="tv_efficientnet_v2_s", help="Model name from the project registry.")
    parser.add_argument("--folds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    parser.add_argument("--splits-csv", default=str(SPLITS_DIR / "dev_folds.csv"))
    parser.add_argument("--output-dir", default=str(MODELS_DIR / "torch"))
    parser.add_argument("--image-size", type=int, default=0, help="0 means using the model default input size.")
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--eval-batch-size", type=int, default=0, help="0 means using the training batch size.")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--prefetch-factor", type=int, default=4)
    parser.add_argument("--head-epochs", type=int, default=8)
    parser.add_argument("--finetune-epochs", type=int, default=45)
    parser.add_argument("--head-lr", type=float, default=3e-4)
    parser.add_argument("--finetune-lr", type=float, default=2e-5)
    parser.add_argument("--weight-decay", type=float, default=1e-4)
    parser.add_argument("--label-smoothing", type=float, default=0.05)
    parser.add_argument("--random-erasing", type=float, default=0.15)
    parser.add_argument("--auto-augment", default="rand-m9-mstd0.5-inc1", help="timm auto_augment policy, e.g. rand-m9-mstd0.5-inc1.")
    parser.add_argument("--grad-accum-steps", type=int, default=1)
    parser.add_argument("--clip-grad-norm", type=float, default=1.0)
    parser.add_argument("--patience", type=int, default=9)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--matmul-precision", choices=["highest", "high", "medium"], default="high")
    parser.add_argument("--allow-tf32", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--channels-last", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--torch-compile", action=argparse.BooleanOptionalAction, default=False)
    parser.add_argument("--pretrained", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--amp", action=argparse.BooleanOptionalAction, default=True)
    return parser.parse_args()


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.benchmark = True


def configure_torch_runtime(args: argparse.Namespace) -> None:
    torch.set_float32_matmul_precision(args.matmul_precision)
    if torch.cuda.is_available():
        torch.backends.cuda.matmul.allow_tf32 = args.allow_tf32
        torch.backends.cudnn.allow_tf32 = args.allow_tf32


def accuracy_from_logits(logits: torch.Tensor, targets: torch.Tensor) -> float:
    preds = logits.argmax(dim=1)
    return (preds == targets).float().mean().item()


def run_epoch(
    model: nn.Module,
    loader: torch.utils.data.DataLoader,
    criterion: nn.Module,
    optimizer: torch.optim.Optimizer | None,
    device: torch.device,
    scaler: torch.amp.GradScaler | None,
    amp: bool,
    desc: str,
    grad_accum_steps: int = 1,
    clip_grad_norm: float = 0.0,
    channels_last: bool = False,
) -> tuple[float, float]:
    is_train = optimizer is not None
    model.train(is_train)
    total_loss = 0.0
    total_correct = 0
    total_seen = 0

    progress = tqdm(loader, desc=desc, leave=False)
    if is_train:
        optimizer.zero_grad(set_to_none=True)

    for step, (images, targets) in enumerate(progress, start=1):
        images = images.to(device, non_blocking=True)
        targets = targets.to(device, non_blocking=True)
        if channels_last and images.ndim == 4:
            images = images.contiguous(memory_format=torch.channels_last)

        with torch.set_grad_enabled(is_train), torch.amp.autocast("cuda", enabled=amp and device.type == "cuda"):
            logits = model(images)
            loss = criterion(logits, targets)

        if is_train:
            loss_for_backward = loss / grad_accum_steps
            if scaler is not None and scaler.is_enabled():
                scaler.scale(loss_for_backward).backward()
            else:
                loss_for_backward.backward()

            should_step = step % grad_accum_steps == 0 or step == len(loader)
            if should_step:
                if clip_grad_norm > 0:
                    if scaler is not None and scaler.is_enabled():
                        scaler.unscale_(optimizer)
                    clip_grad_norm_(trainable_parameters(model), max_norm=clip_grad_norm)

                if scaler is not None and scaler.is_enabled():
                    scaler.step(optimizer)
                    scaler.update()
                else:
                    optimizer.step()
                optimizer.zero_grad(set_to_none=True)

        batch_size = targets.size(0)
        total_loss += loss.item() * batch_size
        total_correct += (logits.argmax(dim=1) == targets).sum().item()
        total_seen += batch_size
        progress.set_postfix(loss=total_loss / total_seen, acc=total_correct / total_seen)

    return total_loss / total_seen, total_correct / total_seen


@torch.no_grad()
def predict_loader(
    model: nn.Module,
    loader: torch.utils.data.DataLoader,
    device: torch.device,
    amp: bool,
) -> np.ndarray:
    model.eval()
    probs = []
    for images in tqdm(loader, desc="predict", leave=False):
        images = images.to(device, non_blocking=True)
        with torch.amp.autocast("cuda", enabled=amp and device.type == "cuda"):
            logits = model(images)
            prob = torch.softmax(logits, dim=1)
        probs.append(prob.cpu().numpy())
    return np.concatenate(probs, axis=0)


def save_checkpoint(
    path: Path,
    model: nn.Module,
    model_name: str,
    fold: int,
    data_config: dict[str, object],
    val_acc: float,
) -> None:
    torch.save(
        {
            "model_name": model_name,
            "fold": fold,
            "image_size": int(data_config["input_size"][-1]),
            "data_config": data_config,
            "num_classes": NUM_CLASSES,
            "class_names": CLASS_NAMES,
            "val_acc": val_acc,
            "model_state": model.state_dict(),
        },
        path,
    )


def train_stage(
    model: nn.Module,
    train_loader,
    val_loader,
    criterion,
    device,
    args,
    fold_dir: Path,
    stage_name: str,
    epochs: int,
    lr: float,
    best_acc: float,
    fold: int,
) -> float:
    optimizer = AdamW(trainable_parameters(model), lr=lr, weight_decay=args.weight_decay)
    scheduler = CosineAnnealingLR(optimizer, T_max=max(1, epochs), eta_min=lr * 0.03)
    scaler = torch.amp.GradScaler("cuda", enabled=args.amp and device.type == "cuda")

    stage_best_acc = -math.inf
    wait = 0
    for epoch in range(1, epochs + 1):
        train_loss, train_acc = run_epoch(
            model,
            train_loader,
            criterion,
            optimizer,
            device,
            scaler,
            args.amp,
            desc=f"{stage_name} train {epoch}/{epochs}",
            grad_accum_steps=args.grad_accum_steps,
            clip_grad_norm=args.clip_grad_norm,
            channels_last=args.channels_last and device.type == "cuda",
        )
        val_loss, val_acc = run_epoch(
            model,
            val_loader,
            criterion,
            optimizer=None,
            device=device,
            scaler=None,
            amp=args.amp,
            desc=f"{stage_name} val {epoch}/{epochs}",
            channels_last=args.channels_last and device.type == "cuda",
        )
        scheduler.step()

        row = {
            "stage": stage_name,
            "epoch": epoch,
            "train_loss": train_loss,
            "train_acc": train_acc,
            "val_loss": val_loss,
            "val_acc": val_acc,
            "lr": scheduler.get_last_lr()[0],
        }
        history_path = fold_dir / "history.csv"
        pd.DataFrame([row]).to_csv(
            history_path,
            mode="a",
            index=False,
            header=not history_path.exists(),
            encoding="utf-8",
        )

        print(
            f"{stage_name} epoch {epoch}/{epochs}: "
            f"train_acc={train_acc:.5f} val_acc={val_acc:.5f} val_loss={val_loss:.5f}"
        )

        if val_acc > stage_best_acc:
            stage_best_acc = val_acc
            wait = 0
        else:
            wait += 1

        if val_acc > best_acc:
            best_acc = val_acc
            save_checkpoint(fold_dir / "best.pt", model, args.model, fold, args.data_config, best_acc)
            print(f"Saved best checkpoint: val_acc={best_acc:.5f}")

        if wait >= args.patience:
            print(f"Early stopping in {stage_name}.")
            break

    return best_acc


def train_one_fold(args: argparse.Namespace, df: pd.DataFrame, fold: int) -> None:
    set_seed(args.seed + fold)
    configure_torch_runtime(args)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    if device.type == "cuda":
        print(f"GPU: {torch.cuda.get_device_name(0)}")

    fold_dir = Path(args.output_dir) / args.model / f"fold_{fold}"
    fold_dir.mkdir(parents=True, exist_ok=True)
    eval_batch_size = args.eval_batch_size or args.batch_size

    train_df = df[df["fold"] != fold].reset_index(drop=True)
    val_df = df[df["fold"] == fold].reset_index(drop=True)

    model = build_torch_model(args.model, pretrained=args.pretrained).to(device)
    args.data_config = get_model_data_config(model, image_size=args.image_size or None)
    if args.channels_last and device.type == "cuda":
        model = model.to(memory_format=torch.channels_last)

    resolved_image_size = int(args.data_config["input_size"][-1])
    metadata = {
        "framework": "pytorch",
        "model": args.model,
        "fold": fold,
        "image_size": resolved_image_size,
        "requested_image_size": args.image_size,
        "batch_size": args.batch_size,
        "eval_batch_size": eval_batch_size,
        "grad_accum_steps": args.grad_accum_steps,
        "effective_batch_size": args.batch_size * args.grad_accum_steps,
        "train_size": len(train_df),
        "val_size": len(val_df),
        "class_names": CLASS_NAMES,
        "data_config": args.data_config,
    }
    (fold_dir / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    train_ds = ImageClassificationDataset(
        train_df,
        build_train_transform(
            args.data_config,
            random_erasing=args.random_erasing,
            auto_augment=args.auto_augment,
        ),
    )
    val_ds = ImageClassificationDataset(val_df, build_eval_transform(args.data_config))
    pred_val_ds = ImageClassificationDataset(val_df, build_eval_transform(args.data_config), label_col=None)
    train_loader = make_loader(
        train_ds,
        args.batch_size,
        shuffle=True,
        workers=args.workers,
        seed=args.seed + fold,
        drop_last=len(train_ds) >= args.batch_size,
        prefetch_factor=args.prefetch_factor,
    )
    val_loader = make_loader(
        val_ds,
        eval_batch_size,
        shuffle=False,
        workers=args.workers,
        seed=args.seed,
        prefetch_factor=args.prefetch_factor,
    )
    pred_val_loader = make_loader(
        pred_val_ds,
        eval_batch_size,
        shuffle=False,
        workers=args.workers,
        seed=args.seed,
        prefetch_factor=args.prefetch_factor,
    )

    criterion = nn.CrossEntropyLoss(label_smoothing=args.label_smoothing)
    best_acc = -math.inf

    print(
        f"Fold {fold}: image_size={resolved_image_size}, "
        f"batch_size={args.batch_size}, effective_batch_size={args.batch_size * args.grad_accum_steps}"
    )

    print(f"Fold {fold}: head training. Trainable params before freeze: {count_trainable(model):,}")
    freeze_backbone(model)
    print(f"Fold {fold}: trainable params after freeze: {count_trainable(model):,}")
    if args.torch_compile and hasattr(torch, "compile"):
        model = torch.compile(model)
    best_acc = train_stage(
        model,
        train_loader,
        val_loader,
        criterion,
        device,
        args,
        fold_dir,
        "head",
        args.head_epochs,
        args.head_lr,
        best_acc,
        fold,
    )

    checkpoint = torch.load(fold_dir / "best.pt", map_location=device)
    model.load_state_dict(checkpoint["model_state"])
    print(f"Fold {fold}: fine-tuning all parameters.")
    unfreeze_all(model)
    print(f"Fold {fold}: trainable params after unfreeze: {count_trainable(model):,}")
    best_acc = train_stage(
        model,
        train_loader,
        val_loader,
        criterion,
        device,
        args,
        fold_dir,
        "finetune",
        args.finetune_epochs,
        args.finetune_lr,
        best_acc,
        fold,
    )

    checkpoint = torch.load(fold_dir / "best.pt", map_location=device)
    model.load_state_dict(checkpoint["model_state"])
    probs = predict_loader(model, pred_val_loader, device=device, amp=args.amp)
    pred_ids = probs.argmax(axis=1)
    true_ids = val_df["label_id"].to_numpy()
    val_acc = accuracy_score(true_ids, pred_ids)

    out = val_df[["path", "label", "label_id"]].copy()
    out["pred_id"] = pred_ids
    out["pred_label"] = [CLASS_NAMES[i] for i in pred_ids]
    for idx in range(NUM_CLASSES):
        out[f"prob_{idx}"] = probs[:, idx]
    out.to_csv(fold_dir / "val_predictions.csv", index=False, encoding="utf-8")

    print(f"\nFold {fold} best validation accuracy: {val_acc:.5f}")
    print(classification_report(true_ids, pred_ids, target_names=CLASS_NAMES, digits=4))


def main() -> None:
    args = parse_args()
    df = pd.read_csv(args.splits_csv)
    for fold in args.folds:
        train_one_fold(args, df, fold)


if __name__ == "__main__":
    main()
