import argparse
import os
from typing import List, Tuple

import numpy as np
import pandas as pd
from scipy.optimize import minimize

try:
    from sklearn.cross_decomposition import PLSRegression
except Exception as e:  # pragma: no cover
    PLSRegression = None


def load_dataset(path: str, sheet_name: str = "Sheet1") -> pd.DataFrame:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Data file not found: {path}")
    # Read Excel with header row (first line are column names). Sheet1 per user description.
    df = pd.read_excel(path, sheet_name=sheet_name)
    # Drop the second line of the sheet, which becomes the first data row in DataFrame
    # per user: first row is titles, second row are Chinese titles.
    if df.shape[0] > 0:
        df = df.iloc[1:].reset_index(drop=True)
    # Convert non-time columns to numeric where possible
    for col in df.columns:
        if str(col).lower() == "time":
            # Try to parse time; keep as object if parsing fails
            try:
                df[col] = pd.to_datetime(df[col])
            except Exception:
                pass
        else:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    # After coercion, keep rows where the last two target columns are not NaN
    if df.shape[1] < 3:
        raise ValueError(
            "Dataset must contain at least 3 columns: features + 2 targets"
        )
    df = df.dropna(subset=[df.columns[-2], df.columns[-1]])
    return df


def infer_xy(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    # X: all columns except the last two; keep only numeric features
    X_all = df.iloc[:, :-2].copy()
    X = X_all.select_dtypes(include=[np.number])
    # Y: last two columns (second-last and last); ensure numeric
    Y_all = df.iloc[:, -2:].copy()
    Y = Y_all.select_dtypes(include=[np.number])
    if X.shape[1] < 1 or Y.shape[1] != 2:
        raise ValueError(
            "Invalid dataset: X must have >=1 numeric feature and Y must have exactly 2 numeric targets."
        )
    return X, Y


def fit_pls(X: pd.DataFrame, Y: pd.DataFrame, n_components: int = 2) -> PLSRegression:
    if PLSRegression is None:
        raise ImportError(
            "scikit-learn is required. Install with: pip install scikit-learn"
        )
    # n_components cannot exceed min(n_features, n_targets, n_samples)
    max_nc = min(X.shape[1], Y.shape[1], X.shape[0])
    nc = max(1, min(n_components, max_nc))
    model = PLSRegression(n_components=nc, scale=True)
    model.fit(X.values, Y.values)
    return model


def build_bounds(X: pd.DataFrame) -> List[Tuple[float, float]]:
    """
    Use fixed (hard-coded) bounds instead of computing from data.
    NOTE: The previous data-driven implementation has been commented out per request.

    Fixed bounds correspond to the 12 feature columns in the current dataset:
    1) SXDS_DS1_DSL1_IE11001AJS        -> (50.26608916, 75.5612572)
    2) SXDS_DS1_DSL1_IE11001BJS        -> (47.89659917, 77.66022229)
    3) SXDS_DS1_DSL1_IE11001CJS        -> (49.82934721, 74.46345733)
    4) SXDS_DS1_DSL1_DJDZ1A            -> (1.201831232, 1.927024718)
    5) SXDS_DS1_DSL1_DJDZ1B            -> (1.046398036, 1.970765224)
    6) SXDS_DS1_DSL1_DJDZ1C            -> (1.203749992, 2.020863992)
    7) SXDS_DS1_DSL1_TE_1327           -> (170.0575062, 392.1840223)
    8) SXDS_DS1_DSL1_TE_1328           -> (191.1194599, 475.4301771)
    9) SXDS_DS1_DSL1_TE_1329           -> (192.757832, 414.5332705)
    10) SXDS_DS1_DSL1_1_DWXS1          -> (14.0, 28.0)
    11) SXDS_DS1_DSL1_1_DWXS2          -> (14.0, 28.0)
    12) SXDS_DS1_DSL1_1_DWXS3          -> (13.64221028, 28.0)
    """

    fixed_bounds: List[Tuple[float, float]] = [
        (67, 72),
        (67, 72),
        (67, 72),
        (1.201831232, 1.927024718),
        (1.046398036, 1.970765224),
        (1.203749992, 2.020863992),
        (170.0575062, 392.1840223),
        (191.1194599, 475.4301771),
        (192.757832, 414.5332705),
        (14.0, 25.0),
        (14.0, 25.0),
        (13.64221028, 25.0),
    ]

    if len(X.columns) != len(fixed_bounds):
        raise ValueError(
            f"Fixed bounds length ({len(fixed_bounds)}) does not match X columns ({len(X.columns)})."
        )

    return fixed_bounds


def optimize_ratio(
    model: PLSRegression,
    X_schema: pd.DataFrame,
    x0_vec: np.ndarray,
    bounds: List[Tuple[float, float]],
    maxiter: int = 200,
    tol: float = 1e-6,
    eps: float = 1e-3,
) -> Tuple[np.ndarray, float, np.ndarray]:
    np.set_printoptions(suppress=True, precision=6)

    # Only optimize first 3 variables; others fixed from x0 by concatenation
    x0_free = x0_vec[:3].astype(float)
    bounds_free = bounds[:3]

    def objective(x_free: np.ndarray) -> float:
        # Reconstruct full x by concatenating optimized first3 with fixed remainder of x0
        x_full = np.concatenate([x_free.astype(float), x0_vec[3:].astype(float)])
        # Predict Y for given x_full using model
        y_pred = model.predict(x_full.reshape(1, -1))
        print(x_full, y_pred)
        # y_pred shape: (1, 2) => [second_last, last]
        num = float(y_pred[0, 0])
        den = float(y_pred[0, 1])
        # Avoid division by zero
        if np.isclose(den, 0.0):
            return 1e12
        if num <= 75:
            return 1e12
        # Objective as last / second_last
        ratio = den / num
        # SLSQP minimizes; negate to maximize
        return ratio

    res = minimize(
        objective,
        x0=x0_free.astype(float),
        bounds=bounds_free,
        method="SLSQP",
        options={
            "ftol": tol,
            "maxiter": int(maxiter),
            "disp": True,
            "iprint": 2,
            "eps": float(eps),
        },
    )

    # Reconstruct full best x by concatenation (first3 from res.x, remainder from x0)
    best_x = np.concatenate([res.x.astype(float), x0_vec[3:].astype(float)])
    best_y = model.predict(best_x.reshape(1, -1))[0]
    num = float(best_y[0])
    den = float(best_y[1])
    best_obj = den / num
    return best_x, best_obj, best_y


def main():
    parser = argparse.ArgumentParser(
        description="PLS + SLSQP optimization: maximize/minimize (last / second-last) column ratio."
    )
    parser.add_argument(
        "--data_path",
        type=str,
        default=os.path.join("optimizeTest", "训练数据1#.xlsx"),
        help="Path to Excel dataset.",
    )
    parser.add_argument(
        "--x0_index",
        type=int,
        default=10,
        help="Row index to use as x0 (0-based).",
    )
    parser.add_argument(
        "--n_components",
        type=int,
        default=3,
        help="Number of PLS components.",
    )
    parser.add_argument(
        "--maxiter",
        type=int,
        default=2000,
        help="Max iterations for SLSQP.",
    )
    parser.add_argument(
        "--eps",
        type=float,
        default=1e-3,
        help="Finite-difference step size for SLSQP gradient approximation.",
    )
    parser.add_argument(
        "--ftol",
        type=float,
        default=1e-9,
        help="Function tolerance for SLSQP convergence.",
    )
    # Random restart arguments removed for simplicity
    args = parser.parse_args()

    df = load_dataset(args.data_path)
    X, Y = infer_xy(df)

    print("Dataset summary:")
    print(f"- Path: {args.data_path}")
    print(f"- Shape: {df.shape} (X: {X.shape}, Y: {Y.shape})")
    print(f"- Feature columns ({X.shape[1]}):", list(X.columns))
    print(f"- Target columns (2):", list(Y.columns))

    # Fit PLS
    model = fit_pls(X, Y, n_components=args.n_components)
    # x0 from specified row
    x0_idx = int(max(0, min(args.x0_index, X.shape[0] - 1)))
    x0_vec = X.iloc[x0_idx].astype(float).values
    bounds = build_bounds(X)
    # print bounds only if needed
    print("Initial x0 (from row index):", x0_idx)
    print("x0 values:")

    # Only optimize the first 3 feature columns by position; others fixed as x0
    print("Only optimizing the first 3 columns by position:", list(X.columns[:3]))

    best_x, best_obj, best_y = optimize_ratio(
        model=model,
        X_schema=X,
        x0_vec=x0_vec,
        bounds=bounds,
        maxiter=args.maxiter,
        tol=float(args.ftol),
        eps=float(args.eps),
    )

    print("Optimization results:")
    # Show initial and final ratios consistently (last / second-last)
    x0_y = model.predict(x0_vec.reshape(1, -1))
    print(
        "- Initial ratio (last/second-last):",
        x0_vec,
        float(x0_y[0][1]) / float(x0_y[0][0]),
    )
    print("- Best x:")
    print(best_x)
    print("- Predicted targets [second-last, last]:")
    print(best_y, best_y[1] / best_y[0])
    print("- Objective (last / second-last):", best_obj)

    # Save results as a small CSV next to the data
    out_df = pd.DataFrame(
        [
            {
                **{f"x_{col}": float(best_x[i]) for i, col in enumerate(X.columns)},
                "y_second_last": float(best_y[0]),
                "y_last": float(best_y[1]),
                "objective_ratio": float(best_obj),
            }
        ]
    )
    out_path = os.path.join(os.path.dirname(args.data_path), "pls_slsqp_result.csv")
    out_df.to_csv(out_path, index=False)
    print(f"Results saved to: {out_path}")


if __name__ == "__main__":
    main()
