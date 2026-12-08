"""Build the app's kNN snapshot (models/trained/knn_v3_3.npz) and the conformal calibration file.

Uses V3's fixed split, the same training tasks as the shipped Ridge snapshot:
    k            chosen on the validation split by quality MAE (grid as in prediction_compare.py)
    OOD cut-off  the 1st percentile of validation prompts' nearest-neighbour similarity, so about 1 in 100
                 genuine benchmark prompts would be called out of distribution
Conformal residuals for both predictors come from the calibration half of the validation split (seed 17,
as in V3); the app turns them into margins for any α with src/ml/conformal.margin.
Writes models/trained/knn_v3_3.npz, models/trained/conformal_v3_3.npz and experiments/v3_3/knn_snapshot.json.
"""
import json

import numpy as np
import pandas as pd

from common import OUT, ROOT, embeddings, load_data
from prediction_compare import K_GRID, knn_predictions
from src.ml import embedding
from src.ml.knn import SNAPSHOT, KnnPredictor, save_snapshot
from src.ml.prediction import PromptPredictor

CONFORMAL = ROOT / "models/trained/conformal_v3_3.npz"
SAMPLES = ROOT / "tests/fixtures/shared_samples.csv"


def main():
    tasks, prompts, (train, val, test), quality, costs = load_data()
    vectors = embeddings(prompts.tolist())
    position = pd.Series(np.arange(len(prompts)), index=prompts.index)
    others = {"validation": val, "test": test}
    out, k, scores, nearest = knn_predictions(vectors, position, train, others, quality, costs)
    threshold = float(np.percentile(nearest["validation"], 1))
    save_snapshot(SNAPSHOT, vectors[position[train]], quality.loc[train].to_numpy(), costs.loc[train].to_numpy(),
                  quality.columns.tolist(), k, threshold, embedding_model=embedding.MODEL_NAME,
                  train_tasks=len(train))
    predictor = KnnPredictor()
    # Calibration residuals for conformal bounds, for both predictors.
    order = np.random.default_rng(17).permutation(val)
    calibration = pd.Index(order[:len(order) // 2])
    ridge_q, ridge_c = PromptPredictor().predict(prompts.loc[calibration].tolist())[1:]
    knn_q, knn_c, _ = predictor.predict_embeddings(vectors[position[calibration]])
    truth_q, truth_c = quality.loc[calibration].to_numpy(), costs.loc[calibration].to_numpy()
    np.savez_compressed(CONFORMAL, models=quality.columns.to_numpy(dtype=str),
                        ridge_cost=(truth_c - ridge_c).astype(np.float32),
                        ridge_quality=(ridge_q - truth_q).astype(np.float32),
                        knn_cost=(truth_c - knn_c).astype(np.float32),
                        knn_quality=(knn_q - truth_q).astype(np.float32))
    samples = pd.read_csv(SAMPLES).text.tolist()
    sample_similarity = predictor.predict_embeddings(embedding.encode(samples))[2]
    flagged_test = float((nearest["test"] < threshold).mean())
    report = dict(embedding_model=embedding.MODEL_NAME, train_tasks=len(train), k=k,
                  validation_quality_mae_by_k={str(key): round(float(v), 4) for key, v in scores.items()},
                  ood_threshold=round(threshold, 4), test_share_below_threshold=round(flagged_test, 4),
                  calibration_tasks=len(calibration),
                  shared_sample_similarity=[dict(text=text, nearest_similarity=round(float(s), 4),
                                                 out_of_distribution=bool(s < threshold))
                                            for text, s in zip(samples, sample_similarity)])
    (OUT / "knn_snapshot.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "shared_sample_similarity"}, indent=2))
    print(sum(row["out_of_distribution"] for row in report["shared_sample_similarity"]), "of", len(samples),
          "shared samples below the cut-off")


if __name__ == "__main__":
    main()
