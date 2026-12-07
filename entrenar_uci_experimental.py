
from pathlib import Path
from datetime import datetime, timezone
import json
import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    brier_score_loss,
    confusion_matrix,
)

FEATURES = [
    "Admission grade",
    "Previous qualification (grade)",
    "Curricular units 1st sem (credited)",
    "Curricular units 1st sem (enrolled)",
    "Curricular units 1st sem (evaluations)",
    "Curricular units 1st sem (approved)",
    "Curricular units 1st sem (grade)",
    "Curricular units 1st sem (without evaluations)",
    "Tuition fees up to date",
    "Scholarship holder",
    "Debtor",
]


def train(csv_path, out_dir):
    csv_path = Path(csv_path)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    print("Cargando dataset UCI...")

    df = pd.read_csv(
        csv_path,
        sep=None,
        engine="python",
        encoding="utf-8-sig"
    )

    df.columns = [
        str(c).strip().lstrip("\ufeff")
        for c in df.columns
    ]

    target = df["Target"].astype(str).str.strip().str.casefold()
    mask = target.isin(["dropout", "graduate"])

    X = df.loc[mask, FEATURES].apply(
        pd.to_numeric, errors="coerce"
    )

    y = target.loc[mask].eq("dropout").astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("forest", RandomForestClassifier(
            n_estimators=300,
            random_state=42,
            class_weight="balanced",
            n_jobs=-1
        ))
    ])

    print("Entrenando Random Forest...")
    model.fit(X_train, y_train)

    probabilities = model.predict_proba(X_test)[:, 1]
    predictions = (probabilities >= 0.50).astype(int)

    f1 = float(f1_score(y_test, predictions))
    recall = float(recall_score(y_test, predictions))

    metrics = {
        "tipo": "experimento_uci_rf04_no_integrado",
        "fecha_utc": datetime.now(timezone.utc).isoformat(),
        "fuente": csv_path.name,
        "casos_totales": len(df),
        "casos_con_resultado": len(X),
        "excluidos_enrolled_u_otros": len(df) - len(X),
        "train_n": len(X_train),
        "test_n": len(X_test),
        "features": FEATURES,
        "umbral_clasificacion": 0.50,
        "accuracy": float(
            accuracy_score(y_test, predictions)
        ),
        "precision_dropout": float(
            precision_score(
                y_test, predictions, zero_division=0
            )
        ),
        "recall_dropout": recall,
        "f1_dropout": f1,
        "roc_auc": float(
            roc_auc_score(y_test, probabilities)
        ),
        "brier": float(
            brier_score_loss(y_test, probabilities)
        ),
        "confusion_matrix_0_1": confusion_matrix(
            y_test, predictions, labels=[0, 1]
        ).tolist(),
        "criterios_rnf03_preliminares": (
            f1 >= 0.80 and recall >= 0.85
        ),
        "nota": (
            "Validacion experimental UCI. "
            "No validado para estudiantes institucionales."
        )
    }

    joblib.dump(
        {
            "pipeline": model,
            "features": FEATURES,
            "class_positive": "Dropout"
        },
        out_dir / "experimento_uci_rf04.joblib"
    )

    (out_dir / "experimento_uci_rf04_metricas.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\n=== RESULTADOS DEL MODELO ===")
    print(f"Accuracy: {metrics['accuracy']:.4f}")
    print(f"Precision: {metrics['precision_dropout']:.4f}")
    print(f"Recall: {recall:.4f}")
    print(f"F1-Score: {f1:.4f}")
    print(f"ROC AUC: {metrics['roc_auc']:.4f}")
    print("RNF-03:", metrics["criterios_rnf03_preliminares"])

    return metrics
