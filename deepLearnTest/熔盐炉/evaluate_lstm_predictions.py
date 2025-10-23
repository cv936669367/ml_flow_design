#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import argparse
from pathlib import Path
import warnings
import pickle

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore", category=UserWarning)


# def add_backend_to_syspath(model_path: Path):
#     """Ensure backend module path is importable for torch.load pickles."""
#     # ai_flow_design root sits two levels up from deepLearnTest
#     root_dir = model_path.parent.parent.parent  # .../ai_flow_design
#     backend_dir = root_dir / "backend"
#     if backend_dir.exists():
#         sys.path.insert(0, str(backend_dir))


def load_model(model_path: Path):
    model = torch.jit.load(str(model_path), map_location=torch.device("cpu"))
    model.eval()
    return model


def read_excel_data(excel_path: Path):
    # 第一行是英文列名，第二行是中文标题；跳过第二行
    df = pd.read_excel(str(excel_path), header=0, skiprows=[1])
    return df


def load_scaler(path: Path):
    if not path.exists():
        return None, {}
    with open(path, "rb") as f:
        obj = pickle.load(f)
    if isinstance(obj, dict) and "scaler" in obj:
        scaler = obj["scaler"]
        meta = {"target_col": obj.get("target_col"), "method": obj.get("method")}
    else:
        scaler = obj
        meta = {}
    return scaler, meta


def build_sequences_from_matrix(X_matrix: np.ndarray, seq_len: int, num_pred: int):
    # 清洗非有限值，确保float32与连续内存
    X = np.nan_to_num(X_matrix, nan=0.0, posinf=0.0, neginf=0.0).astype(np.float32)
    n = len(X)
    max_pred = max(0, n - seq_len + 1)
    num_pred = min(num_pred, max_pred)
    if num_pred <= 0:
        raise ValueError(f"数据行不足以构造一个长度为{seq_len}的序列窗口")
    windows = [X[i : i + seq_len] for i in range(num_pred)]
    X_np = np.ascontiguousarray(windows, dtype=np.float32)  # (batch, seq_len, features)
    return X_np, num_pred


def align_targets(df: pd.DataFrame, y_cols, seq_len: int, num_pred: int):
    # 目标与窗口末尾对齐：索引从 seq_len-1 开始
    start_idx = seq_len - 1
    idx = np.arange(start_idx, start_idx + num_pred)
    Y = df[y_cols].astype(np.float32).iloc[idx].values  # (num_pred, 2)
    # 时间列是第一列
    time_values = df.iloc[idx, 0]
    return Y, time_values


def run_inference(model, X_np: np.ndarray):
    X_tensor = torch.from_numpy(X_np)  # (batch, seq_len, features)
    with torch.no_grad():
        y_pred = model(X_tensor)
    if isinstance(y_pred, torch.Tensor):
        y_pred_np = y_pred.cpu().numpy()
    else:
        y_pred_np = np.asarray(y_pred, dtype=np.float32)
    return y_pred_np


def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray):
    metrics = {}
    for i, name in enumerate(["FLSJ1-12TI6101-PV-next", "FLSJ1-12TI6101-PV-nextnext"]):
        r2 = r2_score(y_true[:, i], y_pred[:, i])
        mse = mean_squared_error(y_true[:, i], y_pred[:, i])
        mae = mean_absolute_error(y_true[:, i], y_pred[:, i])
        metrics[name] = {"R2": r2, "MSE": mse, "MAE": mae}
    return metrics


