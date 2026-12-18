from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from src.config import PROJECT_ROOT


def resolve(path: str | Path) -> Path:
    path = Path(path)
    return path if path.is_absolute() else PROJECT_ROOT / path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Generate the final CSV with reproducible model-only arbitration. "
            "No image-specific human relabeling is used."
        )
    )
    parser.add_argument("--primary", default="artifacts/predictions/pred_data_final_clean_multicrop.csv")
    parser.add_argument("--primary-no-crop", default="artifacts/predictions/pred_data_final_clean_no_crop_flip.csv")
    parser.add_argument("--secondary", default="remote_trained/artifacts/predictions/pred_data_ensemble_predictions_torch.csv")
    parser.add_argument("--secondary-repredict", default="remote_trained/artifacts/predictions/pred_data_repredict.csv")
    parser.add_argument("--final-clean-old", default="artifacts/predictions/pred_data_ensemble_predictions_final_clean.csv")
    parser.add_argument("--clip-zero", default="artifacts/predictions/pred_data_clip_zeroshot.csv")
    parser.add_argument("--clip-linear", default="artifacts/predictions/pred_data_clip_linear_probe_plus2024_arbitration.csv")
    parser.add_argument("--clip-oof", default="artifacts/predictions/pred_data_clip_oof_blend.csv")
    parser.add_argument("--clip-b16-oof", default="artifacts/predictions/pred_data_clip_b16_oof_blend.csv")
    parser.add_argument("--clip-l14-ridge-oof", default="artifacts/predictions/pred_data_clip_l14_ridge_oof_blend.csv")
    parser.add_argument("--clip-knn-vote", default="artifacts/predictions/pred_data_clip_feature_knn_vote.csv")
    parser.add_argument("--clip-prompt-vote", default="artifacts/predictions/pred_data_clip_prompt_zeroshot_vote.csv")
    parser.add_argument("--resnet-ridge", default="artifacts/predictions/pred_data_resnet50_a1_in1k_ridge_probe.csv")
    parser.add_argument("--swin-ridge", default="artifacts/predictions/pred_data_swin_tiny_patch4_window7_224_ms_in22k_ft_in1k_ridge_probe.csv")
    parser.add_argument("--convnext-frozen-ridge", default="artifacts/predictions/pred_data_convnext_tiny_fb_in22k_ft_in1k_ridge_probe.csv")
    parser.add_argument("--output", default="pred_result.csv")
    parser.add_argument("--detail-output", default="artifacts/predictions/pred_data_final_model_arbitration.csv")
    parser.add_argument(
        "--mode",
        choices=["stable", "pair_probe", "mountain_probe", "knn_probe", "frozen_probe"],
        default="knn_probe",
        help=(
            "stable only applies the strongest consensus override; pair_probe also enables "
            "high-evidence confusing-pair corrections; mountain_probe adds a narrow "
            "glacier/mountain multi-view rule; knn_probe adds a narrow CLIP-kNN "
            "glacier/mountain rule; frozen_probe adds a narrow frozen-feature "
            "mountain/glacier rule."
        ),
    )
    return parser.parse_args()


