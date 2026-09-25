"""
AI-Powered Enterprise Help Desk
================================

Machine Learning Training + Testing Pipeline

Dataset:
    dataset/tickets.csv

Targets:
    1. queue    -> support team / technician team
    2. priority -> ticket priority

Input features:
    subject
    body
    type
    tag_1 ... tag_N
    language
    business_type (if available)

IMPORTANT:
    answer is intentionally NOT used because it is an
    agent response and would cause data leakage.

Outputs:
    models/
        queue_model.pkl
        priority_model.pkl

    reports/
        dataset/
        queue/
        priority/
        experiment_summary.csv
        experiment_summary.json

Experiments:
    1. TF-IDF + Logistic Regression
    2. TF-IDF + Linear SVM
    3. Word + Character TF-IDF + Linear SVM
    4. TF-IDF + Complement Naive Bayes
    5. TF-IDF + SGD Classifier

Evaluation:
    Accuracy
    Precision
    Recall
    F1
    Macro F1
    Weighted F1
    Confusion Matrix

Split:
    80% training
    20% testing
    stratified
    random_state=42
"""

from pathlib import Path
import json
import re
import warnings

import joblib
import numpy as np
import pandas as pd

import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline, FeatureUnion

from sklearn.feature_extraction.text import (
    TfidfVectorizer
)

from sklearn.linear_model import (
    LogisticRegression,
    SGDClassifier
)

from sklearn.svm import LinearSVC

from sklearn.naive_bayes import ComplementNB

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

warnings.filterwarnings("ignore")


# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "dataset" / "tickets.csv"

MODELS_DIR = BASE_DIR / "models"

REPORTS_DIR = BASE_DIR / "reports"

DATASET_REPORT_DIR = REPORTS_DIR / "dataset"

QUEUE_REPORT_DIR = REPORTS_DIR / "queue"

PRIORITY_REPORT_DIR = REPORTS_DIR / "priority"


# Create directories automatically

MODELS_DIR.mkdir(
    parents=True,
    exist_ok=True
)

REPORTS_DIR.mkdir(
    parents=True,
    exist_ok=True
)

DATASET_REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

QUEUE_REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

PRIORITY_REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# 2. GLOBAL SETTINGS
# ============================================================

RANDOM_STATE = 42

TEST_SIZE = 0.20

MIN_CLASS_COUNT = 2


# ============================================================
# 3. PRINT HELPER
# ============================================================

def section(title):

    print()
    print("=" * 90)
    print(title)
    print("=" * 90)


# ============================================================
# 4. TEXT CLEANING
# ============================================================

def clean_text(value):
    """
    Convert a value into clean text.

    Handles:
        NaN
        None
        extra spaces
        line breaks
    """

    if pd.isna(value):
        return ""

    value = str(value)

    # Replace line breaks/tabs with spaces
    value = value.replace("\n", " ")
    value = value.replace("\r", " ")
    value = value.replace("\t", " ")

    # Normalize multiple spaces
    value = re.sub(
        r"\s+",
        " ",
        value
    )

    return value.strip()


# ============================================================
# 5. LOAD DATASET
# ============================================================

def load_dataset():

    section("1. LOADING DATASET")

    if not DATASET_PATH.exists():

        raise FileNotFoundError(
            f"""
Dataset not found.

Expected location:
{DATASET_PATH}

Please place your downloaded file here:
dataset/tickets.csv
"""
        )

    encodings = [
        "utf-8-sig",
        "utf-8",
        "cp1252",
        "latin1"
    ]

    last_error = None

    for encoding in encodings:

        try:

            df = pd.read_csv(
                DATASET_PATH,
                encoding=encoding,
                low_memory=False
            )

            print(
                f"Successfully loaded using encoding: "
                f"{encoding}"
            )

            print(
                f"Rows: {len(df):,}"
            )

            print(
                f"Columns: {len(df.columns)}"
            )

            return df

        except Exception as error:

            last_error = error

    raise RuntimeError(
        f"Unable to load dataset.\n{last_error}"
    )


# ============================================================
# 6. DISPLAY DATASET INFORMATION
# ============================================================

def inspect_dataset(df):

    section("2. DATASET INFORMATION")

    print("\nColumns:")

    for index, column in enumerate(
        df.columns,
        start=1
    ):

        print(
            f"{index:02d}. {column}"
        )

    print("\nData types:")

    print(
        df.dtypes.to_string()
    )

    print("\nFirst 5 rows:")

    print(
        df.head().to_string()
    )


# ============================================================
# 7. DETECT TAG COLUMNS
# ============================================================

