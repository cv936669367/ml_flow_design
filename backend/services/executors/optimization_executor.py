#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
优化算法执行器

支持：
- 差分进化（differential_evolution）
- SLSQP（slsqp）
- 粒子群优化（pso）

输入约定：
- inputs: {"model": 可选，具有 predict 方法的模型, "x0": 可选，DataFrame 作为基线样本}
- config: {
    "objective_function": 字符串表达式，如 "y1 / y0" 或基于变量的表达式；
    "bounds": [{"column": 列名, "lower": 下界或 null, "upper": 上界或 null}, ...],
    "constraints": [{"func": 表达式字符串, "lb": 下界(可选), "ub": 上界(可选)}],
    其他算法参数，如 maxiter/popsize/tol/seed
  }

表达式可用上下文：
- 变量向量：x（list）
- 变量别名：x0, x1, ... 对应 x 的索引
- 列名同名变量：以 bounds 中的 column 名为标识，例如 env["SXDS_DS1_DSL1_IE11001AJS"] = x[0]
- min/max/np 等常用函数
- 模型输出：如果提供 model 并能预测，输出以 y0,y1... 命名，同时若返回 dict/DataFrame，则也会以其列/键名加入上下文

约束处理：
- SLSQP：转换为 scipy 的不等式约束 (fun(x) >= 0) 形式
- 差分进化：以大罚项方式加入目标函数（penalty_weight 默认 1e6）
"""

import logging
from typing import Dict, Any, Tuple, List, Optional, Union

import numpy as np
from scipy.optimize import differential_evolution, minimize

import pandas as pd

from .base_executor import BaseNodeExecutor

logger = logging.getLogger(__name__)


class OptimizationExecutor(BaseNodeExecutor):
    """优化算法执行器，路由两种 node_type：differential_evolution 与 slsqp"""

    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        try:
            self.log(f"开始执行优化节点: {self.node_label} ({self.node_type})")
            prepared_input = self.prepare_inputs(input_data)

            if self.node_type == "differential_evolution":
                return self._execute_differential_evolution(prepared_input)
            elif self.node_type == "slsqp":
                return self._execute_slsqp(prepared_input)
            elif self.node_type == "pso":
                return self._execute_pso(prepared_input)
            elif self.node_type == "gwo":
                return self._execute_gwo(prepared_input)
            elif self.node_type == "woa":
                return self._execute_woa(prepared_input)
            elif self.node_type == "hho":
                return self._execute_hho(prepared_input)
            else:
                return False, f"不支持的优化算法类型: {self.node_type}", {}
        except Exception as e:
            msg = f"优化执行失败: {e}"
            self.log(msg, level="error")
            return False, msg, {}

    # -----------------
    # 辅助函数
    # -----------------
    def _infer_initial_guess(
        self,
        x0_df_like: Any,
        var_names: List[str],
        lbs: List[float],
        ubs: List[float],
    ) -> List[float]:
        """从 x0 基线或边界中推断初始猜测"""
        try:
            # 如果是DataFrame，取第一行对应列
            if isinstance(x0_df_like, pd.DataFrame) and len(x0_df_like) > 0:
                row = x0_df_like.iloc[0]
                return [
                    float(row.get(n, (lbs[i] + ubs[i]) / 2))
                    for i, n in enumerate(var_names)
                ]
        except Exception:
            pass
        # 兜底：取边界中点
        return [float((lbs[i] + ubs[i]) / 2) for i in range(len(var_names))]

    def _build_single_row_df(
        self,
        x0_df_like: Any,
        var_names: List[str],
        x_vec: List[float],
        require_full_schema: bool = False,
    ) -> pd.DataFrame:
        """基于 x0 的schema构建一行DataFrame，变量列用 x_vec 替换

        require_full_schema=True 时，必须从 x0 的 DataFrame 提供完整列，否则报错。
        """
        try:
            if isinstance(x0_df_like, pd.DataFrame) and len(x0_df_like) > 0:
                base = x0_df_like.iloc[0].to_dict()
                for i, n in enumerate(var_names):
                    base[n] = float(x_vec[i])
                return pd.DataFrame([base])
            if (
                isinstance(x0_df_like, dict)
                and "data" in x0_df_like
                and isinstance(x0_df_like["data"], pd.DataFrame)
            ):
                base = x0_df_like["data"].iloc[0].to_dict()
                for i, n in enumerate(var_names):
                    base[n] = float(x_vec[i])
                return pd.DataFrame([base])
        except Exception:
            pass
        # 无法基于x0构建
        if require_full_schema:
            raise ValueError(
                "需要完整schema构建预测行，但未提供有效的 x0 DataFrame（或包含DataFrame的dict）"
            )
        # 退化路径：仅用优化变量构建（仅当不需要完整schema）
        base = {n: float(x_vec[i]) for i, n in enumerate(var_names)}
        return pd.DataFrame([base])

    def _execute_differential_evolution(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        objective_expr = self.get_config_value("objective_function")  # 目标函数表达式
        bounds_cfg = self.get_config_value("bounds", [])  # 变量边界配置
        optimize_columns_cfg = self.get_config_value(
            "optimize_columns", None
        )  # 仅优化的列名（可选）
        constraints_cfg = self.get_config_value("constraints", []) or []  # 约束配置
        tol = float(self.get_config_value("tol", 1e-6))  # 优化容忍度
        atol = float(self.get_config_value("atol", 1e-6))  # 绝对容忍度
        seed = int(self.get_config_value("seed", 42))  # 随机种子
        x0 = input_data.get("x0")
        popsize = int(self.get_config_value("popsize", 15))  # 种群大小
        maxiter = int(self.get_config_value("maxiter", 1000))  # 最大迭代次数
        strategy = self.get_config_value("strategy", "best1bin")  # 变异策略
        integrality = self.get_config_value("integrality", [])  # 整数约束列名
        if not objective_expr:
            return False, "缺少目标函数配置 objective_function", {}
        if not bounds_cfg or not isinstance(bounds_cfg, list):
            return False, "缺少或非法的变量边界配置 bounds", {}

        # 仅在目标/模型评估时覆盖未优化列为 x0，不裁剪 bounds_cfg
        selected_cols: List[str] = []
        selected_set: set = set()
        x0_row: Optional[pd.Series] = None
        if optimize_columns_cfg:
            # 若仅优化部分列，要求提供 x0 以便固定其余列
            if not (isinstance(x0, pd.DataFrame)):
                return (
                    False,
                    "配置了 optimize_columns 时必须提供 x0（DataFrame或携带DataFrame的dict）以固定非优化列",
                    {},
                )
            if isinstance(optimize_columns_cfg, str):
                selected_cols = [
                    c.strip() for c in optimize_columns_cfg.split(",") if c.strip()
                ]
            elif isinstance(optimize_columns_cfg, (list, tuple)):
                selected_cols = [
                    str(c).strip() for c in optimize_columns_cfg if str(c).strip()
                ]
            else:
                selected_cols = []
            if not selected_cols:
                return False, "优化列配置 optimize_columns 为空或非法", {}
            # 解析 x0 的首行
            if len(x0) > 0:
                x0_row = x0.iloc[0]
            else:
                return (
                    False,
                    "配置了 optimize_columns 时必须提供 x0（DataFrame或携带DataFrame的dict）以固定非优化列",
                    {},
                )
            # 校验选定列是否都在 bounds 中（不裁剪 bounds）
            bounds_columns = {str(b.get("column")) for b in bounds_cfg}
            missing = [c for c in selected_cols if c not in bounds_columns]
            if missing:
                return (
                    False,
                    f"optimize_columns 中的列未在 bounds 中找到: {missing}",
                    {},
                )
            selected_set = set(selected_cols)
            self.log(f"差分进化优化列: {selected_cols}（其它列按 x0 固定参与模型评估）")

        var_names = [str(b.get("column")) for b in bounds_cfg]  # 变量名列表
        current_integrality = [
            1 if var_names[i] in integrality else 0 for i in range(len(var_names))
        ]  # 当前整数约束列索引
        lower_bounds: List[float] = []
        upper_bounds: List[float] = []
        for b in bounds_cfg:
            lb = b.get("lower")
            ub = b.get("upper")
            lb = -1e9 if lb is None else float(lb)
            ub = 1e9 if ub is None else float(ub)
            if lb > ub:
                lb, ub = ub, lb
            lower_bounds.append(lb)
            upper_bounds.append(ub)
        scipy_bounds = list(zip(lower_bounds, upper_bounds))
        model = input_data.get("model")
        rng = np.random.default_rng(seed)

        def eval_model_outputs(x_vec: List[float]) -> Dict[str, float]:
            ctx: Dict[str, float] = {}
            if model is None:
                return ctx
            try:
                # 未选列用 x0 覆盖，确保模型预测用完整行
                x_eff = list(x_vec)
                if selected_set:
                    for i, n in enumerate(var_names):
                        if n not in selected_set and current_integrality[i] == 0:
                            try:
                                x_eff[i] = float(x0_row[n])
                            except Exception:
                                pass
                base_df = self._build_single_row_df(
                    input_data.get("x0"),
                    var_names,
                    x_eff,
                    require_full_schema=bool(selected_set),
                )
                if hasattr(model, "predict"):
                    y_pred = model.predict(base_df)
                    if isinstance(y_pred, (list, tuple, np.ndarray)):
                        arr = np.array(y_pred)
                        if arr.ndim == 1:
                            arr = arr.reshape(1, -1)
                        for k in range(arr.shape[1]):
                            ctx[f"y{k}"] = float(arr[0, k])
                    elif isinstance(y_pred, pd.DataFrame):
                        for k in y_pred.columns:
                            try:
                                ctx[str(k)] = float(y_pred.iloc[0][k])
                            except Exception:
                                pass
                    elif isinstance(y_pred, dict):
                        for k, v in y_pred.items():
                            try:
                                ctx[str(k)] = float(
                                    v[0]
                                    if isinstance(v, (list, tuple, np.ndarray))
                                    else v
                                )
                            except Exception:
                                pass
                return ctx
            except Exception as e:
                self.log(f"模型预测失败，忽略模型输出: {e}", level="warning")
                return ctx

        def build_env(x_vec: List[float]) -> Dict[str, Any]:
            env: Dict[str, Any] = {
                "x": x_vec,
                "np": np,
                "min": min,
                "max": max,
                "where": np.where,
                "abs": np.abs,
                "sqrt": np.sqrt,
                "exp": np.exp,
                "log": np.log,
                "pi": np.pi,
                "e": np.e,
                "rng": rng,
            }
            # 构造有效向量 x_eff：未选列用 x0 值
            x_eff = list(x_vec)
            if selected_set:
                for i, name in enumerate(var_names):
                    if name not in selected_set:
                        try:
                            x_eff[i] = float(x0_row[name])
                        except Exception:
                            pass
            env["x"] = x_eff
            for i, name in enumerate(var_names):
                env[f"x{i}"] = x_eff[i]
                env[name] = x_eff[i]
            # 模型输出 y0、y1、...
            env.update(eval_model_outputs(x_eff))
            return env

        def safe_eval(expr: str, env: Dict[str, Any]) -> float:
            try:
                return float(eval(expr, {"__builtins__": {}}, env))
            except Exception as e:
                raise RuntimeError(f"表达式评估失败: {e}")

        def constraint_penalty(x_vec: List[float]) -> float:
            if not constraints_cfg:
                return 0.0
            pen = 0.0
            env = build_env(x_vec)
            for c in constraints_cfg:
                func = c.get("func")
                lb = c.get("lb", None)
                ub = c.get("ub", None)
                if not func:
                    continue
                try:
                    val = safe_eval(func, env)
                    if lb is not None:
                        pen += max(0.0, float(lb) - val)
                    if ub is not None:
                        pen += max(0.0, val - float(ub))
                except Exception:
                    pen += 1e9
            return pen

        penalty_weight = 1e6

        def objective_with_penalty(x_vec: List[float]) -> float:
            env = build_env(x_vec)
            try:
                val = safe_eval(objective_expr, env)
            except Exception:
                return 1e12
            pen = constraint_penalty(x_vec)
            return val + penalty_weight * pen

        result = differential_evolution(
            objective_with_penalty,
            bounds=scipy_bounds,
            x0=x0_row,
            maxiter=maxiter,
            popsize=popsize,
            tol=tol,
            atol=atol,
            seed=seed,
            polish=True,
            updating="deferred",
            disp=True,
            strategy=strategy,
            integrality=current_integrality,
        )

        best_x = result.x.tolist()
        best_env = build_env(best_x)
        try:
            best_obj = safe_eval(objective_expr, best_env)
        except Exception:
            best_obj = float(result.fun)
        meta = {
            "success": bool(result.success),
            "message": str(result.message),
            "iterations": int(result.nit),
            "function_evals": int(result.nfev),
        }
        # 输出与评估一致：未选列用 x0 值覆盖
        best_x_eff = list(best_x)
        if selected_set:
            for i, name in enumerate(var_names):
                # 只对非整数约束变量覆盖回 x0 值
                if name not in selected_set and current_integrality[i] == 0:
                    try:
                        best_x_eff[i] = float(x0_row[name])
                    except Exception:
                        pass
        df_row = {name: best_x_eff[i] for i, name in enumerate(var_names)}
        # df_row.update({"objective": best_obj, **meta})
        df = pd.DataFrame([df_row])
        output_data = {
            "result": df,
            "columns": [str(c) for c in df.columns],
            "shape": list(df.shape),
            "dtypes": {str(col): str(dtype) for col, dtype in df.dtypes.items()},
            "execution_log": f"DE完成: success={meta['success']}, nit={meta['iterations']}, nfev={meta['function_evals']}",
        }
        saved = self.save_outputs(output_data)
        return True, "差分进化优化完成", saved

    def _execute_slsqp(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        objective_expr = self.get_config_value("objective_function")
        bounds_cfg = self.get_config_value("bounds", [])
        optimize_columns_cfg = self.get_config_value("optimize_columns", None)
        constraints_cfg = self.get_config_value("constraints", []) or []
        tol = float(self.get_config_value("tol", 1e-6))
        seed = int(self.get_config_value("seed", 42))
        maxiter = int(self.get_config_value("maxiter", 1000))

        if not objective_expr:
            return False, "缺少目标函数配置 objective_function", {}
        if not bounds_cfg or not isinstance(bounds_cfg, list):
            return False, "缺少或非法的变量边界配置 bounds", {}

        # 仅在目标/模型评估时覆盖未优化列为 x0，不裁剪 bounds_cfg
        selected_cols: List[str] = []
        selected_set: set = set()
        x0 = input_data.get("x0")
        x0_row: Optional[pd.Series] = None
        if optimize_columns_cfg:
            # 若仅优化部分列，要求提供 x0 以便固定其余列
            if not (
                isinstance(x0, pd.DataFrame)
                or (
                    isinstance(x0, dict)
                    and "data" in x0
                    and isinstance(x0["data"], pd.DataFrame)
                )
            ):
                return (
                    False,
                    "配置了 optimize_columns 时必须提供 x0（DataFrame或携带DataFrame的dict）以固定非优化列",
                    {},
                )
            if isinstance(optimize_columns_cfg, str):
                selected_cols = [
                    c.strip() for c in optimize_columns_cfg.split(",") if c.strip()
                ]
            elif isinstance(optimize_columns_cfg, (list, tuple)):
                selected_cols = [
                    str(c).strip() for c in optimize_columns_cfg if str(c).strip()
                ]
            else:
                selected_cols = []
            if not selected_cols:
                return False, "优化列配置 optimize_columns 为空或非法", {}
            # 解析 x0 的首行
            if isinstance(x0, pd.DataFrame) and len(x0) > 0:
                x0_row = x0.iloc[0]
            elif (
                isinstance(x0, dict)
                and "data" in x0
                and isinstance(x0["data"], pd.DataFrame)
                and len(x0["data"]) > 0
            ):
                x0_row = x0["data"].iloc[0]
            else:
                return (
                    False,
                    "配置了 optimize_columns 时必须提供 x0（DataFrame或携带DataFrame的dict）以固定非优化列",
                    {},
                )
            # 校验选定列是否都在 bounds 中（不裁剪 bounds）
            bounds_columns = {str(b.get("column")) for b in bounds_cfg}
            missing = [c for c in selected_cols if c not in bounds_columns]
            if missing:
                return (
                    False,
                    f"optimize_columns 中的列未在 bounds 中找到: {missing}",
                    {},
                )
            selected_set = set(selected_cols)
            self.log(f"SLSQP优化列: {selected_cols}（其它列按 x0 固定参与模型评估）")

        var_names = [str(b.get("column")) for b in bounds_cfg]
        lower_bounds: List[float] = []
        upper_bounds: List[float] = []
        for b in bounds_cfg:
            lb = b.get("lower")
            ub = b.get("upper")
            lb = -1e9 if lb is None else float(lb)
            ub = 1e9 if ub is None else float(ub)
            if lb > ub:
                lb, ub = ub, lb
            lower_bounds.append(lb)
            upper_bounds.append(ub)
        scipy_bounds = list(zip(lower_bounds, upper_bounds))

        x0 = self._infer_initial_guess(
            input_data.get("x0"), var_names, lower_bounds, upper_bounds
        )
        model = input_data.get("model")
        rng = np.random.default_rng(seed)

        def eval_model_outputs(x_vec: List[float]) -> Dict[str, float]:
            ctx: Dict[str, float] = {}
            if model is None:
                return ctx
            try:
                # 未选列用 x0 覆盖，确保模型预测用完整行
                x_eff = list(x_vec)
                if selected_set:
                    for i, n in enumerate(var_names):
                        if n not in selected_set:
                            try:
                                x_eff[i] = float(x0_row[n])
                            except Exception:
                                pass
                base_df = self._build_single_row_df(
                    input_data.get("x0"),
                    var_names,
                    x_eff,
                    require_full_schema=bool(selected_set),
                )
                if hasattr(model, "predict"):
                    y_pred = model.predict(base_df)
                    if isinstance(y_pred, (list, tuple, np.ndarray)):
                        arr = np.array(y_pred)
                        if arr.ndim == 1:
                            arr = arr.reshape(1, -1)
                        for k in range(arr.shape[1]):
                            ctx[f"y{k}"] = float(arr[0, k])
                    elif isinstance(y_pred, pd.DataFrame):
                        for k in y_pred.columns:
                            try:
                                ctx[str(k)] = float(y_pred.iloc[0][k])
                            except Exception:
                                pass
                    elif isinstance(y_pred, dict):
                        for k, v in y_pred.items():
                            try:
                                ctx[str(k)] = float(
                                    v[0]
                                    if isinstance(v, (list, tuple, np.ndarray))
                                    else v
                                )
                            except Exception:
                                pass
                return ctx
            except Exception as e:
                self.log(f"模型预测失败，忽略模型输出: {e}", level="warning")
                return ctx

        def build_env(x_vec: List[float]) -> Dict[str, Any]:
            env: Dict[str, Any] = {
                "x": x_vec,
                "np": np,
                "min": min,
                "max": max,
                "where": np.where,
                "abs": np.abs,
                "sqrt": np.sqrt,
                "exp": np.exp,
                "log": np.log,
                "pi": np.pi,
                "e": np.e,
                "rng": rng,
                "print": print,
            }
            # 构造有效向量 x_eff：未选列用 x0 值
            x_eff = list(x_vec)
            if selected_set:
                for i, name in enumerate(var_names):
                    if name not in selected_set:
                        try:
                            x_eff[i] = float(x0_row[name])
                        except Exception:
                            pass
            for i, name in enumerate(var_names):
                env[f"x{i}"] = x_eff[i]
                env[name] = x_eff[i]
            env.update(eval_model_outputs(x_eff))
            return env

        def safe_eval(expr: str, env: Dict[str, Any]) -> float:
            try:
                exec = eval(expr, {"__builtins__": {}}, env)
                return float(exec)
            except Exception as e:
                raise RuntimeError(f"表达式评估失败: {e}")

        slsqp_constraints: List[Dict[str, Any]] = []
        for c in constraints_cfg:
            func = c.get("func")
            lb = c.get("lb", None)
            ub = c.get("ub", None)
            if not func:
                continue
            if lb is not None:
                slsqp_constraints.append(
                    {
                        "type": "ineq",
                        "fun": lambda x, fe=func: safe_eval(fe, build_env(x))
                        - float(lb),
                    }
                )
            if ub is not None:
                slsqp_constraints.append(
                    {
                        "type": "ineq",
                        "fun": lambda x, fe=func: float(ub)
                        - safe_eval(fe, build_env(x)),
                    }
                )

        def objective_no_penalty(x_vec: List[float]) -> float:
            env = build_env(x_vec)
            try:
                return safe_eval(objective_expr, env)
            except Exception:
                return 1e12

        res = minimize(
            objective_no_penalty,
            x0=np.array(x0, dtype=float),
            bounds=scipy_bounds,
            method="SLSQP",
            constraints=slsqp_constraints if slsqp_constraints else (),
            options={
                "ftol": tol,
                "maxiter": maxiter,
                "disp": True,  # 打印结束总结
                "iprint": 2,
                # "eps": 1e-5,
            },
        )

        best_x = res.x.tolist()
        best_env = build_env(best_x)
        try:
            best_obj = safe_eval(objective_expr, best_env)
        except Exception:
            best_obj = float(res.fun)
        meta = {
            "success": bool(res.success),
            "message": str(res.message),
            "iterations": int(res.nit if hasattr(res, "nit") else -1),
            "status": int(res.status if hasattr(res, "status") else -1),
        }
        # 输出与评估一致：未选列用 x0 值覆盖
        best_x_eff = list(best_x)
        if selected_set:
            for i, name in enumerate(var_names):
                if name not in selected_set:
                    try:
                        best_x_eff[i] = float(x0_row[name])
                    except Exception:
                        pass
        df_row = {name: best_x_eff[i] for i, name in enumerate(var_names)}
        # df_row.update({"objective": best_obj, **meta})
        df = pd.DataFrame([df_row])
        output_data = {
            "result": df,
            "columns": [str(c) for c in df.columns],
            "shape": list(df.shape),
            "dtypes": {str(col): str(dtype) for col, dtype in df.dtypes.items()},
        }
        saved = self.save_outputs(output_data)
        return True, "SLSQP优化完成", saved

    def _execute_pso(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """使用 PySwarms 库实现粒子群优化（PSO）"""

        try:
            import pyswarms as ps
        except Exception:
            return (
                False,
                "未安装 PySwarms，请在 backend/requirements.txt 添加 pyswarms 并安装",
                {},
            )

        objective_expr = self.get_config_value("objective_function")
        bounds_cfg = self.get_config_value("bounds", [])
        constraints_cfg = self.get_config_value("constraints", []) or []
        ftol = float(self.get_config_value("tol", 1e-6))
        ftol_iter = int(self.get_config_value("ftol_iter", 10))
        oh_strategy = self.get_config_value(
            "oh_strategy", None
        )  # 越界处理策略，默认None 选项reposition、random
        seed = int(self.get_config_value("seed", 42))
        maxiter = int(self.get_config_value("maxiter", 200))
        swarm_size = int(
            self.get_config_value("swarm_size", self.get_config_value("popsize", 30))
        )
        c1 = float(self.get_config_value("c1", 1.49618))
        c2 = float(self.get_config_value("c2", 1.49618))
        w = float(self.get_config_value("w", 0.7298))

        if not objective_expr:
            return False, "缺少目标函数配置 objective_function", {}
        if not bounds_cfg or not isinstance(bounds_cfg, list):
            return False, "缺少或非法的变量边界配置 bounds", {}

        # 处理 optimize_columns 配置
        init_pos = input_data.get("init_pos", None)
        # 优化所有列
        var_names = [str(b.get("column")) for b in bounds_cfg]
        lower_bounds: List[float] = []
        upper_bounds: List[float] = []
        for b in bounds_cfg:
            lb = b.get("lower")
            ub = b.get("upper")
            lb = -1e9 if lb is None else float(lb)
            ub = 1e9 if ub is None else float(ub)
            if lb > ub:
                lb, ub = ub, lb
            lower_bounds.append(lb)
            upper_bounds.append(ub)
        pso_bounds = (np.array(lower_bounds), np.array(upper_bounds))

        model = input_data.get("model")
        rng = np.random.default_rng(seed)

        def eval_model_outputs(x_vec: List[float]) -> Dict[str, float]:
            ctx: Dict[str, float] = {}
            if model is None:
                return ctx
            try:
                if hasattr(model, "predict"):
                    # 全变量优化：直接使用x_vec构建DataFrame
                    data = {var_names[i]: x_vec[i] for i in range(len(var_names))}
                    input_df = pd.DataFrame([data])
                    y_pred = model.predict(input_df)
                    if isinstance(y_pred, (list, tuple, np.ndarray)):
                        arr = np.array(y_pred)
                        if arr.ndim == 1:
                            arr = arr.reshape(1, -1)
                        for k in range(arr.shape[1]):
                            ctx[f"y{k}"] = float(arr[0, k])
                return ctx
            except Exception as e:
                self.log(f"模型预测失败，忽略模型输出: {e}", level="warning")
                return ctx

        def build_env(x_vec: List[float]) -> Dict[str, Any]:
            env: Dict[str, Any] = {
                "np": np,
                "min": min,
                "max": max,
                "where": np.where,
                "abs": np.abs,
                "sqrt": np.sqrt,
                "exp": np.exp,
                "log": np.log,
                "pi": np.pi,
                "e": np.e,
                "rng": rng,
            }
            # 全变量优化：直接使用x_vec
            env["x"] = x_vec
            for i, name in enumerate(var_names):
                env[f"x{i}"] = x_vec[i]
                env[name] = x_vec[i]

            # 模型输出 y0、y1、...
            env.update(eval_model_outputs(x_vec))
            return env

        def safe_eval(expr: str, env: Dict[str, Any]) -> float:
            try:
                return float(eval(expr, {"__builtins__": {}}, env))
            except Exception as e:
                raise RuntimeError(f"表达式评估失败: {e}")

        def constraint_penalty(x_vec: List[float]) -> float:
            if not constraints_cfg:
                return 0.0
            pen = 0.0
            env = build_env(x_vec)
            for c in constraints_cfg:
                func = c.get("func")
                lb = c.get("lb", None)
                ub = c.get("ub", None)
                if not func:
                    continue
                try:
                    val = safe_eval(func, env)
                    if lb is not None:
                        pen += max(0.0, float(lb) - val)
                    if ub is not None:
                        pen += max(0.0, val - float(ub))
                except Exception:
                    pen += 1e9
            return pen

        penalty_weight = 1e6

        def objective_function(swarm):
            """PSO目标函数，接受整个粒子群"""
            n_particles = swarm.shape[0]
            costs = np.zeros(n_particles)

            for i in range(n_particles):
                x_vec = swarm[i].tolist()
                # 对于部分变量优化，每个粒子使用对应的初始位置行
                env = build_env(x_vec)
                try:
                    val = safe_eval(objective_expr, env)
                except Exception:
                    val = 1e12
                pen = constraint_penalty(x_vec)
                costs[i] = val + penalty_weight * pen

            return costs

        # 配置PSO优化器选项
        options = {"c1": c1, "c2": c2, "w": w}

        # 如果指定了越界处理策略
        if oh_strategy:
            options["oh_strategy"] = oh_strategy

        # 创建PSO优化器
        # 如果提供了初始位置，调整群体大小以匹配初始位置的粒子数量
        actual_swarm_size = (
            len(init_pos.to_numpy())
            if isinstance(init_pos, pd.DataFrame)
            else swarm_size
        )

        optimizer = ps.single.GlobalBestPSO(
            n_particles=actual_swarm_size,
            dimensions=len(var_names),
            options=options,
            bounds=pso_bounds,
            init_pos=(
                init_pos.to_numpy() if isinstance(init_pos, pd.DataFrame) else None
            ),
            ftol=ftol,
            ftol_iter=ftol_iter,
        )

        # 执行优化
        try:
            best_cost, best_pos = optimizer.optimize(
                objective_function, iters=maxiter, verbose=True
            )
        except Exception as e:
            return False, f"PSO优化执行失败: {str(e)}", {}

        # 处理结果
        best_x = best_pos.tolist()
        best_env = build_env(best_x)
        try:
            best_obj = safe_eval(objective_expr, best_env)
        except Exception:
            best_obj = float(best_cost)

        meta = {
            "success": True,
            "best_cost": float(best_cost),
            "iterations": maxiter,
            "swarm_size": actual_swarm_size,
        }

        # 优化所有列
        df_row = {name: best_x[i] for i, name in enumerate(var_names)}
        df = pd.DataFrame([df_row])

        output_data = {
            "result": df,
            "columns": [str(c) for c in df.columns],
            "shape": list(df.shape),
            "dtypes": {str(col): str(dtype) for col, dtype in df.dtypes.items()},
            "execution_log": f"PSO完成: best_cost={meta['best_cost']:.6f}, iterations={meta['iterations']}, swarm_size={meta['swarm_size']}",
        }

        saved = self.save_outputs(output_data)
        return True, "粒子群优化完成", saved

    def _execute_gwo(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """使用 mealpy 库实现灰狼优化（GWO）"""

        try:
            from mealpy import GWO, FloatVar
        except Exception:
            return (
                False,
                "未安装 mealpy，请在 backend/requirements.txt 添加 mealpy 并安装",
                {},
            )

        objective_expr = self.get_config_value("objective_function")
        bounds_cfg = self.get_config_value("bounds", [])
        constraints_cfg = self.get_config_value("constraints", []) or []
        seed = int(self.get_config_value("seed", 42))
        epoch = int(self.get_config_value("epoch", 200))
        n_wolves = int(self.get_config_value("n_wolves", 30))
        max_early_stop = int(self.get_config_value("max_early_stop", 10))
        epsilon = float(self.get_config_value("epsilon", 1e-5))
        integrality = self.get_config_value("integrality", [])

        if not objective_expr:
            return False, "缺少目标函数配置 objective_function", {}
        if not bounds_cfg or not isinstance(bounds_cfg, list):
            return False, "缺少或非法的变量边界配置 bounds", {}

        # 处理初始种群
        init_pos = input_data.get("init_pos", None)
        var_names = [str(b.get("column")) for b in bounds_cfg]

        # 构建边界
        lower_bounds: List[float] = []
        upper_bounds: List[float] = []
        for b in bounds_cfg:
            lb = b.get("lower")
            ub = b.get("upper")
            lb = -1e9 if lb is None else float(lb)
            ub = 1e9 if ub is None else float(ub)
            if lb > ub:
                lb, ub = ub, lb
            lower_bounds.append(lb)
            upper_bounds.append(ub)

        # 处理初始位置和种群大小
        if isinstance(init_pos, pd.DataFrame) and len(init_pos) > 0:
            # 将DataFrame转换为numpy数组
            init_positions_array = init_pos[var_names].values
            # 使用初始位置的行数作为种群大小，确保在mealpy要求的范围内[5, 10000]
            actual_n_wolves = max(5, min(10000, len(init_positions_array)))
            optimization_dimensions = len(var_names)
        else:
            init_positions_array = None
            # 确保种群大小在mealpy要求的范围内[5, 10000]
            actual_n_wolves = max(5, min(10000, n_wolves))
            optimization_dimensions = len(var_names)

        model = input_data.get("model")
        rng = np.random.default_rng(seed)

        def eval_model_outputs(x_vec: List[float]) -> Dict[str, Any]:
            """评估模型输出"""
            if model is None:
                return {}
            try:
                # 构建完整的输入DataFrame
                if isinstance(init_pos, pd.DataFrame) and len(init_pos) > 0:
                    # 部分变量优化：使用init_pos的第一行作为基础，更新优化变量
                    base_row = init_pos.iloc[0].copy()
                    for i, var_name in enumerate(var_names):
                        base_row[var_name] = x_vec[i]
                    input_df = pd.DataFrame([base_row])
                else:
                    # 全变量优化：直接使用x_vec构建DataFrame
                    input_df = pd.DataFrame(
                        [{var_names[i]: x_vec[i] for i in range(len(var_names))}]
                    )

                pred = model.predict(input_df)
                if isinstance(pred, np.ndarray):
                    if pred.ndim == 1:
                        pred = pred.reshape(1, -1)
                    result = {}
                    for j in range(pred.shape[1]):
                        result[f"y{j}"] = float(pred[0, j])
                    return result
                elif isinstance(pred, (dict, pd.DataFrame)):
                    if isinstance(pred, pd.DataFrame):
                        pred = pred.iloc[0].to_dict()
                    return {str(k): float(v) for k, v in pred.items()}
                else:
                    return {"y0": float(pred)}
            except Exception as e:
                self.log(f"模型预测失败: {e}", level="warning")
                return {}

        def build_env(x_vec: List[float]) -> Dict[str, Any]:
            """构建表达式评估环境"""
            env = {
                "x": x_vec,
                "min": min,
                "max": max,
                "abs": abs,
                "np": np,
                "sum": sum,
                "len": len,
            }
            # 添加变量别名 x0, x1, ...
            for i, val in enumerate(x_vec):
                env[f"x{i}"] = val
            # 添加列名变量
            for i, name in enumerate(var_names):
                env[name] = x_vec[i]
            # 添加模型输出
            model_outputs = eval_model_outputs(x_vec)
            env.update(model_outputs)
            return env

        def safe_eval(expr: str, env: Dict[str, Any]) -> float:
            try:
                result = eval(expr, {"__builtins__": {}}, env)
                return float(result)
            except Exception as e:
                raise RuntimeError(f"表达式评估失败: {e}")

        def constraint_penalty(x_vec: List[float]) -> float:
            """计算约束违反的罚项"""
            penalty = 0.0
            env = build_env(x_vec)
            for c in constraints_cfg:
                func = c.get("func")
                lb = c.get("lb", None)
                ub = c.get("ub", None)
                if not func:
                    continue
                try:
                    val = safe_eval(func, env)
                    if lb is not None and val < lb:
                        penalty += (lb - val) ** 2
                    if ub is not None and val > ub:
                        penalty += (val - ub) ** 2
                except Exception:
                    penalty += 1e6
            return penalty

        penalty_weight = 1e6

        def objective_function(solution):
            """GWO目标函数"""
            x_vec = solution.tolist()
            env = build_env(x_vec)
            try:
                val = safe_eval(objective_expr, env)
            except Exception:
                val = 1e12
            pen = constraint_penalty(x_vec)
            return val + penalty_weight * pen

        # 创建问题定义
        problem = {
            "bounds": FloatVar(lb=lower_bounds, ub=upper_bounds),
            "minmax": "min",
            "obj_func": objective_function,
        }

        # 创建GWO优化器
        optimizer = GWO.OriginalGWO(epoch=epoch, pop_size=actual_n_wolves)

        # 设置随机种子
        np.random.seed(seed)
        term_dict = {"max_early_stop": max_early_stop, "epsilon": epsilon}

        # 执行优化
        try:
            if init_positions_array is not None:
                # 使用初始位置
                best_agent = optimizer.solve(
                    problem,
                    starting_solutions=init_positions_array,
                    termination=term_dict,
                )
            else:
                best_agent = optimizer.solve(problem, termination=term_dict)
        except Exception as e:
            return False, f"GWO优化执行失败: {str(e)}", {}

        # 处理结果
        best_position = best_agent.solution
        best_fitness = best_agent.target.fitness
        best_x = best_position.tolist()
        best_env = build_env(best_x)
        try:
            best_obj = safe_eval(objective_expr, best_env)
        except Exception:
            best_obj = float(best_fitness)

        meta = {
            "success": True,
            "best_fitness": float(best_fitness),
            "epochs": epoch,
            "n_wolves": actual_n_wolves,
        }

        # 构建结果DataFrame
        df_row = {name: best_x[i] for i, name in enumerate(var_names)}
        df = pd.DataFrame([df_row])

        output_data = {
            "result": df,
            "columns": [str(c) for c in df.columns],
            "shape": list(df.shape),
            "dtypes": {str(col): str(dtype) for col, dtype in df.dtypes.items()},
            "execution_log": f"GWO完成: best_fitness={meta['best_fitness']:.6f}, epochs={meta['epochs']}, n_wolves={meta['n_wolves']}",
        }

        saved = self.save_outputs(output_data)
        return True, "灰狼优化完成", saved

    def _execute_woa(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """使用 mealpy 库实现鲸鱼优化（WOA）"""

        try:
            from mealpy import WOA, FloatVar
        except Exception:
            return (
                False,
                "未安装 mealpy，请在 backend/requirements.txt 添加 mealpy 并安装",
                {},
            )

        objective_expr = self.get_config_value("objective_function")
        bounds_cfg = self.get_config_value("bounds", [])
        constraints_cfg = self.get_config_value("constraints", []) or []
        seed = int(self.get_config_value("seed", 42))
        epoch = int(self.get_config_value("epoch", 200))
        n_whales = int(self.get_config_value("n_whales", 30))
        max_early_stop = int(self.get_config_value("max_early_stop", 10))
        epsilon = float(self.get_config_value("epsilon", 1e-5))
        integrality = self.get_config_value("integrality", [])

        if not objective_expr:
            return False, "缺少目标函数配置 objective_function", {}
        if not bounds_cfg or not isinstance(bounds_cfg, list):
            return False, "缺少或非法的变量边界配置 bounds", {}

        # 处理初始种群
        init_pos = input_data.get("init_pos", None)
        var_names = [str(b.get("column")) for b in bounds_cfg]

        # 构建边界
        lower_bounds: List[float] = []
        upper_bounds: List[float] = []
        for b in bounds_cfg:
            lb = b.get("lower")
            ub = b.get("upper")
            lb = -1e9 if lb is None else float(lb)
            ub = 1e9 if ub is None else float(ub)
            if lb > ub:
                lb, ub = ub, lb
            lower_bounds.append(lb)
            upper_bounds.append(ub)

        # 处理初始位置和种群大小
        if isinstance(init_pos, pd.DataFrame) and len(init_pos) > 0:
            # 将DataFrame转换为numpy数组
            init_positions_array = init_pos[var_names].values
            # 使用初始位置的行数作为种群大小，确保在mealpy要求的范围内[5, 10000]
            actual_n_whales = max(5, min(10000, len(init_positions_array)))
            optimization_dimensions = len(var_names)
        else:
            init_positions_array = None
            # 确保种群大小在mealpy要求的范围内[5, 10000]
            actual_n_whales = max(5, min(10000, n_whales))
            optimization_dimensions = len(var_names)

        model = input_data.get("model")
        rng = np.random.default_rng(seed)

        def eval_model_outputs(x_vec: List[float]) -> Dict[str, Any]:
            """评估模型输出"""
            if model is None:
                return {}
            try:
                # 构建完整的输入DataFrame
                if isinstance(init_pos, pd.DataFrame) and len(init_pos) > 0:
                    # 部分变量优化：使用init_pos的第一行作为基础，更新优化变量
                    base_row = init_pos.iloc[0].copy()
                    for i, var_name in enumerate(var_names):
                        base_row[var_name] = x_vec[i]
                    input_df = pd.DataFrame([base_row])
                else:
                    # 全变量优化：直接使用x_vec构建DataFrame
                    input_df = pd.DataFrame(
                        [{var_names[i]: x_vec[i] for i in range(len(var_names))}]
                    )

                pred = model.predict(input_df)
                if isinstance(pred, np.ndarray):
                    if pred.ndim == 1:
                        pred = pred.reshape(1, -1)
                    result = {}
                    for j in range(pred.shape[1]):
                        result[f"y{j}"] = float(pred[0, j])
                    return result
                elif isinstance(pred, (dict, pd.DataFrame)):
                    if isinstance(pred, pd.DataFrame):
                        pred = pred.iloc[0].to_dict()
                    return {str(k): float(v) for k, v in pred.items()}
                else:
                    return {"y0": float(pred)}
            except Exception as e:
                self.log(f"模型预测失败: {e}", level="warning")
                return {}

        def build_env(x_vec: List[float]) -> Dict[str, Any]:
            """构建表达式评估环境"""
            env = {
                "x": x_vec,
                "min": min,
                "max": max,
                "abs": abs,
                "np": np,
                "sum": sum,
                "len": len,
            }
            # 添加变量别名 x0, x1, ...
            for i, val in enumerate(x_vec):
                env[f"x{i}"] = val
            # 添加列名变量
            for i, name in enumerate(var_names):
                env[name] = x_vec[i]
            # 添加模型输出
            model_outputs = eval_model_outputs(x_vec)
            env.update(model_outputs)
            return env

        def safe_eval(expr: str, env: Dict[str, Any]) -> float:
            try:
                result = eval(expr, {"__builtins__": {}}, env)
                return float(result)
            except Exception as e:
                raise RuntimeError(f"表达式评估失败: {e}")

        def constraint_penalty(x_vec: List[float]) -> float:
            """计算约束违反的罚项"""
            penalty = 0.0
            env = build_env(x_vec)
            for c in constraints_cfg:
                func = c.get("func")
                lb = c.get("lb", None)
                ub = c.get("ub", None)
                if not func:
                    continue
                try:
                    val = safe_eval(func, env)
                    if lb is not None and val < lb:
                        penalty += (lb - val) ** 2
                    if ub is not None and val > ub:
                        penalty += (val - ub) ** 2
                except Exception:
                    penalty += 1e6
            return penalty

        penalty_weight = 1e6

        def objective_function(solution):
            """WOA目标函数"""
            x_vec = solution.tolist()
            env = build_env(x_vec)
            try:
                val = safe_eval(objective_expr, env)
            except Exception:
                val = 1e12
            pen = constraint_penalty(x_vec)
            return val + penalty_weight * pen

        # 创建问题定义
        problem = {
            "bounds": FloatVar(lb=lower_bounds, ub=upper_bounds),
            "minmax": "min",
            "obj_func": objective_function,
        }

        # 创建WOA优化器
        optimizer = WOA.OriginalWOA(epoch=epoch, pop_size=actual_n_whales)

        # 设置随机种子
        np.random.seed(seed)
        term_dict = {"max_early_stop": max_early_stop, "epsilon": epsilon}
        # 执行优化
        try:
            if init_positions_array is not None:
                # 使用初始位置
                best_agent = optimizer.solve(
                    problem,
                    starting_solutions=init_positions_array,
                    termination=term_dict,
                )
            else:
                best_agent = optimizer.solve(problem, termination=term_dict)
        except Exception as e:
            return False, f"WOA优化执行失败: {str(e)}", {}

        # 处理结果
        best_position = best_agent.solution
        best_fitness = best_agent.target.fitness
        best_x = best_position.tolist()
        best_env = build_env(best_x)
        try:
            best_obj = safe_eval(objective_expr, best_env)
        except Exception:
            best_obj = float(best_fitness)

        meta = {
            "success": True,
            "best_fitness": float(best_fitness),
            "epochs": epoch,
            "n_whales": actual_n_whales,
        }

        # 构建结果DataFrame
        df_row = {name: best_x[i] for i, name in enumerate(var_names)}
        df = pd.DataFrame([df_row])

        output_data = {
            "result": df,
            "columns": [str(c) for c in df.columns],
            "shape": list(df.shape),
            "dtypes": {str(col): str(dtype) for col, dtype in df.dtypes.items()},
            "execution_log": f"WOA完成: best_fitness={meta['best_fitness']:.6f}, epochs={meta['epochs']}, n_whales={meta['n_whales']}",
        }

        saved = self.save_outputs(output_data)
        return True, "鲸鱼优化完成", saved

    def _execute_hho(
        self, input_data: Dict[str, Any]
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """使用 mealpy 库实现哈里斯鹰优化（HHO）"""

        try:
            from mealpy import HHO
        except Exception:
            return (
                False,
                "未安装 mealpy，请在 backend/requirements.txt 添加 mealpy 并安装",
                {},
            )

        objective_expr = self.get_config_value("objective_function")
        bounds_cfg = self.get_config_value("bounds", [])
        constraints_cfg = self.get_config_value("constraints", []) or []
        epoch = int(self.get_config_value("epoch", 100))
        n_hawks = int(self.get_config_value("n_hawks", 30))
        max_early_stop = int(self.get_config_value("max_early_stop", 10))
        epsilon = float(self.get_config_value("epsilon", 1e-6))
        seed = int(self.get_config_value("seed", 42))

        if not objective_expr:
            return False, "缺少目标函数配置 objective_function", {}
        if not bounds_cfg or not isinstance(bounds_cfg, list):
            return False, "缺少或非法的变量边界配置 bounds", {}

        # 处理变量边界
        init_pos = input_data.get("init_pos", None)
        var_names = [str(b.get("column")) for b in bounds_cfg]
        lower_bounds: List[float] = []
        upper_bounds: List[float] = []
        for b in bounds_cfg:
            lb = b.get("lower")
            ub = b.get("upper")
            lb = -1e9 if lb is None else float(lb)
            ub = 1e9 if ub is None else float(ub)
            if lb > ub:
                lb, ub = ub, lb
            lower_bounds.append(lb)
            upper_bounds.append(ub)

        model = input_data.get("model")
        rng = np.random.default_rng(seed)

        def eval_model_outputs(x_vec: List[float]) -> Dict[str, float]:
            ctx: Dict[str, float] = {}
            if model is None:
                return ctx
            try:
                if hasattr(model, "predict"):
                    data = {var_names[i]: x_vec[i] for i in range(len(var_names))}
                    input_df = pd.DataFrame([data])
                    y_pred = model.predict(input_df)
                    if isinstance(y_pred, (list, tuple, np.ndarray)):
                        arr = np.array(y_pred)
                        if arr.ndim == 1:
                            arr = arr.reshape(1, -1)
                        for k in range(arr.shape[1]):
                            ctx[f"y{k}"] = float(arr[0, k])
                return ctx
            except Exception as e:
                self.log(f"模型预测失败，忽略模型输出: {e}", level="warning")
                return ctx

        def build_env(x_vec: List[float]) -> Dict[str, Any]:
            env: Dict[str, Any] = {
                "np": np,
                "min": min,
                "max": max,
                "where": np.where,
                "abs": np.abs,
                "sqrt": np.sqrt,
                "exp": np.exp,
                "log": np.log,
                "pi": np.pi,
                "e": np.e,
                "rng": rng,
            }
            env["x"] = x_vec
            for i, name in enumerate(var_names):
                env[f"x{i}"] = x_vec[i]
                env[name] = x_vec[i]

            env.update(eval_model_outputs(x_vec))
            return env

        def safe_eval(expr: str, env: Dict[str, Any]) -> float:
            try:
                return float(eval(expr, {"__builtins__": {}}, env))
            except Exception as e:
                raise RuntimeError(f"表达式评估失败: {e}")

        def constraint_penalty(x_vec: List[float]) -> float:
            if not constraints_cfg:
                return 0.0
            pen = 0.0
            env = build_env(x_vec)
            for c in constraints_cfg:
                func = c.get("func")
                lb = c.get("lb", None)
                ub = c.get("ub", None)
                if not func:
                    continue
                try:
                    val = safe_eval(func, env)
                    if lb is not None:
                        pen += max(0.0, float(lb) - val)
                    if ub is not None:
                        pen += max(0.0, val - float(ub))
                except Exception:
                    pen += 1e9
            return pen

        penalty_weight = 1e6

        def objective_function(solution):
            """HHO目标函数"""
            x_vec = solution.tolist()
            env = build_env(x_vec)
            try:
                val = safe_eval(objective_expr, env)
            except Exception:
                val = 1e12
            pen = constraint_penalty(x_vec)
            return val + penalty_weight * pen

        # 创建问题定义
        from mealpy import FloatVar

        problem = {
            "bounds": FloatVar(lb=lower_bounds, ub=upper_bounds),
            "minmax": "min",
            "obj_func": objective_function,
        }

        # 处理初始位置
        init_positions_array = None
        actual_n_hawks = n_hawks
        if isinstance(init_pos, pd.DataFrame) and not init_pos.empty:
            # 确保初始位置包含所有需要的列
            missing_cols = set(var_names) - set(init_pos.columns)
            if missing_cols:
                return (
                    False,
                    f"初始位置缺少列: {missing_cols}",
                    {},
                )
            init_positions_array = init_pos[var_names].to_numpy()
            actual_n_hawks = len(init_positions_array)

        # 创建HHO优化器
        optimizer = HHO.OriginalHHO(epoch=epoch, pop_size=actual_n_hawks)

        # 设置随机种子
        np.random.seed(seed)
        term_dict = {"max_early_stop": max_early_stop, "epsilon": epsilon}
        # 执行优化
        try:
            if init_positions_array is not None:
                # 使用初始位置
                best_agent = optimizer.solve(
                    problem,
                    starting_solutions=init_positions_array,
                    termination=term_dict,
                )
            else:
                best_agent = optimizer.solve(problem, termination=term_dict)
        except Exception as e:
            return False, f"HHO优化执行失败: {str(e)}", {}

        # 处理结果
        best_position = best_agent.solution
        best_fitness = best_agent.target.fitness
        best_x = best_position.tolist()
        best_env = build_env(best_x)
        try:
            best_obj = safe_eval(objective_expr, best_env)
        except Exception:
            best_obj = float(best_fitness)

        meta = {
            "success": True,
            "best_fitness": float(best_fitness),
            "epochs": epoch,
            "n_hawks": actual_n_hawks,
        }

        # 构建结果DataFrame
        df_row = {name: best_x[i] for i, name in enumerate(var_names)}
        df = pd.DataFrame([df_row])

        output_data = {
            "result": df,
            "columns": [str(c) for c in df.columns],
            "shape": list(df.shape),
            "dtypes": {str(col): str(dtype) for col, dtype in df.dtypes.items()},
            "execution_log": f"HHO完成: best_fitness={meta['best_fitness']:.6f}, epochs={meta['epochs']}, n_hawks={meta['n_hawks']}",
        }

        saved = self.save_outputs(output_data)
        return True, "哈里斯鹰优化完成", saved