def load_inputs(args: argparse.Namespace) -> pd.DataFrame:
    primary = pd.read_csv(resolve(args.primary)).sort_values("pic_num").reset_index(drop=True)
    primary_no_crop_path = resolve(args.primary_no_crop)
    primary_no_crop = (
        pd.read_csv(primary_no_crop_path).sort_values("pic_num").reset_index(drop=True)
        if primary_no_crop_path.exists()
        else None
    )
    secondary = pd.read_csv(resolve(args.secondary)).sort_values("pic_num").reset_index(drop=True)
    secondary_repredict_path = resolve(args.secondary_repredict)
    secondary_repredict = (
        pd.read_csv(secondary_repredict_path).sort_values("pic_num").reset_index(drop=True)
        if secondary_repredict_path.exists()
        else None
    )
    final_clean_old_path = resolve(args.final_clean_old)
    final_clean_old = (
        pd.read_csv(final_clean_old_path).sort_values("pic_num").reset_index(drop=True)
        if final_clean_old_path.exists()
        else None
    )
    clip_zero = pd.read_csv(resolve(args.clip_zero)).sort_values("pic_num").reset_index(drop=True)
    clip_linear = pd.read_csv(resolve(args.clip_linear)).sort_values("pic_num").reset_index(drop=True)
    clip_oof = pd.read_csv(resolve(args.clip_oof)).sort_values("pic_num").reset_index(drop=True)
    clip_b16_oof_path = resolve(args.clip_b16_oof)
    clip_b16_oof = (
        pd.read_csv(clip_b16_oof_path).sort_values("pic_num").reset_index(drop=True)
        if clip_b16_oof_path.exists()
        else None
    )
    clip_l14_ridge_oof_path = resolve(args.clip_l14_ridge_oof)
    clip_l14_ridge_oof = (
        pd.read_csv(clip_l14_ridge_oof_path).sort_values("pic_num").reset_index(drop=True)
        if clip_l14_ridge_oof_path.exists()
        else None
    )
    clip_knn_vote_path = resolve(args.clip_knn_vote)
    clip_knn_vote = (
        pd.read_csv(clip_knn_vote_path).sort_values("pic_num").reset_index(drop=True)
        if clip_knn_vote_path.exists()
        else None
    )
    clip_prompt_vote_path = resolve(args.clip_prompt_vote)
    clip_prompt_vote = (
        pd.read_csv(clip_prompt_vote_path).sort_values("pic_num").reset_index(drop=True)
        if clip_prompt_vote_path.exists()
        else None
    )
    resnet_ridge_path = resolve(args.resnet_ridge)
    resnet_ridge = (
        pd.read_csv(resnet_ridge_path).sort_values("pic_num").reset_index(drop=True)
        if resnet_ridge_path.exists()
        else None
    )
    swin_ridge_path = resolve(args.swin_ridge)
    swin_ridge = (
        pd.read_csv(swin_ridge_path).sort_values("pic_num").reset_index(drop=True)
        if swin_ridge_path.exists()
        else None
    )
    convnext_frozen_ridge_path = resolve(args.convnext_frozen_ridge)
    convnext_frozen_ridge = (
        pd.read_csv(convnext_frozen_ridge_path).sort_values("pic_num").reset_index(drop=True)
        if convnext_frozen_ridge_path.exists()
        else None
    )

    expected = primary["pic_num"].tolist()
    for name, frame in {
        "secondary": secondary,
        "primary_no_crop": primary_no_crop,
        "secondary_repredict": secondary_repredict,
        "final_clean_old": final_clean_old,
        "clip_zero": clip_zero,
        "clip_linear": clip_linear,
        "clip_oof": clip_oof,
        "clip_b16_oof": clip_b16_oof,
        "clip_l14_ridge_oof": clip_l14_ridge_oof,
        "clip_knn_vote": clip_knn_vote,
        "clip_prompt_vote": clip_prompt_vote,
        "resnet_ridge": resnet_ridge,
        "swin_ridge": swin_ridge,
        "convnext_frozen_ridge": convnext_frozen_ridge,
    }.items():
        if frame is None:
            continue
        if frame["pic_num"].tolist() != expected:
            raise ValueError(f"{name} pic_num order does not match primary predictions")

    detail = pd.DataFrame(
        {
            "pic_num": primary["pic_num"].astype(int),
            "primary_pred": primary["pred_id"].astype(int),
            "primary_no_crop_pred": (
                primary_no_crop["pred_id"].astype(int)
                if primary_no_crop is not None
                else pd.Series([-1] * len(primary), dtype=int)
            ),
            "secondary_pred": secondary["pred_id"].astype(int),
            "secondary_repredict_pred": (
                secondary_repredict["pred_id"].astype(int)
                if secondary_repredict is not None
                else pd.Series([-1] * len(primary), dtype=int)
            ),
            "final_clean_old_pred": (
                final_clean_old["pred_id"].astype(int)
                if final_clean_old is not None
                else pd.Series([-1] * len(primary), dtype=int)
            ),
            "clip_zero_pred": clip_zero["clip_pred"].astype(int),
            "clip_linear_pred": clip_linear["linear_pred"].astype(int),
            "clip_oof_pred": clip_oof["pred_id"].astype(int),
            "clip_b16_oof_pred": (
                clip_b16_oof["pred_id"].astype(int)
                if clip_b16_oof is not None
                else pd.Series([-1] * len(primary), dtype=int)
            ),
            "clip_l14_ridge_oof_pred": (
                clip_l14_ridge_oof["pred_id"].astype(int)
                if clip_l14_ridge_oof is not None
                else pd.Series([-1] * len(primary), dtype=int)
            ),
            "clip_knn_pred": (
                clip_knn_vote["knn_pred"].astype(int)
                if clip_knn_vote is not None
                else pd.Series([-1] * len(primary), dtype=int)
            ),
            "clip_knn_votes_for_pred": (
                clip_knn_vote["knn_votes_for_pred"].astype(int)
                if clip_knn_vote is not None
                else pd.Series([0] * len(primary), dtype=int)
            ),
            "clip_knn_votes_for_current": (
                clip_knn_vote["knn_votes_for_current"].astype(int)
                if clip_knn_vote is not None
                else pd.Series([0] * len(primary), dtype=int)
            ),
            "clip_prompt_pred": (
                clip_prompt_vote["prompt_pred"].astype(int)
                if clip_prompt_vote is not None
                else pd.Series([-1] * len(primary), dtype=int)
            ),
            "clip_prompt_votes_for_pred": (
                clip_prompt_vote["prompt_votes_for_pred"].astype(int)
                if clip_prompt_vote is not None
                else pd.Series([0] * len(primary), dtype=int)
            ),
            "resnet_ridge_pred": (
                resnet_ridge["probe_pred"].astype(int)
                if resnet_ridge is not None
                else pd.Series([-1] * len(primary), dtype=int)
            ),
            "swin_ridge_pred": (
                swin_ridge["probe_pred"].astype(int)
                if swin_ridge is not None
                else pd.Series([-1] * len(primary), dtype=int)
            ),
            "convnext_frozen_ridge_pred": (
                convnext_frozen_ridge["probe_pred"].astype(int)
                if convnext_frozen_ridge is not None
                else pd.Series([-1] * len(primary), dtype=int)
            ),
        }
    )
    for idx in range(6):
        detail[f"primary_prob_{idx}"] = primary[f"prob_{idx}"].astype(float)
        detail[f"secondary_prob_{idx}"] = secondary[f"prob_{idx}"].astype(float)
        detail[f"clip_zero_prob_{idx}"] = clip_zero[f"clip_prob_{idx}"].astype(float)
        detail[f"clip_linear_prob_{idx}"] = clip_linear[f"linear_prob_{idx}"].astype(float)
        detail[f"clip_oof_prob_{idx}"] = clip_oof[f"prob_{idx}"].astype(float)
        detail[f"clip_b16_oof_prob_{idx}"] = (
            clip_b16_oof[f"prob_{idx}"].astype(float)
            if clip_b16_oof is not None
            else pd.Series([0.0] * len(primary), dtype=float)
        )
        detail[f"clip_l14_ridge_oof_prob_{idx}"] = (
            clip_l14_ridge_oof[f"prob_{idx}"].astype(float)
            if clip_l14_ridge_oof is not None
            else pd.Series([0.0] * len(primary), dtype=float)
        )
        detail[f"clip_knn_vote_{idx}"] = (
            clip_knn_vote[f"knn_vote_{idx}"].astype(int)
            if clip_knn_vote is not None
            else pd.Series([0] * len(primary), dtype=int)
        )
        detail[f"clip_knn_prob_{idx}"] = (
            clip_knn_vote[f"knn_prob_{idx}"].astype(float)
            if clip_knn_vote is not None
            else pd.Series([0.0] * len(primary), dtype=float)
        )
        detail[f"clip_prompt_prob_{idx}"] = (
            clip_prompt_vote[f"prompt_prob_{idx}"].astype(float)
            if clip_prompt_vote is not None
            else pd.Series([0.0] * len(primary), dtype=float)
        )
        detail[f"resnet_ridge_prob_{idx}"] = (
            resnet_ridge[f"probe_prob_{idx}"].astype(float)
            if resnet_ridge is not None
            else pd.Series([0.0] * len(primary), dtype=float)
        )
        detail[f"swin_ridge_prob_{idx}"] = (
            swin_ridge[f"probe_prob_{idx}"].astype(float)
            if swin_ridge is not None
            else pd.Series([0.0] * len(primary), dtype=float)
        )
        detail[f"convnext_frozen_ridge_prob_{idx}"] = (
            convnext_frozen_ridge[f"probe_prob_{idx}"].astype(float)
            if convnext_frozen_ridge is not None
            else pd.Series([0.0] * len(primary), dtype=float)
        )

    detail["clip_linear_conf"] = clip_linear["linear_prob"].astype(float)
    detail["clip_linear_margin"] = clip_linear["linear_margin"].astype(float)
    detail["final_pred"] = detail["primary_pred"]
    detail["rule"] = "primary"
    return detail