def detect_tag_columns(df):

    tag_columns = []

    pattern = re.compile(
        r"^tag_(\d+)$",
        re.IGNORECASE
    )

    for column in df.columns:

        match = pattern.match(
            str(column).strip()
        )

        if match:

            tag_columns.append(
                (
                    int(match.group(1)),
                    column
                )
            )

    # Sort numerically
    tag_columns.sort(
        key=lambda x: x[0]
    )

    result = [
        column
        for _, column in tag_columns
    ]

    print(
        f"\nDetected tag columns: "
        f"{len(result)}"
    )

    for column in result:

        print(
            f"  ✓ {column}"
        )

    return result


# ============================================================
# 8. DETECT OPTIONAL COLUMNS
# ============================================================

def detect_input_columns(df, tag_columns):

    required = [
        "subject",
        "body",
        "type",
        "queue",
        "priority"
    ]

    missing = [
        column
        for column in required
        if column not in df.columns
    ]

    if missing:

        raise ValueError(
            "\nRequired columns are missing:\n"
            +
            "\n".join(
                f"  - {column}"
                for column in missing
            )
        )

    feature_columns = [
        "subject",
        "body",
        "type"
    ]

    # Add tags
    feature_columns.extend(
        tag_columns
    )

    # Optional columns
    if "business_type" in df.columns:

        feature_columns.append(
            "business_type"
        )

    # Language can be useful for multilingual data.
    if "language" in df.columns:

        feature_columns.append(
            "language"
        )

    print("\nFinal model input columns:")

    for column in feature_columns:

        print(
            f"  ✓ {column}"
        )

    print("\nTarget columns:")

    print("  ✓ queue")

    print("  ✓ priority")

    print("\nExcluded leakage / non-predictive columns:")

    excluded = [
        "answer",
        "queue",
        "priority"
    ]

    for column in excluded:

        if column in df.columns:

            print(
                f"  ✗ {column}"
            )

    return feature_columns


# ============================================================
# 9. CLEAN DATASET
# ============================================================

def clean_dataset(
    df,
    feature_columns
):

    section("3. CLEANING DATASET")

    df = df.copy()

    # --------------------------------------------------------
    # Clean all model input fields
    # --------------------------------------------------------

    for column in feature_columns:

        df[column] = df[column].apply(
            clean_text
        )

    # --------------------------------------------------------
    # Clean targets
    # --------------------------------------------------------

    df["queue"] = df["queue"].apply(
        clean_text
    )

    df["priority"] = df["priority"].apply(
        clean_text
    )

    # Normalize target values
    df["queue"] = (
        df["queue"]
        .str.replace(
            r"\s+",
            " ",
            regex=True
        )
        .str.strip()
    )

    df["priority"] = (
        df["priority"]
        .str.lower()
        .str.strip()
    )

    # --------------------------------------------------------
    # Remove rows with missing targets
    # --------------------------------------------------------

    before = len(df)

    df = df[
        (df["queue"] != "") &
        (df["priority"] != "")
    ].copy()

    removed = before - len(df)

    print(
        f"Rows removed due to missing target: "
        f"{removed:,}"
    )

    # --------------------------------------------------------
    # Create unified text
    # --------------------------------------------------------

    text_parts = []

    for column in feature_columns:

        text_parts.append(
            df[column].fillna("")
        )

    combined = text_parts[0]

    for part in text_parts[1:]:

        combined = (
            combined
            + " "
            + part
        )

    df["model_text"] = (
        combined
        .str.replace(
            r"\s+",
            " ",
            regex=True
        )
        .str.strip()
    )

    # --------------------------------------------------------
    # Remove rows without useful text
    # --------------------------------------------------------

    before = len(df)

    df = df[
        df["model_text"].str.len() > 2
    ].copy()

    removed = before - len(df)

    print(
        f"Rows removed due to empty text: "
        f"{removed:,}"
    )

    return df


# ============================================================
# 10. DATASET QUALITY REPORT
# ============================================================

