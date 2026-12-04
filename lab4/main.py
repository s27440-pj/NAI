"""
Autorzy: Krystyna Czarnecka (s27440), Jakub Gronostaj (s32362)
link do zbioru glass: https://archive.ics.uci.edu/dataset/42/glass+identification
"""

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier


def show_metrics(model_name, y_true, y_pred):
    """Liczy i wyświetla 4 główne metryki jakości klasyfikacji."""
    acc = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, average="weighted", zero_division=0)
    rec = recall_score(y_true, y_pred, average="weighted", zero_division=0)

    print(f"{model_name} - statystyki")
    print(f"Accuracy:  {acc:.4f}")
    print(f"Precision: {prec:.4f}")
    print(f"Recall:    {rec:.4f}")


def visualise_data(x_data, y_data, colors, x_label, y_label, title, output_file):
    """Tworzy wykres punktowy dla dwóch wybranych cech."""
    plt.figure(figsize=(8, 5))
    plt.scatter(x_data, y_data, c=colors, alpha=0.6)
    plt.colorbar(label="Klasa docelowa")
    plt.title(title)
    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.grid(True)
    plt.savefig(output_file)
    plt.show()


def train_tree(x_train, y_train, x_test, y_test, max_depth=5):
    """Trenuje drzewo decyzyjne, wypisuje metryki i zwraca gotowy model."""
    tree = DecisionTreeClassifier(max_depth=max_depth, random_state=42)
    tree.fit(x_train, y_train)
    y_pred = tree.predict(x_test)

    show_metrics("Drzewo Decyzyjne", y_test, y_pred)
    return tree

def train_svm(x_train_scaled, y_train, x_test_scaled, y_test, **kernel_params):
    """Trenuje SVM z podanymi parametrami jądra, wypisuje metryki i zwraca model."""

    svm = SVC(**kernel_params, random_state=42)
    svm.fit(x_train_scaled, y_train)
    y_pred = svm.predict(x_test_scaled)

    show_metrics(f"SVM {kernel_params}", y_test, y_pred)
    return svm


def compare_kernels_svm(x_train_scaled, y_train, x_test_scaled, y_test, configurations):
    """Testuje różne funkcje jądra i parametry SVM (do osobnej prezentacji)."""
    print("Porównanie jąder (kernels) z różnymi parametrami")
    for config in configurations:
        svm = SVC(**config, random_state=42)
        svm.fit(x_train_scaled, y_train)
        y_pred = svm.predict(x_test_scaled)
        acc = accuracy_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred, average="weighted", zero_division=0)
        print(f"Parametry: {config} -> Accuracy: {acc:.4f} | F1: {f1:.4f}")
    print()


def test_on_example(tree, svm, scaler, example_data):
    """Wywołuje oba wytrenowane klasyfikatory dla pojedynczego rekordu."""
    result_tree = tree.predict(example_data)

    example_data_scaled = scaler.transform(example_data)
    result_svm = svm.predict(example_data_scaled)

    print("Predykcja dla przykładowych danych")
    print(f"Drzewo decyzyjne: {result_tree[0]}")
    print(f"SVM:              {result_svm[0]}\n")

def abalone_analysys():
    print("Abalone dataset")
    # 1. Wczytanie i przygotowanie danych Abalone
    columns = [
        "Sex", "Length", "Diameter", "Height", "Whole_weight",
        "Shucked_weight", "Viscera_weight", "Shell_weight", "Rings",
    ]
    df_abalone = pd.read_csv("abalone.txt", names=columns)
    df_abalone["Sex"] = df_abalone["Sex"].map({"M": 0, "F": 1, "I": 2})

    x = df_abalone.drop("Rings", axis=1)
    y = df_abalone["Rings"]

    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.2, random_state=42
    )

    scaler = StandardScaler()
    x_train_scaled = scaler.fit_transform(x_train)
    x_test_scaled = scaler.transform(x_test)

    # 2. Wizualizacja
    visualise_data(
        df_abalone["Length"],
        df_abalone["Whole_weight"],
        df_abalone["Rings"],
        x_label="Długość (Length)",
        y_label="Całkowita waga (Whole weight)",
        title="Abalone: Długość a waga",
        output_file="wizualizacja_abalone.png",
    )

    # 3. Trening głównych modeli (dla SVM podajemy najlepsze parametry jądra)
    model_tree = train_tree(x_train, y_train, x_test, y_test, max_depth=5)
    model_svm = train_svm(
        x_train_scaled, y_train, x_test_scaled, y_test,
        kernel="rbf", C=10.0, gamma="scale"
    )

    # 4. Wywołanie dla przykładowych danych wejściowych
    sample = pd.DataFrame(
        [[1, 0.565,0.44,0.155,0.9395,0.4275,0.214,0.27]],
        columns=x.columns,
    )
    test_on_example(model_tree, model_svm, scaler, sample)
    print("Correct answer: 12")

    # 5. Osobne porównanie różnych funkcji jądra
    configurations = [
        {"kernel": "linear", "C": 1.0},
        {"kernel": "linear", "C": 10.0},
        {"kernel": "rbf", "C": 1.0, "gamma": "scale"},
        {"kernel": "rbf", "C": 10.0, "gamma": "scale"},
        {"kernel": "rbf", "C": 10.0, "gamma": 0.1},
        {"kernel": "poly", "degree": 3, "C": 1.0},
        {"kernel": "sigmoid", "C": 1.0},
    ]
    compare_kernels_svm(x_train_scaled, y_train, x_test_scaled, y_test, configurations)

def glass_analysis():
    print("Glass dataset")
    columns= [
        "Id", "RI", "Na", "Mg", "Al", "Si", "K", "Ca", "Ba", "Fe", "Type"
    ]
    df_glass = pd.read_csv("glass.data", names=columns)

    x_glass = df_glass.drop(["Id", "Type"], axis=1)
    y_glass = df_glass["Type"]

    x_train_g, x_test_g, y_train_g, y_test_g = train_test_split(
        x_glass, y_glass, test_size=0.2, random_state=42
    )

    scaler_g = StandardScaler()
    x_train_g_scaled = scaler_g.fit_transform(x_train_g)
    x_test_g_scaled = scaler_g.transform(x_test_g)

    visualise_data(
        df_glass["RI"],
        df_glass["Ca"],
        df_glass["Type"],
        x_label="Współczynnik załamania światła (RI)",
        y_label="Zawartość wapnia (Ca)",
        title="Glass: Współczynnik załamania światła a zawartość wapnia",
        output_file="wizualizacja_glass.png"
    )

    tree_glass = train_tree(x_train_g, y_train_g, x_test_g, y_test_g, max_depth=5)
    svm_glass = train_svm(
        x_train_g_scaled, y_train_g, x_test_g_scaled, y_test_g,
        kernel="rbf", C=10.0, gamma="scale"
    )

    sample_glass = pd.DataFrame(
        [[1.51994,13.27,0.00,1.76,73.03,0.47,11.32,0.00,0.00]],
        columns=x_glass.columns,
    )
    test_on_example(tree_glass, svm_glass, scaler_g, sample_glass)
    print("Correct answer: 5")

if __name__ == "__main__":
    abalone_analysys()
    glass_analysis()