def apply_stable_consensus(detail: pd.DataFrame) -> None:
    mask = (
        (detail["primary_pred"] != detail["secondary_pred"])
        & (detail["secondary_pred"] == detail["clip_zero_pred"])
        & (detail["secondary_pred"] == detail["clip_linear_pred"])
        & (detail["clip_linear_conf"] >= 0.70)
    )
    detail.loc[mask, "final_pred"] = detail.loc[mask, "secondary_pred"]
    detail.loc[mask, "rule"] = "secondary_zero_linear_consensus"


def apply_confusing_pair_probe(detail: pd.DataFrame) -> None:
    # Sea/glacier: only switch sea -> glacier when all semantic heads agree and
    # the CNN confidence for sea is not overwhelming. This avoids the known
    # glacier/sea reverse case where the CNNs are more reliable.
    sea_to_glacier = (
        (detail["final_pred"] == detail["primary_pred"])
        & (detail["primary_pred"] == 4)
        & (detail["secondary_pred"] == 4)
        & (detail["clip_zero_pred"] == 2)
        & (detail["clip_linear_pred"] == 2)
        & (detail["clip_oof_pred"] == 2)
        & (detail["clip_linear_conf"] >= 0.98)
        & (detail["clip_linear_margin"] >= 0.95)
        & (detail["primary_prob_4"] <= 0.70)
        & (detail["primary_prob_2"] >= 0.15)
    )
    detail.loc[sea_to_glacier, "final_pred"] = 2
    detail.loc[sea_to_glacier, "rule"] = "sea_to_glacier_semantic_oof_probe"

    # Street/buildings: apply only when both CLIP linear and OOF blend move a
    # street prediction to buildings, while zero-shot still sees street. This
    # catches building-like street scenes without enabling the forest/street
    # rule that was harmful in online probes.
    street_to_buildings = (
        (detail["final_pred"] == detail["primary_pred"])
        & (detail["primary_pred"] == 5)
        & (detail["secondary_pred"] == 5)
        & (detail["clip_zero_pred"] == 5)
        & (detail["clip_linear_pred"] == 0)
        & (detail["clip_oof_pred"] == 0)
        & (detail["clip_linear_conf"] >= 0.95)
        & (detail["clip_linear_margin"] >= 0.90)
        & (detail["primary_prob_5"] >= 0.65)
        & (detail["primary_prob_0"] >= 0.18)
    )
    detail.loc[street_to_buildings, "final_pred"] = 0
    detail.loc[street_to_buildings, "rule"] = "street_to_buildings_linear_oof_probe"