def plot_results(time_values, y_true, y_pred, save_path: Path):
    plt.figure(figsize=(12, 7))

    # 子图1：next
    ax1 = plt.subplot(2, 1, 1)
    ax1.plot(time_values, y_true[:, 0], label="Actual - next", color="tab:blue")
    ax1.plot(time_values, y_pred[:, 0], label="Pred - next", color="tab:orange")
    ax1.set_ylabel("FLSJ1-12TI6101-PV-next")
    ax1.legend(loc="best")
    ax1.grid(True, alpha=0.3)

    # 子图2：nextnext
    ax2 = plt.subplot(2, 1, 2)
    ax2.plot(time_values, y_true[:, 1], label="Actual - nextnext", color="tab:blue")
    ax2.plot(time_values, y_pred[:, 1], label="Pred - nextnext", color="tab:orange")
    ax2.set_ylabel("FLSJ1-12TI6101-PV-nextnext")
    ax2.set_xlabel("time")
    ax2.legend(loc="best")
    ax2.grid(True, alpha=0.3)

    plt.suptitle("LSTM预测对比（前100条，已应用MinMax缩放与反变换）")
    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate LSTM model on first 100 rows and plot predictions (with MinMaxScaler)."
    )

    # 写死参数：固定模型与数据路径，不再依赖命令行传参
    args = argparse.Namespace(
        model="/Users/linzhiyuan/Documents/ZT/product/AI/AI_CRAFT/ai_flow_design/deepLearnTest/熔盐炉/lstm.pth",
        data="/Users/linzhiyuan/Documents/ZT/product/AI/AI_CRAFT/ai_flow_design/deepLearnTest/熔盐炉/2025.10.22熔岩炉训练数据集v3.xlsx",
        num=500,
    )
    # 使用绝对路径参数，直接解析，无需脚本目录拼接
    model_path = Path(args.model).expanduser().resolve()
    excel_path = Path(args.data).expanduser().resolve()
    work_dir = model_path.parent

    print(f"加载模型: {model_path}")
    model = load_model(model_path)

    # 读取模型超参
    feature_names = getattr(model, "feature_names", None)
    seq_len = int(getattr(model, "sequence_length", 10))
    output_size = int(getattr(model, "output_size", 2))

    if feature_names is None:
        raise RuntimeError("模型中缺少 feature_names，无法选择对应输入特征。")
    if output_size != 2:
        print(f"警告: 模型输出维度为 {output_size}，与期望的2不一致。")

    print(f"模型输入特征: {len(feature_names)} -> {feature_names}")
    print(f"序列长度: {seq_len}")

    # 加载标准化器
    scaler_x_path = work_dir / "scaler_minmax_x.pkl"
    scaler_y_path = work_dir / "scaler_minmax_y.pkl"
    scaler_x, meta_x = load_scaler(scaler_x_path)
    scaler_y, meta_y = load_scaler(scaler_y_path)
    print(
        f"X标准化器: {'已加载' if scaler_x is not None else '未找到'} -> {scaler_x_path}"
    )
    print(
        f"Y标准化器: {'已加载' if scaler_y is not None else '未找到'} -> {scaler_y_path}"
    )

    print(f"读取Excel数据: {excel_path}")
    df = read_excel_data(excel_path)

    # 特征列对齐顺序：优先使用X标准化器中的feature_names_in_，否则使用模型的feature_names
    if scaler_x is not None and hasattr(scaler_x, "feature_names_in_"):
        scaler_feature_names = list(scaler_x.feature_names_in_)
        if set(scaler_feature_names) == set(feature_names):
            ordered_feature_names = scaler_feature_names
        else:
            print("警告: 标准化器的特征列与模型不一致，退回使用模型特征顺序。")
            ordered_feature_names = feature_names
    else:
        ordered_feature_names = feature_names

    # 构造特征矩阵，并应用X标准化器transform
    X_raw = df[ordered_feature_names].values
    if scaler_x is not None:
        try:
            X_scaled = scaler_x.transform(
                X_raw.astype(np.float64)
            )  # MinMaxScaler期望float64
        except Exception as e:
            print(f"X标准化transform失败，改用原始特征: {e}")
            X_scaled = X_raw
    else:
        X_scaled = X_raw

    # 构造前N个序列窗口（使用缩放后的X）
    X_np, num_pred = build_sequences_from_matrix(X_scaled, seq_len, args.num)
    print(f"序列窗口: {X_np.shape} (batch, seq_len, features)")

    # 目标列（原始量纲）
    y_cols = ["FLSJ1-12TI6101-PV-next", "FLSJ1-12TI6101-PV-nextnext"]
    for c in y_cols:
        if c not in df.columns:
            raise RuntimeError(f"数据集中缺少目标列: {c}")
    y_true, time_values = align_targets(df, y_cols, seq_len, num_pred)
    print(f"目标对齐后: y_true={y_true.shape}, time索引={len(time_values)}")

    # 推理（得到的是训练空间下的输出，通常为缩放空间）
    y_pred_scaled = run_inference(model, X_np)
    if y_pred_scaled.shape[1] < 2:
        print(f"警告: 预测输出形状 {y_pred_scaled.shape} 与期望(?, 2)不一致")
    y_pred_scaled = y_pred_scaled[:, :2]

    # 反标准化到原始量纲
    if scaler_y is not None:
        try:
            # 保持列顺序与scaler_y的feature_names_in_一致
            if hasattr(scaler_y, "feature_names_in_"):
                y_order = list(scaler_y.feature_names_in_)
                # 我们当前是[next, nextnext]，若顺序一致，直接反变换
                y_pred = scaler_y.inverse_transform(
                    y_pred_scaled.astype(np.float64)
                ).astype(np.float32)
            else:
                y_pred = scaler_y.inverse_transform(
                    y_pred_scaled.astype(np.float64)
                ).astype(np.float32)
        except Exception as e:
            print(f"Y反标准化失败，使用缩放空间预测评估: {e}")
            y_pred = y_pred_scaled.astype(np.float32)
            # 同时将y_true也缩放以在同一空间评估
            try:
                y_true = scaler_y.transform(y_true.astype(np.float64)).astype(
                    np.float32
                )
                print("已将y_true同步缩放以进行一致空间评估。")
            except Exception as e2:
                print(f"y_true缩放失败，仍在不同空间进行评估（指标不具代表性）: {e2}")
    else:
        y_pred = y_pred_scaled.astype(np.float32)

    # 指标（在原始量纲或一致空间下）
    metrics = compute_metrics(y_true, y_pred)
    print("评估指标:")
    for name, m in metrics.items():
        print(f"  {name}: R2={m['R2']:.6f}, MSE={m['MSE']:.6f}, MAE={m['MAE']:.6f}")

    # 绘图
    save_path = work_dir / "lstm_eval_first100.png"
    plot_results(time_values, y_true, y_pred, save_path)
    print(f"图像已保存: {save_path}")


if __name__ == "__main__":
    main()