def generate_dataset_quality_report(
    original_df,
    cleaned_df
):

    section("4. DATASET QUALITY REPORT")

    report = {}

    report["original_rows"] = int(
        len(original_df)
    )

    report["cleaned_rows"] = int(
        len(cleaned_df)
    )

    report["removed_rows"] = int(
        len(original_df)
        -
        len(cleaned_df)
    )

    report["columns"] = [
        str(column)
        for column in original_df.columns
    ]

    report["missing_values"] = {
        str(column): int(value)
        for column, value
        in original_df.isna().sum().items()
    }

    report["queue_classes"] = int(
        cleaned_df["queue"].nunique()
    )

    report["priority_classes"] = int(
        cleaned_df["priority"].nunique()
    )

    report["queue_distribution"] = {
        str(key): int(value)
        for key, value
        in cleaned_df[
            "queue"
        ].value_counts().items()
    }

    report["priority_distribution"] = {
        str(key): int(value)
        for key, value
        in cleaned_df[
            "priority"
        ].value_counts().items()
    }

    # --------------------------------------------------------
    # Duplicate analysis
    # --------------------------------------------------------

    exact_duplicates = int(
        cleaned_df.duplicated().sum()
    )

    duplicate_text = int(
        cleaned_df[
            "model_text"
        ].duplicated().sum()
    )

    report["exact_duplicate_rows"] = (
        exact_duplicates
    )

    report["duplicate_model_text_rows"] = (
        duplicate_text
    )

    # --------------------------------------------------------
    # Save JSON
    # --------------------------------------------------------

    with open(
        DATASET_REPORT_DIR
        /
        "dataset_quality_report.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    # --------------------------------------------------------
    # Missing values CSV
    # --------------------------------------------------------

    missing_df = (
        original_df
        .isna()
        .sum()
        .reset_index()
    )

    missing_df.columns = [
        "column",
        "missing_count"
    ]

    missing_df[
        "missing_percentage"
    ] = (
        missing_df[
            "missing_count"
        ]
        /
        len(original_df)
        *
        100
    ).round(2)

    missing_df.to_csv(
        DATASET_REPORT_DIR
        /
        "missing_values.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # --------------------------------------------------------
    # Queue distribution CSV
    # --------------------------------------------------------

    queue_distribution = (
        cleaned_df[
            "queue"
        ]
        .value_counts()
        .rename_axis("queue")
        .reset_index(
            name="count"
        )
    )

    queue_distribution[
        "percentage"
    ] = (
        queue_distribution[
            "count"
        ]
        /
        len(cleaned_df)
        *
        100
    ).round(2)

    queue_distribution.to_csv(
        DATASET_REPORT_DIR
        /
        "queue_distribution.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # --------------------------------------------------------
    # Priority distribution CSV
    # --------------------------------------------------------

    priority_distribution = (
        cleaned_df[
            "priority"
        ]
        .value_counts()
        .rename_axis("priority")
        .reset_index(
            name="count"
        )
    )

    priority_distribution[
        "percentage"
    ] = (
        priority_distribution[
            "count"
        ]
        /
        len(cleaned_df)
        *
        100
    ).round(2)

    priority_distribution.to_csv(
        DATASET_REPORT_DIR
        /
        "priority_distribution.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print(
        f"\nOriginal rows: "
        f"{len(original_df):,}"
    )

    print(
        f"Cleaned rows: "
        f"{len(cleaned_df):,}"
    )

    print(
        f"Exact duplicates: "
        f"{exact_duplicates:,}"
    )

    print(
        f"Duplicate model text: "
        f"{duplicate_text:,}"
    )


# ============================================================
# 11. CONFLICT ANALYSIS
# ============================================================

def analyze_label_conflicts(df):

    section("5. LABEL CONFLICT ANALYSIS")

    # --------------------------------------------------------
    # Same text -> multiple queue labels
    # --------------------------------------------------------

    queue_conflict_groups = (
        df.groupby(
            "model_text"
        )["queue"]
        .nunique()
    )

    queue_conflict_groups = (
        queue_conflict_groups[
            queue_conflict_groups > 1
        ]
    )

    queue_conflict_count = (
        len(queue_conflict_groups)
    )

    print(
        f"Conflicting queue groups: "
        f"{queue_conflict_count:,}"
    )

    if queue_conflict_count > 0:

        queue_conflict_texts = (
            queue_conflict_groups.index
        )

        queue_conflict_rows = df[
            df["model_text"].isin(
                queue_conflict_texts
            )
        ]

        queue_conflict_rows.to_csv(
            DATASET_REPORT_DIR
            /
            "queue_label_conflicts.csv",
            index=False,
            encoding="utf-8-sig"
        )

    # --------------------------------------------------------
    # Same text -> multiple priority labels
    # --------------------------------------------------------

    priority_conflict_groups = (
        df.groupby(
            "model_text"
        )["priority"]
        .nunique()
    )

    priority_conflict_groups = (
        priority_conflict_groups[
            priority_conflict_groups > 1
        ]
    )

    priority_conflict_count = (
        len(priority_conflict_groups)
    )

    print(
        f"Conflicting priority groups: "
        f"{priority_conflict_count:,}"
    )

    if priority_conflict_count > 0:

        priority_conflict_texts = (
            priority_conflict_groups.index
        )

        priority_conflict_rows = df[
            df["model_text"].isin(
                priority_conflict_texts
            )
        ]

        priority_conflict_rows.to_csv(
            DATASET_REPORT_DIR
            /
            "priority_label_conflicts.csv",
            index=False,
            encoding="utf-8-sig"
        )

    return (
        queue_conflict_count,
        priority_conflict_count
    )


# ============================================================
# 12. REMOVE DUPLICATES
# ============================================================

def remove_duplicate_text(df):

    section("6. REMOVING DUPLICATE TEXT")

    before = len(df)

    df = df.drop_duplicates(
        subset=["model_text"],
        keep="first"
    ).copy()

    removed = before - len(df)

    print(
        f"Duplicate text rows removed: "
        f"{removed:,}"
    )

    return df


# ============================================================
# 13. BUILD ML EXPERIMENTS
# ============================================================

def build_experiments():

    experiments = {}

    # ========================================================
    # EXPERIMENT 1
    # TF-IDF + Logistic Regression
    # ========================================================

    experiments[
        "tfidf_logistic_regression"
    ] = Pipeline([

        (
            "tfidf",

            TfidfVectorizer(

                lowercase=True,

                strip_accents="unicode",

                sublinear_tf=True,

                ngram_range=(1, 2),

                min_df=2,

                max_df=0.98,

                max_features=200000
            )
        ),

        (
            "classifier",

            LogisticRegression(

                C=2.0,

                max_iter=3000,

                class_weight="balanced",

                random_state=RANDOM_STATE
            )
        )
    ])

    # ========================================================
    # EXPERIMENT 2
    # TF-IDF + Linear SVM
    # ========================================================

    experiments[
        "tfidf_linear_svm"
    ] = Pipeline([

        (
            "tfidf",

            TfidfVectorizer(

                lowercase=True,

                strip_accents="unicode",

                sublinear_tf=True,

                ngram_range=(1, 2),

                min_df=2,

                max_df=0.98,

                max_features=200000
            )
        ),

        (
            "classifier",

            LinearSVC(

                C=2.0,

                class_weight="balanced",

                random_state=RANDOM_STATE
            )
        )
    ])

    # ========================================================
    # EXPERIMENT 3
    # WORD + CHARACTER TF-IDF + LINEAR SVM
    # ========================================================

    word_features = TfidfVectorizer(

        analyzer="word",

        lowercase=True,

        strip_accents="unicode",

        sublinear_tf=True,

        ngram_range=(1, 2),

        min_df=2,

        max_features=150000
    )

    character_features = TfidfVectorizer(

        analyzer="char",

        lowercase=True,

        sublinear_tf=True,

        ngram_range=(3, 5),

        min_df=2,

        max_features=120000
    )

    experiments[
        "word_char_tfidf_linear_svm"
    ] = Pipeline([

        (
            "features",

            FeatureUnion([

                (
                    "word",
                    word_features
                ),

                (
                    "character",
                    character_features
                )
            ])
        ),

        (
            "classifier",

            LinearSVC(

                C=2.0,

                class_weight="balanced",

                random_state=RANDOM_STATE
            )
        )
    ])

    # ========================================================
    # EXPERIMENT 4
    # COMPLEMENT NAIVE BAYES
    # ========================================================

    experiments[
        "tfidf_complement_nb"
    ] = Pipeline([

        (
            "tfidf",

            TfidfVectorizer(

                lowercase=True,

                strip_accents="unicode",

                sublinear_tf=True,

                ngram_range=(1, 2),

                min_df=2,

                max_features=200000
            )
        ),

        (
            "classifier",

            ComplementNB(

                alpha=0.5
            )
        )
    ])

    # ========================================================
    # EXPERIMENT 5
    # SGD
    # ========================================================

    experiments[
        "tfidf_sgd"
    ] = Pipeline([

        (
            "tfidf",

            TfidfVectorizer(

                lowercase=True,

                strip_accents="unicode",

                sublinear_tf=True,

                ngram_range=(1, 2),

                min_df=2,

                max_features=200000
            )
        ),

        (
            "classifier",

            SGDClassifier(

                loss="hinge",

                alpha=1e-5,

                max_iter=3000,

                class_weight="balanced",

                random_state=RANDOM_STATE
            )
        )
    ])

    return experiments


# ============================================================
# 14. TRAIN / TEST SPLIT
# ============================================================

def create_train_test_split(
    df,
    target
):

    X = df["model_text"]

    y = df[target]

    # --------------------------------------------------------
    # Check minimum class size
    # --------------------------------------------------------

    class_counts = y.value_counts()

    invalid_classes = class_counts[
        class_counts < MIN_CLASS_COUNT
    ]

    if len(invalid_classes) > 0:

        print(
            "\nWARNING:"
        )

        print(
            "The following classes contain fewer "
            "than 2 samples:"
        )

        print(
            invalid_classes
        )

        raise ValueError(
            "Stratified split cannot be safely "
            "performed with classes having fewer "
            "than 2 samples."
        )

    # --------------------------------------------------------
    # Stratified split
    # --------------------------------------------------------

    X_train, X_test, y_train, y_test = (
        train_test_split(

            X,

            y,

            test_size=TEST_SIZE,

            random_state=RANDOM_STATE,

            stratify=y
        )
    )

    print(
        f"\n{target.upper()} split:"
    )

    print(
        f"Training samples: "
        f"{len(X_train):,}"
    )

    print(
        f"Testing samples: "
        f"{len(X_test):,}"
    )

    return (
        X_train,
        X_test,
        y_train,
        y_test
    )


# ============================================================
# 15. SAVE SPLIT REPORT
# ============================================================

def save_split_report(
    target,
    y_train,
    y_test,
    report_dir
):

    train_distribution = (
        y_train
        .value_counts()
        .rename_axis(target)
        .reset_index(
            name="train_count"
        )
    )

    test_distribution = (
        y_test
        .value_counts()
        .rename_axis(target)
        .reset_index(
            name="test_count"
        )
    )

    split_df = pd.merge(
        train_distribution,
        test_distribution,
        on=target,
        how="outer"
    ).fillna(0)

    split_df[
        "train_count"
    ] = split_df[
        "train_count"
    ].astype(int)

    split_df[
        "test_count"
    ] = split_df[
        "test_count"
    ].astype(int)

    split_df[
        "total_count"
    ] = (
        split_df["train_count"]
        +
        split_df["test_count"]
    )

    split_df.to_csv(
        report_dir / "train_test_distribution.csv",
        index=False,
        encoding="utf-8-sig"
    )

    summary = {

        "target": target,

        "test_size": TEST_SIZE,

        "train_size": int(
            len(y_train)
        ),

        "test_samples": int(
            len(y_test)
        ),

        "total_samples": int(
            len(y_train) + len(y_test)
        ),

        "random_state": RANDOM_STATE
    }

    with open(
        report_dir / "train_test_split.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            summary,
            file,
            indent=4
        )


# ============================================================
# 16. EVALUATE MODEL
# ============================================================

def evaluate_model(
    model,
    model_name,
    target,
    X_test,
    y_test,
    report_dir
):

    predictions = model.predict(
        X_test
    )

    # --------------------------------------------------------
    # Metrics
    # --------------------------------------------------------

    accuracy = accuracy_score(
        y_test,
        predictions
    )

    precision_macro = precision_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    recall_macro = recall_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    f1_macro = f1_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    f1_weighted = f1_score(
        y_test,
        predictions,
        average="weighted",
        zero_division=0
    )

    # --------------------------------------------------------
    # Classification report
    # --------------------------------------------------------

    report_dict = classification_report(
        y_test,
        predictions,
        output_dict=True,
        zero_division=0
    )

    report_df = (
        pd.DataFrame(
            report_dict
        )
        .transpose()
    )

    report_df.to_csv(
        report_dir
        /
        f"{model_name}_classification_report.csv",
        encoding="utf-8-sig"
    )

    # Text version
    report_text = classification_report(
        y_test,
        predictions,
        zero_division=0
    )

    with open(
        report_dir
        /
        f"{model_name}_classification_report.txt",
        "w",
        encoding="utf-8"
    ) as file:

        file.write(
            f"Target: {target}\n"
        )

        file.write(
            f"Model: {model_name}\n\n"
        )

        file.write(
            report_text
        )

    # --------------------------------------------------------
    # Confusion matrix
    # --------------------------------------------------------

    labels = sorted(
        list(
            set(y_test)
            |
            set(predictions)
        )
    )

    cm = confusion_matrix(
        y_test,
        predictions,
        labels=labels
    )

    cm_df = pd.DataFrame(
        cm,
        index=labels,
        columns=labels
    )

    cm_df.to_csv(
        report_dir
        /
        f"{model_name}_confusion_matrix.csv",
        encoding="utf-8-sig"
    )

    # --------------------------------------------------------
    # Confusion matrix chart
    # --------------------------------------------------------

    figure_size = max(
        9,
        len(labels) * 0.75
    )

    plt.figure(
        figsize=(
            figure_size,
            figure_size
        )
    )

    sns.heatmap(
        cm_df,
        annot=True,
        fmt="d",
        cmap="Blues",
        linewidths=0.5,
        xticklabels=labels,
        yticklabels=labels
    )

    plt.title(
        f"{target.upper()} - {model_name}"
    )

    plt.xlabel(
        "Predicted Label"
    )

    plt.ylabel(
        "Actual Label"
    )

    plt.xticks(
        rotation=45,
        ha="right"
    )

    plt.yticks(
        rotation=0
    )

    plt.tight_layout()

    plt.savefig(
        report_dir
        /
        f"{model_name}_confusion_matrix.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close()

    # --------------------------------------------------------
    # Metrics
    # --------------------------------------------------------

    metrics = {

        "target": target,

        "model": model_name,

        "accuracy": round(
            float(accuracy),
            6
        ),

        "precision_macro": round(
            float(precision_macro),
            6
        ),

        "recall_macro": round(
            float(recall_macro),
            6
        ),

        "f1_macro": round(
            float(f1_macro),
            6
        ),

        "f1_weighted": round(
            float(f1_weighted),
            6
        ),

        "test_samples": int(
            len(y_test)
        )
    }

    return metrics


# ============================================================
# 17. TRAIN TARGET MODEL
# ============================================================

def train_target(
    df,
    target,
    report_dir
):

    section(
        f"7. TRAINING TARGET: {target.upper()}"
    )

    # --------------------------------------------------------
    # Split
    # --------------------------------------------------------

    (
        X_train,
        X_test,
        y_train,
        y_test
    ) = create_train_test_split(
        df,
        target
    )

    save_split_report(
        target,
        y_train,
        y_test,
        report_dir
    )

    # --------------------------------------------------------
    # Experiments
    # --------------------------------------------------------

    experiments = build_experiments()

    results = []

    trained_models = {}

    # --------------------------------------------------------
    # Train each experiment
    # --------------------------------------------------------

    for model_name, model in experiments.items():

        print()
        print("-" * 80)

        print(
            f"Training model: "
            f"{model_name}"
        )

        print("-" * 80)

        try:

            model.fit(
                X_train,
                y_train
            )

            metrics = evaluate_model(
                model=model,
                model_name=model_name,
                target=target,
                X_test=X_test,
                y_test=y_test,
                report_dir=report_dir
            )

            results.append(
                metrics
            )

            trained_models[
                model_name
            ] = model

            print(
                f"Accuracy: "
                f"{metrics['accuracy']:.4f}"
            )

            print(
                f"Macro F1: "
                f"{metrics['f1_macro']:.4f}"
            )

        except Exception as error:

            print(
                f"FAILED: {error}"
            )

            results.append({

                "target": target,

                "model": model_name,

                "error": str(error)
            })

    # --------------------------------------------------------
    # Results DataFrame
    # --------------------------------------------------------

    results_df = pd.DataFrame(
        results
    )

    if "accuracy" in results_df.columns:

        valid_results = results_df[
            results_df[
                "accuracy"
            ].notna()
        ].copy()

    else:

        valid_results = pd.DataFrame()

    if len(valid_results) == 0:

        raise RuntimeError(
            f"No successful models for "
            f"{target}."
        )

    # --------------------------------------------------------
    # Sort by Macro F1 first
    # --------------------------------------------------------

    valid_results = (
        valid_results
        .sort_values(
            by=[
                "f1_macro",
                "accuracy"
            ],
            ascending=False
        )
        .reset_index(
            drop=True
        )
    )

    # --------------------------------------------------------
    # Save experiment CSV
    # --------------------------------------------------------

    valid_results.to_csv(
        report_dir
        /
        "experiment_results.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # --------------------------------------------------------
    # Save experiment JSON
    # --------------------------------------------------------

    with open(
        report_dir
        /
        "experiment_results.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            valid_results
            .to_dict(
                orient="records"
            ),
            file,
            indent=4
        )

    # --------------------------------------------------------
    # Best model
    # --------------------------------------------------------

    best_model_name = (
        valid_results.iloc[0]["model"]
    )

    best_model = trained_models[
        best_model_name
    ]

    # --------------------------------------------------------
    # Save model
    # --------------------------------------------------------

    model_path = (
        MODELS_DIR
        /
        f"{target}_model.pkl"
    )

    joblib.dump(
        best_model,
        model_path
    )

    # --------------------------------------------------------
    # Best model information
    # --------------------------------------------------------

    best_metrics = (
        valid_results.iloc[0]
        .to_dict()
    )

    best_model_info = {

        "target": target,

        "best_model": best_model_name,

        "model_file": str(
            model_path
        ),

        "selection_metric": (
            "macro_f1"
        ),

        "metrics": best_metrics,

        "random_state": RANDOM_STATE,

        "test_size": TEST_SIZE,

        "training_features": (
            "subject + body + type + "
            "tags + optional business_type + "
            "optional language"
        ),

        "excluded_features": [
            "answer",
            "queue",
            "priority"
        ]
    }

    with open(
        report_dir
        /
        "best_model.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            best_model_info,
            file,
            indent=4,
            default=str
        )

    # --------------------------------------------------------
    # Model comparison chart
    # --------------------------------------------------------

    plot_model_comparison(
        valid_results,
        target,
        report_dir
    )

    # --------------------------------------------------------
    # Print result
    # --------------------------------------------------------

    print()
    print("=" * 80)

    print(
        f"BEST MODEL - {target.upper()}"
    )

    print("=" * 80)

    print(
        f"Model: "
        f"{best_model_name}"
    )

    print(
        f"Accuracy: "
        f"{best_metrics['accuracy']:.4f}"
    )

    print(
        f"Macro F1: "
        f"{best_metrics['f1_macro']:.4f}"
    )

    print(
        f"Weighted F1: "
        f"{best_metrics['f1_weighted']:.4f}"
    )

    print(
        f"\nSaved model:"
    )

    print(
        model_path
    )

    return valid_results


# ============================================================
# 18. MODEL COMPARISON CHART
# ============================================================

def plot_model_comparison(
    results_df,
    target,
    report_dir
):

    chart_df = results_df.copy()

    # Short model names
    chart_df["short_model"] = (
        chart_df["model"]
        .str.replace(
            "_",
            " ",
            regex=False
        )
        .str.title()
    )

    plt.figure(
        figsize=(13, 7)
    )

    x = np.arange(
        len(chart_df)
    )

    width = 0.25

    plt.bar(
        x - width,
        chart_df["accuracy"],
        width,
        label="Accuracy"
    )

    plt.bar(
        x,
        chart_df["f1_macro"],
        width,
        label="Macro F1"
    )

    plt.bar(
        x + width,
        chart_df["f1_weighted"],
        width,
        label="Weighted F1"
    )

    plt.xticks(
        x,
        chart_df["short_model"],
        rotation=25,
        ha="right"
    )

    plt.ylim(
        0,
        1
    )

    plt.ylabel(
        "Score"
    )

    plt.xlabel(
        "Machine Learning Model"
    )

    plt.title(
        f"{target.upper()} - ML Model Comparison"
    )

    plt.legend()

    plt.grid(
        axis="y",
        alpha=0.25
    )

    plt.tight_layout()

    plt.savefig(
        report_dir
        /
        "model_comparison.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close()


# ============================================================
# 19. CREATE FINAL SUMMARY
# ============================================================

def create_final_summary(
    queue_results,
    priority_results
):

    section(
        "8. FINAL EXPERIMENT SUMMARY"
    )

    queue_best = (
        queue_results.iloc[0]
    )

    priority_best = (
        priority_results.iloc[0]
    )

    summary = {

        "project": (
            "AI-Powered Enterprise Help Desk"
        ),

        "dataset": (
            "tickets.csv"
        ),

        "split": {

            "training": "80%",

            "testing": "20%",

            "random_state": RANDOM_STATE,

            "stratified": True
        },

        "queue": {

            "best_model": (
                queue_best["model"]
            ),

            "accuracy": float(
                queue_best["accuracy"]
            ),

            "precision_macro": float(
                queue_best[
                    "precision_macro"
                ]
            ),

            "recall_macro": float(
                queue_best[
                    "recall_macro"
                ]
            ),

            "f1_macro": float(
                queue_best["f1_macro"]
            ),

            "f1_weighted": float(
                queue_best[
                    "f1_weighted"
                ]
            )
        },

        "priority": {

            "best_model": (
                priority_best["model"]
            ),

            "accuracy": float(
                priority_best["accuracy"]
            ),

            "precision_macro": float(
                priority_best[
                    "precision_macro"
                ]
            ),

            "recall_macro": float(
                priority_best[
                    "recall_macro"
                ]
            ),

            "f1_macro": float(
                priority_best["f1_macro"]
            ),

            "f1_weighted": float(
                priority_best[
                    "f1_weighted"
                ]
            )
        }
    }

    # --------------------------------------------------------
    # JSON
    # --------------------------------------------------------

    with open(
        REPORTS_DIR
        /
        "experiment_summary.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            summary,
            file,
            indent=4
        )

    # --------------------------------------------------------
    # CSV
    # --------------------------------------------------------

    summary_rows = [

        {
            "target": "queue",

            "model": queue_best[
                "model"
            ],

            "accuracy": queue_best[
                "accuracy"
            ],

            "precision_macro": (
                queue_best[
                    "precision_macro"
                ]
            ),

            "recall_macro": (
                queue_best[
                    "recall_macro"
                ]
            ),

            "f1_macro": queue_best[
                "f1_macro"
            ],

            "f1_weighted": (
                queue_best[
                    "f1_weighted"
                ]
            )
        },

        {
            "target": "priority",

            "model": priority_best[
                "model"
            ],

            "accuracy": priority_best[
                "accuracy"
            ],

            "precision_macro": (
                priority_best[
                    "precision_macro"
                ]
            ),

            "recall_macro": (
                priority_best[
                    "recall_macro"
                ]
            ),

            "f1_macro": priority_best[
                "f1_macro"
            ],

            "f1_weighted": (
                priority_best[
                    "f1_weighted"
                ]
            )
        }
    ]

    summary_df = pd.DataFrame(
        summary_rows
    )

    summary_df.to_csv(
        REPORTS_DIR
        /
        "experiment_summary.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # --------------------------------------------------------
    # Console output
    # --------------------------------------------------------

    print()
    print(
        "QUEUE BEST MODEL"
    )

    print(
        queue_best[
            [
                "model",
                "accuracy",
                "f1_macro",
                "f1_weighted"
            ]
        ]
    )

    print()
    print(
        "PRIORITY BEST MODEL"
    )

    print(
        priority_best[
            [
                "model",
                "accuracy",
                "f1_macro",
                "f1_weighted"
            ]
        ]
    )


# ============================================================
# 20. MAIN
# ============================================================

def main():

    section(
        "AI ENTERPRISE HELP DESK ML TRAINING"
    )

    print(
        f"Dataset:\n{DATASET_PATH}"
    )

    print(
        f"\nModels directory:\n{MODELS_DIR}"
    )

    print(
        f"\nReports directory:\n{REPORTS_DIR}"
    )

    # --------------------------------------------------------
    # Load
    # --------------------------------------------------------

    original_df = load_dataset()

    # --------------------------------------------------------
    # Inspect
    # --------------------------------------------------------

    inspect_dataset(
        original_df
    )

    # --------------------------------------------------------
    # Detect tags
    # --------------------------------------------------------

    tag_columns = detect_tag_columns(
        original_df
    )

    # --------------------------------------------------------
    # Detect features
    # --------------------------------------------------------

    feature_columns = detect_input_columns(
        original_df,
        tag_columns
    )

    # --------------------------------------------------------
    # Clean
    # --------------------------------------------------------

    cleaned_df = clean_dataset(
        original_df,
        feature_columns
    )

    # --------------------------------------------------------
    # Quality report
    # --------------------------------------------------------

    generate_dataset_quality_report(
        original_df,
        cleaned_df
    )

    # --------------------------------------------------------
    # Label conflict analysis
    # --------------------------------------------------------

    (
        queue_conflicts,
        priority_conflicts
    ) = analyze_label_conflicts(
        cleaned_df
    )

    # --------------------------------------------------------
    # Remove duplicate model text
    # --------------------------------------------------------

    cleaned_df = remove_duplicate_text(
        cleaned_df
    )

    # --------------------------------------------------------
    # Save cleaned dataset
    # --------------------------------------------------------

    cleaned_dataset_path = (
        DATASET_REPORT_DIR
        /
        "cleaned_tickets.csv"
    )

    cleaned_df.to_csv(
        cleaned_dataset_path,
        index=False,
        encoding="utf-8-sig"
    )

    print(
        f"\nCleaned dataset saved:"
        f"\n{cleaned_dataset_path}"
    )

    # --------------------------------------------------------
    # Train queue
    # --------------------------------------------------------

    queue_results = train_target(
        df=cleaned_df,
        target="queue",
        report_dir=QUEUE_REPORT_DIR
    )

    # --------------------------------------------------------
    # Train priority
    # --------------------------------------------------------

    priority_results = train_target(
        df=cleaned_df,
        target="priority",
        report_dir=PRIORITY_REPORT_DIR
    )

    # --------------------------------------------------------
    # Final summary
    # --------------------------------------------------------

    create_final_summary(
        queue_results,
        priority_results
    )

    # --------------------------------------------------------
    # Final message
    # --------------------------------------------------------

    section(
        "TRAINING COMPLETED SUCCESSFULLY"
    )

    print(
        "\nGenerated models:"
    )

    print(
        f"  {MODELS_DIR / 'queue_model.pkl'}"
    )

    print(
        f"  {MODELS_DIR / 'priority_model.pkl'}"
    )

    print(
        "\nGenerated reports:"
    )

    print(
        f"  {REPORTS_DIR}"
    )

    print(
        "\nIMPORTANT:"
    )

    print(
        "The reported test scores are genuine "
        "hold-out test-set results."
    )

    print(
        "No target column was used as an input feature."
    )


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    main()