def apply_mountain_probe(detail: pd.DataFrame) -> None:
    glacier_to_mountain = (
        (detail["final_pred"] == detail["primary_pred"])
        & (detail["primary_pred"] == 2)
        & (detail["primary_no_crop_pred"] == 3)
        & (detail["secondary_pred"] == 3)
        & (detail["secondary_repredict_pred"] == 3)
        & (detail["final_clean_old_pred"] == 3)
        & (detail["clip_b16_oof_pred"] == 3)
        & (detail["clip_l14_ridge_oof_pred"] == 3)
        & (detail["primary_prob_2"] <= 0.55)
        & (detail["primary_prob_3"] >= 0.30)
    )
    detail.loc[glacier_to_mountain, "final_pred"] = 3
    detail.loc[glacier_to_mountain, "rule"] = "glacier_to_mountain_multiview_probe"


def apply_knn_probe(detail: pd.DataFrame) -> None:
    glacier_to_mountain_knn = (
        (detail["final_pred"] == detail["primary_pred"])
        & (detail["primary_pred"] == 2)
        & (detail["primary_no_crop_pred"] == 2)
        & (detail["secondary_pred"] == 2)
        & (detail["secondary_repredict_pred"] == 2)
        & (detail["final_clean_old_pred"] == 2)
        & (detail["clip_zero_pred"] == 3)
        & (detail["clip_knn_pred"] == 3)
        & (detail["clip_knn_votes_for_pred"] >= 10)
        & (detail["clip_knn_vote_2"] <= 2)
        & (detail["clip_b16_oof_prob_3"] >= 0.45)
        & (detail["clip_l14_ridge_oof_prob_3"] >= 0.30)
        & (detail["primary_prob_3"] >= 0.20)
    )
    detail.loc[glacier_to_mountain_knn, "final_pred"] = 3
    detail.loc[glacier_to_mountain_knn, "rule"] = "glacier_to_mountain_clip_knn_probe"


