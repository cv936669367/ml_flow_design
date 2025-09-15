#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
预测节点执行器

处理各种预测和推理节点，包括模型预测、批量预测、实时预测等。
"""

import pandas as pd
import numpy as np
import joblib
import pickle
from sklearn.metrics import accuracy_score, mean_squared_error, r2_score
import logging
from typing import Dict, Any, Tuple, List, Union
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

from .base_executor import BaseNodeExecutor

logger = logging.getLogger(__name__)


class PredictionExecutor(BaseNodeExecutor):
    """
    预测节点执行器
    
    支持的节点类型：
    - model_prediction: 模型预测
    - batch_prediction: 批量预测
    - real_time_prediction: 实时预测
    - prediction_analysis: 预测分析
    - model_comparison: 模型比较
    - ensemble_prediction: 集成预测
    """
    
    def execute(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行预测节点
        
        Args:
            input_data: 输入数据
            
        Returns:
            (是否成功, 消息, 输出数据)
        """
        try:
            self.log(f"开始执行预测节点: {self.node_label} ({self.node_type})")
            
            # 准备输入数据（从MinIO加载大型对象）
            prepared_input = self.prepare_inputs(input_data)
            
            # 验证输入
            is_valid, errors = self.validate_inputs(prepared_input)
            if not is_valid:
                return False, f"输入验证失败: {'; '.join(errors)}", {}
            
            # 根据节点类型执行相应的预测逻辑
            if self.node_type == 'model_prediction':
                return self._execute_model_prediction(prepared_input)
            elif self.node_type == 'batch_prediction':
                return self._execute_batch_prediction(prepared_input)
            elif self.node_type == 'real_time_prediction':
                return self._execute_real_time_prediction(prepared_input)
            elif self.node_type == 'prediction_analysis':
                return self._execute_prediction_analysis(prepared_input)
            elif self.node_type == 'model_comparison':
                return self._execute_model_comparison(prepared_input)
            elif self.node_type == 'ensemble_prediction':
                return self._execute_ensemble_prediction(prepared_input)
            else:
                return False, f"不支持的预测类型: {self.node_type}", {}
                
        except Exception as e:
            error_msg = f"预测执行失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}
    
    def _execute_model_prediction(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行模型预测
        """
        try:
            # 获取输入数据
            model = input_data.get('model')
            X = input_data.get('x_data') or input_data.get('data')
            
            if model is None:
                return False, "缺少训练好的模型", {}
            
            if X is None:
                return False, "缺少预测数据", {}
            
            if not isinstance(X, pd.DataFrame):
                return False, "预测数据必须是DataFrame", {}
            
            # 获取配置参数
            predict_proba = self.get_config_value('predict_proba', False)
            confidence_threshold = float(self.get_config_value('confidence_threshold', 0.5))
            output_format = self.get_config_value('output_format', 'dataframe')
            
            self.log(f"开始模型预测，数据形状: {X.shape}")
            
            # 执行预测
            predictions = model.predict(X)
            
            # 准备输出数据
            output_data = {
                'predictions': predictions.tolist() if hasattr(predictions, 'tolist') else predictions,
                'prediction_info': {
                    'n_samples': X.shape[0],
                    'n_features': X.shape[1],
                    'model_type': type(model).__name__,
                    'prediction_time': datetime.now().isoformat(),
                    'has_probabilities': False
                }
            }
            
            # 如果是分类模型且需要概率预测
            probabilities = None
            if predict_proba and hasattr(model, 'predict_proba'):
                try:
                    probabilities = model.predict_proba(X)
                    output_data['probabilities'] = probabilities.tolist()
                    output_data['prediction_info']['has_probabilities'] = True
                    
                    # 获取类别标签
                    if hasattr(model, 'classes_'):
                        output_data['class_labels'] = model.classes_.tolist()
                    
                    # 计算置信度
                    max_probabilities = np.max(probabilities, axis=1)
                    output_data['confidence_scores'] = max_probabilities.tolist()
                    
                    # 基于置信度阈值过滤预测
                    high_confidence_mask = max_probabilities >= confidence_threshold
                    output_data['high_confidence_predictions'] = {
                        'mask': high_confidence_mask.tolist(),
                        'count': int(np.sum(high_confidence_mask)),
                        'percentage': float(np.mean(high_confidence_mask) * 100)
                    }
                    
                except Exception as e:
                    self.log(f"概率预测失败: {str(e)}", "warning")
                    output_data['prediction_info']['has_probabilities'] = False
            
            # 创建结果DataFrame
            if output_format == 'dataframe':
                result_df = X.copy()
                result_df['prediction'] = predictions
                
                if probabilities is not None:
                    # 添加概率列
                    if hasattr(model, 'classes_'):
                        for i, class_label in enumerate(model.classes_):
                            result_df[f'prob_{class_label}'] = probabilities[:, i]
                    else:
                        for i in range(probabilities.shape[1]):
                            result_df[f'prob_class_{i}'] = probabilities[:, i]
                    
                    # 添加置信度列
                    result_df['confidence'] = np.max(probabilities, axis=1)
                    result_df['high_confidence'] = np.max(probabilities, axis=1) >= confidence_threshold
                
                output_data['result_data'] = result_df
                output_data['columns'] = list(result_df.columns)
                output_data['shape'] = list(result_df.shape)
            
            # 计算预测统计
            if hasattr(predictions, 'dtype') and np.issubdtype(predictions.dtype, np.number):
                # 数值预测统计
                pred_stats = {
                    'mean': float(np.mean(predictions)),
                    'std': float(np.std(predictions)),
                    'min': float(np.min(predictions)),
                    'max': float(np.max(predictions)),
                    'median': float(np.median(predictions))
                }
                output_data['prediction_statistics'] = pred_stats
            else:
                # 分类预测统计
                unique_preds, counts = np.unique(predictions, return_counts=True)
                pred_stats = {
                    'unique_predictions': unique_preds.tolist(),
                    'prediction_counts': counts.tolist(),
                    'prediction_distribution': dict(zip(unique_preds.tolist(), counts.tolist()))
                }
                output_data['prediction_statistics'] = pred_stats
            
            self.log(f"模型预测完成，预测样本数: {len(predictions)}")
            
            # 保存输出数据
            saved_output = self.save_outputs(output_data)
            
            return True, f"模型预测成功，预测样本数: {len(predictions)}", saved_output
            
        except Exception as e:
            error_msg = f"模型预测失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}
    
    def _execute_batch_prediction(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行批量预测
        """
        try:
            # 获取输入数据
            model = input_data.get('model')
            X = input_data.get('x_data') or input_data.get('data')
            
            if model is None:
                return False, "缺少训练好的模型", {}
            
            if X is None:
                return False, "缺少预测数据", {}
            
            if not isinstance(X, pd.DataFrame):
                return False, "预测数据必须是DataFrame", {}
            
            # 获取配置参数
            batch_size = int(self.get_config_value('batch_size', 1000))
            save_intermediate = self.get_config_value('save_intermediate', False)
            
            self.log(f"开始批量预测，数据形状: {X.shape}，批次大小: {batch_size}")
            
            # 分批处理
            n_samples = len(X)
            n_batches = (n_samples + batch_size - 1) // batch_size
            
            all_predictions = []
            all_probabilities = [] if hasattr(model, 'predict_proba') else None
            batch_results = []
            
            for i in range(n_batches):
                start_idx = i * batch_size
                end_idx = min((i + 1) * batch_size, n_samples)
                
                batch_X = X.iloc[start_idx:end_idx]
                
                self.log(f"处理批次 {i+1}/{n_batches}: 样本 {start_idx}-{end_idx-1}")
                
                # 批次预测
                batch_predictions = model.predict(batch_X)
                all_predictions.extend(batch_predictions)
                
                # 批次概率预测
                batch_probabilities = None
                if all_probabilities is not None:
                    try:
                        batch_probabilities = model.predict_proba(batch_X)
                        all_probabilities.extend(batch_probabilities)
                    except:
                        all_probabilities = None
                
                # 保存中间结果
                if save_intermediate:
                    batch_result = {
                        'batch_id': i + 1,
                        'start_idx': start_idx,
                        'end_idx': end_idx,
                        'predictions': batch_predictions.tolist(),
                        'batch_size': len(batch_predictions)
                    }
                    
                    if batch_probabilities is not None:
                        batch_result['probabilities'] = batch_probabilities.tolist()
                    
                    batch_results.append(batch_result)
            
            # 合并所有预测结果
            predictions = np.array(all_predictions)
            probabilities = np.array(all_probabilities) if all_probabilities else None
            
            # 创建结果DataFrame
            result_df = X.copy()
            result_df['prediction'] = predictions
            
            if probabilities is not None:
                if hasattr(model, 'classes_'):
                    for i, class_label in enumerate(model.classes_):
                        result_df[f'prob_{class_label}'] = probabilities[:, i]
                else:
                    for i in range(probabilities.shape[1]):
                        result_df[f'prob_class_{i}'] = probabilities[:, i]
            
            self.log(f"批量预测完成，总样本数: {len(predictions)}，批次数: {n_batches}")
            
            # 准备输出数据
            output_data = {
                'predictions': predictions.tolist(),
                'result_data': result_df,
                'batch_info': {
                    'total_samples': n_samples,
                    'batch_size': batch_size,
                    'n_batches': n_batches,
                    'save_intermediate': save_intermediate,
                    'model_type': type(model).__name__,
                    'prediction_time': datetime.now().isoformat()
                }
            }
            
            if probabilities is not None:
                output_data['probabilities'] = probabilities.tolist()
                output_data['batch_info']['has_probabilities'] = True
                
                if hasattr(model, 'classes_'):
                    output_data['class_labels'] = model.classes_.tolist()
            else:
                output_data['batch_info']['has_probabilities'] = False
            
            if save_intermediate:
                output_data['batch_results'] = batch_results
            
            # 保存输出数据
            saved_output = self.save_outputs(output_data)
            
            return True, f"批量预测成功，处理{n_samples}个样本，{n_batches}个批次", saved_output
            
        except Exception as e:
            error_msg = f"批量预测失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}
    
    def _execute_prediction_analysis(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行预测分析
        """
        try:
            # 获取输入数据
            predictions = input_data.get('predictions')
            y_true = input_data.get('y_true') or input_data.get('y_data')
            probabilities = input_data.get('probabilities')
            
            if predictions is None:
                return False, "缺少预测结果", {}
            
            # 转换为numpy数组
            if isinstance(predictions, list):
                predictions = np.array(predictions)
            elif isinstance(predictions, pd.Series):
                predictions = predictions.values
            
            self.log(f"开始预测分析，预测样本数: {len(predictions)}")
            
            # 分析结果
            analysis = {
                'prediction_summary': {
                    'total_predictions': len(predictions),
                    'unique_predictions': len(np.unique(predictions)),
                    'prediction_distribution': {},
                    'analysis_time': datetime.now().isoformat()
                }
            }
            
            # 预测分布统计
            if np.issubdtype(predictions.dtype, np.number):
                # 数值预测分析
                analysis['prediction_summary'].update({
                    'mean': float(np.mean(predictions)),
                    'std': float(np.std(predictions)),
                    'min': float(np.min(predictions)),
                    'max': float(np.max(predictions)),
                    'median': float(np.median(predictions)),
                    'q25': float(np.percentile(predictions, 25)),
                    'q75': float(np.percentile(predictions, 75))
                })
            else:
                # 分类预测分析
                unique_preds, counts = np.unique(predictions, return_counts=True)
                distribution = dict(zip(unique_preds.tolist(), counts.tolist()))
                percentages = {k: (v / len(predictions)) * 100 for k, v in distribution.items()}
                
                analysis['prediction_summary']['prediction_distribution'] = distribution
                analysis['prediction_summary']['prediction_percentages'] = percentages
            
            # 如果有真实标签，计算性能指标
            if y_true is not None:
                if isinstance(y_true, list):
                    y_true = np.array(y_true)
                elif isinstance(y_true, pd.Series):
                    y_true = y_true.values
                
                self.log("计算预测性能指标")
                
                performance_metrics = {}
                
                if np.issubdtype(predictions.dtype, np.number) and np.issubdtype(y_true.dtype, np.number):
                    # 回归指标
                    performance_metrics.update({
                        'mse': float(mean_squared_error(y_true, predictions)),
                        'rmse': float(np.sqrt(mean_squared_error(y_true, predictions))),
                        'mae': float(np.mean(np.abs(y_true - predictions))),
                        'r2_score': float(r2_score(y_true, predictions))
                    })
                    
                    # 残差分析
                    residuals = y_true - predictions
                    performance_metrics['residual_analysis'] = {
                        'mean_residual': float(np.mean(residuals)),
                        'std_residual': float(np.std(residuals)),
                        'min_residual': float(np.min(residuals)),
                        'max_residual': float(np.max(residuals))
                    }
                    
                else:
                    # 分类指标
                    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
                    
                    performance_metrics.update({
                        'accuracy': float(accuracy_score(y_true, predictions))
                    })
                    
                    # 多分类平均指标
                    try:
                        avg_method = 'weighted' if len(np.unique(y_true)) > 2 else 'binary'
                        performance_metrics.update({
                            'precision': float(precision_score(y_true, predictions, average=avg_method, zero_division=0)),
                            'recall': float(recall_score(y_true, predictions, average=avg_method, zero_division=0)),
                            'f1_score': float(f1_score(y_true, predictions, average=avg_method, zero_division=0))
                        })
                    except:
                        pass
                    
                    # 混淆矩阵
                    try:
                        from sklearn.metrics import confusion_matrix
                        conf_matrix = confusion_matrix(y_true, predictions)
                        performance_metrics['confusion_matrix'] = conf_matrix.tolist()
                    except:
                        pass
                
                analysis['performance_metrics'] = performance_metrics
            
            # 概率分析（如果有）
            if probabilities is not None:
                if isinstance(probabilities, list):
                    probabilities = np.array(probabilities)
                
                prob_analysis = {
                    'n_classes': probabilities.shape[1] if len(probabilities.shape) > 1 else 1,
                    'mean_confidence': float(np.mean(np.max(probabilities, axis=1))),
                    'std_confidence': float(np.std(np.max(probabilities, axis=1))),
                    'min_confidence': float(np.min(np.max(probabilities, axis=1))),
                    'max_confidence': float(np.max(np.max(probabilities, axis=1)))
                }
                
                # 置信度分布
                confidence_scores = np.max(probabilities, axis=1)
                confidence_bins = [0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
                confidence_distribution = {}
                
                for i, threshold in enumerate(confidence_bins):
                    if i == 0:
                        count = np.sum(confidence_scores >= threshold)
                    else:
                        count = np.sum((confidence_scores >= confidence_bins[i-1]) & (confidence_scores < threshold))
                    
                    confidence_distribution[f">={threshold}"] = int(count)
                
                prob_analysis['confidence_distribution'] = confidence_distribution
                analysis['probability_analysis'] = prob_analysis
            
            self.log(f"预测分析完成")
            
            # 准备输出数据
            output_data = {
                'analysis': analysis,
                'predictions': predictions.tolist(),
                'analysis_info': {
                    'has_true_labels': y_true is not None,
                    'has_probabilities': probabilities is not None,
                    'prediction_type': 'regression' if np.issubdtype(predictions.dtype, np.number) else 'classification',
                    'analysis_time': datetime.now().isoformat()
                }
            }
            
            if y_true is not None:
                output_data['y_true'] = y_true.tolist()
            
            if probabilities is not None:
                output_data['probabilities'] = probabilities.tolist()
            
            # 保存输出数据
            saved_output = self.save_outputs(output_data)
            
            return True, f"预测分析完成，分析{len(predictions)}个预测结果", saved_output
            
        except Exception as e:
            error_msg = f"预测分析失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}
    
    def _execute_model_comparison(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行模型比较
        """
        try:
            # 获取输入数据
            models = input_data.get('models', [])
            X_test = input_data.get('x_test') or input_data.get('x_data')
            y_test = input_data.get('y_test') or input_data.get('y_data')
            
            if not models:
                return False, "缺少要比较的模型", {}
            
            if X_test is None or y_test is None:
                return False, "缺少测试数据", {}
            
            self.log(f"开始模型比较，模型数量: {len(models)}")
            
            # 比较结果
            comparison_results = []
            
            for i, model in enumerate(models):
                model_name = f"Model_{i+1}" if not hasattr(model, '__name__') else model.__name__
                
                try:
                    # 预测
                    y_pred = model.predict(X_test)
                    
                    # 计算指标
                    if np.issubdtype(y_test.dtype, np.number):
                        # 回归指标
                        metrics = {
                            'mse': float(mean_squared_error(y_test, y_pred)),
                            'rmse': float(np.sqrt(mean_squared_error(y_test, y_pred))),
                            'mae': float(np.mean(np.abs(y_test - y_pred))),
                            'r2_score': float(r2_score(y_test, y_pred))
                        }
                    else:
                        # 分类指标
                        from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
                        
                        metrics = {
                            'accuracy': float(accuracy_score(y_test, y_pred))
                        }
                        
                        try:
                            avg_method = 'weighted' if len(np.unique(y_test)) > 2 else 'binary'
                            metrics.update({
                                'precision': float(precision_score(y_test, y_pred, average=avg_method, zero_division=0)),
                                'recall': float(recall_score(y_test, y_pred, average=avg_method, zero_division=0)),
                                'f1_score': float(f1_score(y_test, y_pred, average=avg_method, zero_division=0))
                            })
                        except:
                            pass
                    
                    # 添加模型信息
                    model_result = {
                        'model_name': model_name,
                        'model_type': type(model).__name__,
                        'metrics': metrics,
                        'predictions': y_pred.tolist(),
                        'prediction_time': datetime.now().isoformat()
                    }
                    
                    # 概率预测（如果支持）
                    if hasattr(model, 'predict_proba'):
                        try:
                            y_proba = model.predict_proba(X_test)
                            model_result['probabilities'] = y_proba.tolist()
                            model_result['has_probabilities'] = True
                        except:
                            model_result['has_probabilities'] = False
                    else:
                        model_result['has_probabilities'] = False
                    
                    comparison_results.append(model_result)
                    
                except Exception as e:
                    self.log(f"模型 {model_name} 预测失败: {str(e)}", "warning")
                    comparison_results.append({
                        'model_name': model_name,
                        'model_type': type(model).__name__,
                        'error': str(e),
                        'status': 'failed'
                    })
            
            # 找出最佳模型
            successful_results = [r for r in comparison_results if 'error' not in r]
            
            if successful_results:
                # 根据主要指标排序
                if np.issubdtype(y_test.dtype, np.number):
                    # 回归：R²最高
                    best_model = max(successful_results, key=lambda x: x['metrics'].get('r2_score', -float('inf')))
                    ranking_metric = 'r2_score'
                else:
                    # 分类：准确率最高
                    best_model = max(successful_results, key=lambda x: x['metrics'].get('accuracy', 0))
                    ranking_metric = 'accuracy'
                
                # 排序所有成功的模型
                if ranking_metric in successful_results[0]['metrics']:
                    successful_results.sort(key=lambda x: x['metrics'][ranking_metric], reverse=True)
            else:
                best_model = None
                ranking_metric = None
            
            self.log(f"模型比较完成，成功比较{len(successful_results)}个模型")
            
            # 准备输出数据
            output_data = {
                'comparison_results': comparison_results,
                'best_model': best_model,
                'ranking_metric': ranking_metric,
                'comparison_info': {
                    'total_models': len(models),
                    'successful_models': len(successful_results),
                    'failed_models': len(models) - len(successful_results),
                    'test_samples': len(X_test),
                    'comparison_time': datetime.now().isoformat()
                }
            }
            
            # 保存输出数据
            saved_output = self.save_outputs(output_data)
            
            return True, f"模型比较成功，比较{len(models)}个模型", saved_output
            
        except Exception as e:
            error_msg = f"模型比较失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}
    
    def _execute_ensemble_prediction(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行集成预测
        """
        try:
            # 获取输入数据
            models = input_data.get('models', [])
            X = input_data.get('x_data') or input_data.get('data')
            
            if not models:
                return False, "缺少集成模型", {}
            
            if X is None:
                return False, "缺少预测数据", {}
            
            # 获取配置参数
            ensemble_method = self.get_config_value('ensemble_method', 'voting')
            weights = self.get_config_value('weights', [])
            
            self.log(f"开始集成预测，模型数量: {len(models)}，方法: {ensemble_method}")
            
            # 收集所有模型的预测结果
            all_predictions = []
            all_probabilities = []
            model_info = []
            
            for i, model in enumerate(models):
                try:
                    pred = model.predict(X)
                    all_predictions.append(pred)
                    
                    model_info.append({
                        'model_id': i,
                        'model_type': type(model).__name__,
                        'status': 'success'
                    })
                    
                    # 概率预测（如果支持）
                    if hasattr(model, 'predict_proba'):
                        try:
                            proba = model.predict_proba(X)
                            all_probabilities.append(proba)
                        except:
                            all_probabilities.append(None)
                    else:
                        all_probabilities.append(None)
                        
                except Exception as e:
                    self.log(f"模型 {i} 预测失败: {str(e)}", "warning")
                    model_info.append({
                        'model_id': i,
                        'model_type': type(model).__name__,
                        'status': 'failed',
                        'error': str(e)
                    })
            
            if not all_predictions:
                return False, "所有模型预测都失败了", {}
            
            # 执行集成
            if ensemble_method == 'voting':
                # 投票法
                if np.issubdtype(all_predictions[0].dtype, np.number):
                    # 回归：平均值
                    if weights and len(weights) == len(all_predictions):
                        ensemble_pred = np.average(all_predictions, axis=0, weights=weights)
                    else:
                        ensemble_pred = np.mean(all_predictions, axis=0)
                else:
                    # 分类：多数投票
                    from scipy import stats
                    ensemble_pred = stats.mode(all_predictions, axis=0)[0].flatten()
            
            elif ensemble_method == 'averaging':
                # 平均法（仅适用于回归或概率）
                if weights and len(weights) == len(all_predictions):
                    ensemble_pred = np.average(all_predictions, axis=0, weights=weights)
                else:
                    ensemble_pred = np.mean(all_predictions, axis=0)
            
            elif ensemble_method == 'weighted_voting':
                # 加权投票
                if not weights or len(weights) != len(all_predictions):
                    weights = [1.0] * len(all_predictions)
                
                if np.issubdtype(all_predictions[0].dtype, np.number):
                    ensemble_pred = np.average(all_predictions, axis=0, weights=weights)
                else:
                    # 加权投票需要特殊处理
                    ensemble_pred = np.mean(all_predictions, axis=0)  # 简化处理
            
            else:
                return False, f"不支持的集成方法: {ensemble_method}", {}
            
            # 集成概率预测
            ensemble_proba = None
            valid_probabilities = [p for p in all_probabilities if p is not None]
            
            if valid_probabilities:
                if weights and len(weights) == len(valid_probabilities):
                    ensemble_proba = np.average(valid_probabilities, axis=0, weights=weights[:len(valid_probabilities)])
                else:
                    ensemble_proba = np.mean(valid_probabilities, axis=0)
            
            # 创建结果DataFrame
            result_df = X.copy()
            result_df['ensemble_prediction'] = ensemble_pred
            
            # 添加各个模型的预测结果
            for i, pred in enumerate(all_predictions):
                result_df[f'model_{i}_prediction'] = pred
            
            if ensemble_proba is not None:
                for i in range(ensemble_proba.shape[1]):
                    result_df[f'ensemble_prob_class_{i}'] = ensemble_proba[:, i]
            
            self.log(f"集成预测完成，使用{len(all_predictions)}个模型")
            
            # 准备输出数据
            output_data = {
                'ensemble_predictions': ensemble_pred.tolist(),
                'individual_predictions': [pred.tolist() for pred in all_predictions],
                'result_data': result_df,
                'model_info': model_info,
                'ensemble_info': {
                    'method': ensemble_method,
                    'n_models': len(models),
                    'successful_models': len(all_predictions),
                    'weights': weights,
                    'has_probabilities': ensemble_proba is not None,
                    'prediction_time': datetime.now().isoformat()
                }
            }
            
            if ensemble_proba is not None:
                output_data['ensemble_probabilities'] = ensemble_proba.tolist()
            
            # 保存输出数据
            saved_output = self.save_outputs(output_data)
            
            return True, f"集成预测成功，使用{len(all_predictions)}个模型", saved_output
            
        except Exception as e:
            error_msg = f"集成预测失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}
    
    def _execute_real_time_prediction(self, input_data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """
        执行实时预测（单样本或小批量）
        """
        try:
            # 获取输入数据
            model = input_data.get('model')
            X = input_data.get('x_data') or input_data.get('data')
            
            if model is None:
                return False, "缺少训练好的模型", {}
            
            if X is None:
                return False, "缺少预测数据", {}
            
            # 确保是DataFrame格式
            if isinstance(X, dict):
                X = pd.DataFrame([X])
            elif isinstance(X, list) and len(X) > 0 and isinstance(X[0], dict):
                X = pd.DataFrame(X)
            elif not isinstance(X, pd.DataFrame):
                return False, "预测数据格式错误", {}
            
            # 获取配置参数
            return_confidence = self.get_config_value('return_confidence', True)
            confidence_threshold = float(self.get_config_value('confidence_threshold', 0.5))
            
            self.log(f"开始实时预测，样本数: {len(X)}")
            
            start_time = datetime.now()
            
            # 执行预测
            predictions = model.predict(X)
            
            # 概率预测
            probabilities = None
            confidence_scores = None
            
            if return_confidence and hasattr(model, 'predict_proba'):
                try:
                    probabilities = model.predict_proba(X)
                    confidence_scores = np.max(probabilities, axis=1)
                except:
                    pass
            
            end_time = datetime.now()
            prediction_time_ms = (end_time - start_time).total_seconds() * 1000
            
            # 准备结果
            results = []
            for i in range(len(X)):
                result = {
                    'sample_id': i,
                    'prediction': predictions[i].item() if hasattr(predictions[i], 'item') else predictions[i],
                    'input_features': X.iloc[i].to_dict()
                }
                
                if probabilities is not None:
                    result['probabilities'] = probabilities[i].tolist()
                    result['confidence'] = float(confidence_scores[i])
                    result['high_confidence'] = bool(confidence_scores[i] >= confidence_threshold)
                    
                    if hasattr(model, 'classes_'):
                        result['class_probabilities'] = dict(zip(
                            model.classes_.tolist(),
                            probabilities[i].tolist()
                        ))
                
                results.append(result)
            
            self.log(f"实时预测完成，耗时: {prediction_time_ms:.2f}ms")
            
            # 准备输出数据
            output_data = {
                'predictions': predictions.tolist(),
                'results': results,
                'performance': {
                    'prediction_time_ms': prediction_time_ms,
                    'samples_per_second': len(X) / (prediction_time_ms / 1000) if prediction_time_ms > 0 else 0,
                    'avg_time_per_sample_ms': prediction_time_ms / len(X) if len(X) > 0 else 0
                },
                'prediction_info': {
                    'model_type': type(model).__name__,
                    'n_samples': len(X),
                    'has_probabilities': probabilities is not None,
                    'confidence_threshold': confidence_threshold,
                    'prediction_time': end_time.isoformat()
                }
            }
            
            if probabilities is not None:
                output_data['probabilities'] = probabilities.tolist()
                output_data['confidence_scores'] = confidence_scores.tolist()
                
                if hasattr(model, 'classes_'):
                    output_data['class_labels'] = model.classes_.tolist()
            
            # 保存输出数据
            saved_output = self.save_outputs(output_data)
            
            return True, f"实时预测成功，处理{len(X)}个样本，耗时{prediction_time_ms:.2f}ms", saved_output
            
        except Exception as e:
            error_msg = f"实时预测失败: {str(e)}"
            self.log(error_msg, "error")
            return False, error_msg, {}