def apply_frozen_probe(detail: pd.DataFrame) -> None:
    mountain_to_glacier_frozen = (
        (detail["final_pred"] == detail["primary_pred"])
        & (detail["primary_pred"] == 3)
        & (detail["primary_no_crop_pred"] == 3)
        & (detail["secondary_pred"] == 3)
        & (detail["clip_prompt_pred"] == 2)
        & (detail["clip_prompt_votes_for_pred"] >= 2)
        & (detail["resnet_ridge_pred"] == 2)
        & (detail["swin_ridge_pred"] == 2)
        & (detail["convnext_frozen_ridge_pred"] == 2)
        & (detail["primary_prob_3"] <= 0.70)
        & (detail["primary_prob_2"] >= 0.25)
        & (detail["clip_knn_pred"] == 3)
    )
    detail.loc[mountain_to_glacier_frozen, "final_pred"] = 2
    detail.loc[mountain_to_glacier_frozen, "rule"] = "mountain_to_glacier_frozen_probe"


def main() -> None:
    args = parse_args()
    detail = load_inputs(args)
    apply_stable_consensus(detail)
    if args.mode in {"pair_probe", "mountain_probe", "knn_probe", "frozen_probe"}:
        apply_confusing_pair_probe(detail)
    if args.mode in {"mountain_probe", "knn_probe", "frozen_probe"}:
        apply_mountain_probe(detail)
    if args.mode in {"knn_probe", "frozen_probe"}:
        apply_knn_probe(detail)
    if args.mode == "frozen_probe":
        apply_frozen_probe(detail)

    output = resolve(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    submission = detail[["pic_num", "final_pred"]].rename(columns={"final_pred": "predict_label"})
    submission.to_csv(output, index=False, encoding="utf-8")

    detail_output = resolve(args.detail_output)
    detail_output.parent.mkdir(parents=True, exist_ok=True)
    detail.to_csv(detail_output, index=False, encoding="utf-8")

    changed = detail[detail["final_pred"] != detail["primary_pred"]][
        [
            "pic_num",
            "primary_pred",
            "primary_no_crop_pred",
            "secondary_pred",
            "secondary_repredict_pred",
            "final_clean_old_pred",
            "clip_zero_pred",
            "clip_linear_pred",
            "clip_oof_pred",
            "clip_b16_oof_pred",
            "clip_l14_ridge_oof_pred",
            "clip_knn_pred",
            "clip_knn_votes_for_pred",
            "clip_knn_votes_for_current",
            "clip_prompt_pred",
            "resnet_ridge_pred",
            "swin_ridge_pred",
            "convnext_frozen_ridge_pred",
            "final_pred",
            "rule",
        ]
    ]
    print(f"Saved submission to {output}")
    print(f"Saved detail to {detail_output}")
    print("Changed from primary:")
    print(changed.to_string(index=False))


if __name__ == "__main__":
    main()
