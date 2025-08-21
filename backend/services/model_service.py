import pandas as pd
import numpy as np
import os
import json
import uuid
import pickle
from datetime import datetime
import logging

# 机器学习模型
from sklearn.decomposition import PCA
from sklearn.cross_decomposition import PLSRegression
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.preprocessing import StandardScaler, LabelEncoder

# 时间序列模型
try:
    from statsmodels.tsa.arima.model import ARIMA
    from statsmodels.tsa.statespace.sarimax import SARIMAX
except ImportError:
    ARIMA = None
    SARIMAX = None

logger = logging.getLogger(__name__)

class ModelService:
    def __init__(self, model_dir='models', data_service=None):
        self.model_dir = model_dir
        self.data_service = data_service
        self.models = {}  # 内存中的模型缓存
        self.model_metadata = {}  # 模型元数据
        
        # 确保模型目录存在
        os.makedirs(model_dir, exist_ok=True)
        
        # 加载已存在的模型
        self._load_existing_models()
    
    def _load_existing_models(self):
        """加载已存在的模型"""
        try:
            metadata_file = os.path.join(self.model_dir, 'model_metadata.json')
            if os.path.exists(metadata_file):
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    self.model_metadata = json.load(f)
                    
                # 加载模型到内存
                for model_id, meta in self.model_metadata.items():
                    model_path = meta.get('model_path')
                    if model_path and os.path.exists(model_path):
                        try:
                            with open(model_path, 'rb') as f:
                                self.models[model_id] = pickle.load(f)
                            logger.info(f"已加载模型: {model_id}")
                        except Exception as e:
                            logger.warning(f"加载模型失败 {model_id}: {str(e)}")
        except Exception as e:
            logger.error(f"加载模型元数据失败: {str(e)}")
    
    def _save_model_metadata(self):
        """保存模型元数据"""
        try:
            metadata_file = os.path.join(self.model_dir, 'model_metadata.json')
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(self.model_metadata, f, ensure_ascii=False, indent=2, default=str)
        except Exception as e:
            logger.error(f"保存模型元数据失败: {str(e)}")
    
    def _save_model(self, model_id, model):
        """保存模型到文件"""
        try:
            model_path = os.path.join(self.model_dir, f'{model_id}.pkl')
            with open(model_path, 'wb') as f:
                pickle.dump(model, f)
            return model_path
        except Exception as e:
            logger.error(f"保存模型失败: {str(e)}")
            raise Exception(f"保存模型失败: {str(e)}")
    
    def train_pca(self, data_id, n_components=None, feature_columns=None):
        """训练PCA模型"""
        try:
            if not self.data_service:
                raise Exception("数据服务未初始化")
            
            df = self.data_service.get_dataset(data_id)
            if df is None:
                raise Exception(f"数据集不存在: {data_id}")
            
            # 选择特征列
            if feature_columns:
                X = df[feature_columns]
            else:
                X = df.select_dtypes(include=[np.number])
            
            if X.empty:
                raise Exception("没有可用的数值特征")
            
            # 数据标准化
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)
            
            # 训练PCA模型
            if n_components is None:
                n_components = min(X.shape[0], X.shape[1])
            
            pca = PCA(n_components=n_components)
            X_transformed = pca.fit_transform(X_scaled)
            
            # 生成模型ID
            model_id = str(uuid.uuid4())
            
            # 保存模型和预处理器
            model_data = {
                'pca': pca,
                'scaler': scaler,
                'feature_columns': X.columns.tolist(),
                'n_components': n_components
            }
            
            self.models[model_id] = model_data
            model_path = self._save_model(model_id, model_data)
            
            # 计算解释方差比
            explained_variance_ratio = pca.explained_variance_ratio_
            cumulative_variance_ratio = np.cumsum(explained_variance_ratio)
            
            # 更新元数据
            self.model_metadata[model_id] = {
                'name': f'PCA_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
                'type': 'pca',
                'algorithm': 'Principal Component Analysis',
                'data_id': data_id,
                'model_path': model_path,
                'created_at': datetime.now().isoformat(),
                'parameters': {
                    'n_components': n_components,
                    'feature_columns': X.columns.tolist()
                },
                'metrics': {
                    'explained_variance_ratio': explained_variance_ratio.tolist(),
                    'cumulative_variance_ratio': cumulative_variance_ratio.tolist(),
                    'total_variance_explained': float(cumulative_variance_ratio[-1])
                },
                'input_shape': X.shape,
                'output_shape': X_transformed.shape
            }
            
            self._save_model_metadata()
            
            logger.info(f"PCA模型训练完成: {model_id}, 主成分数: {n_components}")
            
            return {
                'model_id': model_id,
                'n_components': n_components,
                'explained_variance_ratio': explained_variance_ratio.tolist(),
                'cumulative_variance_ratio': cumulative_variance_ratio.tolist(),
                'total_variance_explained': float(cumulative_variance_ratio[-1]),
                'transformed_data': X_transformed.tolist()
            }
            
        except Exception as e:
            logger.error(f"PCA训练失败: {str(e)}")
            raise Exception(f"PCA训练失败: {str(e)}")
    
    def train_pls(self, data_id, target_column, n_components=2, feature_columns=None):
        """训练PLS模型"""
        try:
            if not self.data_service:
                raise Exception("数据服务未初始化")
            
            df = self.data_service.get_dataset(data_id)
            if df is None:
                raise Exception(f"数据集不存在: {data_id}")
            
            if target_column not in df.columns:
                raise Exception(f"目标列不存在: {target_column}")
            
            # 选择特征列
            if feature_columns:
                X = df[feature_columns]
            else:
                X = df.select_dtypes(include=[np.number]).drop(columns=[target_column], errors='ignore')
            
            y = df[target_column]
            
            if X.empty:
                raise Exception("没有可用的数值特征")
            
            # 数据标准化
            scaler_X = StandardScaler()
            scaler_y = StandardScaler()
            
            X_scaled = scaler_X.fit_transform(X)
            y_scaled = scaler_y.fit_transform(y.values.reshape(-1, 1)).ravel()
            
            # 训练PLS模型
            pls = PLSRegression(n_components=n_components)
            pls.fit(X_scaled, y_scaled)
            
            # 预测
            y_pred_scaled = pls.predict(X_scaled)
            y_pred = scaler_y.inverse_transform(y_pred_scaled.reshape(-1, 1)).ravel()
            
            # 计算评估指标
            mse = mean_squared_error(y, y_pred)
            mae = mean_absolute_error(y, y_pred)
            r2 = r2_score(y, y_pred)
            
            # 生成模型ID
            model_id = str(uuid.uuid4())
            
            # 保存模型和预处理器
            model_data = {
                'pls': pls,
                'scaler_X': scaler_X,
                'scaler_y': scaler_y,
                'feature_columns': X.columns.tolist(),
                'target_column': target_column,
                'n_components': n_components
            }
            
            self.models[model_id] = model_data
            model_path = self._save_model(model_id, model_data)
            
            # 更新元数据
            self.model_metadata[model_id] = {
                'name': f'PLS_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
                'type': 'pls',
                'algorithm': 'Partial Least Squares Regression',
                'data_id': data_id,
                'model_path': model_path,
                'created_at': datetime.now().isoformat(),
                'parameters': {
                    'n_components': n_components,
                    'feature_columns': X.columns.tolist(),
                    'target_column': target_column
                },
                'metrics': {
                    'mse': float(mse),
                    'mae': float(mae),
                    'r2_score': float(r2)
                },
                'input_shape': X.shape,
                'task_type': 'regression'
            }
            
            self._save_model_metadata()
            
            logger.info(f"PLS模型训练完成: {model_id}, R2: {r2:.4f}")
            
            return {
                'model_id': model_id,
                'n_components': n_components,
                'metrics': {
                    'mse': float(mse),
                    'mae': float(mae),
                    'r2_score': float(r2)
                },
                'predictions': y_pred.tolist()
            }
            
        except Exception as e:
            logger.error(f"PLS训练失败: {str(e)}")
            raise Exception(f"PLS训练失败: {str(e)}")
    
    def train_decision_tree(self, data_id, target_column, task_type='classification', 
                           max_depth=None, min_samples_split=2, min_samples_leaf=1, 
                           feature_columns=None, random_state=42):
        """训练决策树模型"""
        try:
            if not self.data_service:
                raise Exception("数据服务未初始化")
            
            df = self.data_service.get_dataset(data_id)
            if df is None:
                raise Exception(f"数据集不存在: {data_id}")
            
            if target_column not in df.columns:
                raise Exception(f"目标列不存在: {target_column}")
            
            # 选择特征列
            if feature_columns:
                X = df[feature_columns]
            else:
                X = df.drop(columns=[target_column])
            
            y = df[target_column]
            
            # 处理分类特征
            categorical_columns = X.select_dtypes(include=['object']).columns
            if len(categorical_columns) > 0:
                label_encoders = {}
                for col in categorical_columns:
                    le = LabelEncoder()
                    X[col] = le.fit_transform(X[col].astype(str))
                    label_encoders[col] = le
            else:
                label_encoders = None
            
            # 处理目标变量
            target_encoder = None
            if task_type == 'classification' and y.dtype == 'object':
                target_encoder = LabelEncoder()
                y = target_encoder.fit_transform(y)
            
            # 创建模型
            if task_type == 'classification':
                model = DecisionTreeClassifier(
                    max_depth=max_depth,
                    min_samples_split=min_samples_split,
                    min_samples_leaf=min_samples_leaf,
                    random_state=random_state
                )
            else:
                model = DecisionTreeRegressor(
                    max_depth=max_depth,
                    min_samples_split=min_samples_split,
                    min_samples_leaf=min_samples_leaf,
                    random_state=random_state
                )
            
            # 训练模型
            model.fit(X, y)
            
            # 预测
            y_pred = model.predict(X)
            
            # 计算评估指标
            metrics = {}
            if task_type == 'classification':
                metrics['accuracy'] = float(accuracy_score(y, y_pred))
                if len(np.unique(y)) == 2:  # 二分类
                    metrics['precision'] = float(precision_score(y, y_pred))
                    metrics['recall'] = float(recall_score(y, y_pred))
                    metrics['f1_score'] = float(f1_score(y, y_pred))
                else:  # 多分类
                    metrics['precision'] = float(precision_score(y, y_pred, average='weighted'))
                    metrics['recall'] = float(recall_score(y, y_pred, average='weighted'))
                    metrics['f1_score'] = float(f1_score(y, y_pred, average='weighted'))
            else:
                metrics['mse'] = float(mean_squared_error(y, y_pred))
                metrics['mae'] = float(mean_absolute_error(y, y_pred))
                metrics['r2_score'] = float(r2_score(y, y_pred))
            
            # 生成模型ID
            model_id = str(uuid.uuid4())
            
            # 保存模型和预处理器
            model_data = {
                'model': model,
                'label_encoders': label_encoders,
                'target_encoder': target_encoder,
                'feature_columns': X.columns.tolist(),
                'target_column': target_column,
                'task_type': task_type
            }
            
            self.models[model_id] = model_data
            model_path = self._save_model(model_id, model_data)
            
            # 特征重要性
            feature_importance = dict(zip(X.columns, model.feature_importances_))
            
            # 更新元数据
            self.model_metadata[model_id] = {
                'name': f'DecisionTree_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
                'type': 'decision_tree',
                'algorithm': 'Decision Tree',
                'data_id': data_id,
                'model_path': model_path,
                'created_at': datetime.now().isoformat(),
                'parameters': {
                    'max_depth': max_depth,
                    'min_samples_split': min_samples_split,
                    'min_samples_leaf': min_samples_leaf,
                    'random_state': random_state,
                    'feature_columns': X.columns.tolist(),
                    'target_column': target_column
                },
                'metrics': metrics,
                'feature_importance': feature_importance,
                'input_shape': X.shape,
                'task_type': task_type
            }
            
            self._save_model_metadata()
            
            logger.info(f"决策树模型训练完成: {model_id}, 任务类型: {task_type}")
            
            return {
                'model_id': model_id,
                'task_type': task_type,
                'metrics': metrics,
                'feature_importance': feature_importance,
                'predictions': y_pred.tolist()
            }
            
        except Exception as e:
            logger.error(f"决策树训练失败: {str(e)}")
            raise Exception(f"决策树训练失败: {str(e)}")
    
    def train_random_forest(self, data_id, target_column, task_type='classification',
                           n_estimators=100, max_depth=None, min_samples_split=2,
                           min_samples_leaf=1, feature_columns=None, random_state=42):
        """训练随机森林模型"""
        try:
            if not self.data_service:
                raise Exception("数据服务未初始化")
            
            df = self.data_service.get_dataset(data_id)
            if df is None:
                raise Exception(f"数据集不存在: {data_id}")
            
            if target_column not in df.columns:
                raise Exception(f"目标列不存在: {target_column}")
            
            # 选择特征列
            if feature_columns:
                X = df[feature_columns]
            else:
                X = df.drop(columns=[target_column])
            
            y = df[target_column]
            
            # 处理分类特征
            categorical_columns = X.select_dtypes(include=['object']).columns
            if len(categorical_columns) > 0:
                label_encoders = {}
                for col in categorical_columns:
                    le = LabelEncoder()
                    X[col] = le.fit_transform(X[col].astype(str))
                    label_encoders[col] = le
            else:
                label_encoders = None
            
            # 处理目标变量
            target_encoder = None
            if task_type == 'classification' and y.dtype == 'object':
                target_encoder = LabelEncoder()
                y = target_encoder.fit_transform(y)
            
            # 创建模型
            if task_type == 'classification':
                model = RandomForestClassifier(
                    n_estimators=n_estimators,
                    max_depth=max_depth,
                    min_samples_split=min_samples_split,
                    min_samples_leaf=min_samples_leaf,
                    random_state=random_state
                )
            else:
                model = RandomForestRegressor(
                    n_estimators=n_estimators,
                    max_depth=max_depth,
                    min_samples_split=min_samples_split,
                    min_samples_leaf=min_samples_leaf,
                    random_state=random_state
                )
            
            # 训练模型
            model.fit(X, y)
            
            # 预测
            y_pred = model.predict(X)
            
            # 计算评估指标
            metrics = {}
            if task_type == 'classification':
                metrics['accuracy'] = float(accuracy_score(y, y_pred))
                if len(np.unique(y)) == 2:  # 二分类
                    metrics['precision'] = float(precision_score(y, y_pred))
                    metrics['recall'] = float(recall_score(y, y_pred))
                    metrics['f1_score'] = float(f1_score(y, y_pred))
                else:  # 多分类
                    metrics['precision'] = float(precision_score(y, y_pred, average='weighted'))
                    metrics['recall'] = float(recall_score(y, y_pred, average='weighted'))
                    metrics['f1_score'] = float(f1_score(y, y_pred, average='weighted'))
            else:
                metrics['mse'] = float(mean_squared_error(y, y_pred))
                metrics['mae'] = float(mean_absolute_error(y, y_pred))
                metrics['r2_score'] = float(r2_score(y, y_pred))
            
            # 生成模型ID
            model_id = str(uuid.uuid4())
            
            # 保存模型和预处理器
            model_data = {
                'model': model,
                'label_encoders': label_encoders,
                'target_encoder': target_encoder,
                'feature_columns': X.columns.tolist(),
                'target_column': target_column,
                'task_type': task_type
            }
            
            self.models[model_id] = model_data
            model_path = self._save_model(model_id, model_data)
            
            # 特征重要性
            feature_importance = dict(zip(X.columns, model.feature_importances_))
            
            # 更新元数据
            self.model_metadata[model_id] = {
                'name': f'RandomForest_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
                'type': 'random_forest',
                'algorithm': 'Random Forest',
                'data_id': data_id,
                'model_path': model_path,
                'created_at': datetime.now().isoformat(),
                'parameters': {
                    'n_estimators': n_estimators,
                    'max_depth': max_depth,
                    'min_samples_split': min_samples_split,
                    'min_samples_leaf': min_samples_leaf,
                    'random_state': random_state,
                    'feature_columns': X.columns.tolist(),
                    'target_column': target_column
                },
                'metrics': metrics,
                'feature_importance': feature_importance,
                'input_shape': X.shape,
                'task_type': task_type
            }
            
            self._save_model_metadata()
            
            logger.info(f"随机森林模型训练完成: {model_id}, 任务类型: {task_type}")
            
            return {
                'model_id': model_id,
                'task_type': task_type,
                'metrics': metrics,
                'feature_importance': feature_importance,
                'predictions': y_pred.tolist()
            }
            
        except Exception as e:
            logger.error(f"随机森林训练失败: {str(e)}")
            raise Exception(f"随机森林训练失败: {str(e)}")
    
    def train_sarima(self, data_id, target_column, order=(1, 1, 1), seasonal_order=(1, 1, 1, 12)):
        """训练SARIMA模型"""
        try:
            if SARIMAX is None:
                raise Exception("statsmodels库未安装，无法使用SARIMA模型")
            
            if not self.data_service:
                raise Exception("数据服务未初始化")
            
            df = self.data_service.get_dataset(data_id)
            if df is None:
                raise Exception(f"数据集不存在: {data_id}")
            
            if target_column not in df.columns:
                raise Exception(f"目标列不存在: {target_column}")
            
            # 获取时间序列数据
            ts_data = df[target_column].dropna()
            
            if len(ts_data) < 10:
                raise Exception("时间序列数据太少，至少需要10个观测值")
            
            # 训练SARIMA模型
            model = SARIMAX(ts_data, order=order, seasonal_order=seasonal_order)
            fitted_model = model.fit(disp=False)
            
            # 预测
            forecast_steps = min(len(ts_data) // 4, 10)  # 预测未来25%的数据点，最多10个
            forecast = fitted_model.forecast(steps=forecast_steps)
            
            # 计算拟合值
            fitted_values = fitted_model.fittedvalues
            
            # 计算评估指标
            mse = mean_squared_error(ts_data[1:], fitted_values[1:])  # 跳过第一个值
            mae = mean_absolute_error(ts_data[1:], fitted_values[1:])
            
            # 生成模型ID
            model_id = str(uuid.uuid4())
            
            # 保存模型
            model_data = {
                'model': fitted_model,
                'target_column': target_column,
                'order': order,
                'seasonal_order': seasonal_order,
                'data_length': len(ts_data)
            }
            
            self.models[model_id] = model_data
            model_path = self._save_model(model_id, model_data)
            
            # 更新元数据
            self.model_metadata[model_id] = {
                'name': f'SARIMA_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
                'type': 'sarima',
                'algorithm': 'SARIMA',
                'data_id': data_id,
                'model_path': model_path,
                'created_at': datetime.now().isoformat(),
                'parameters': {
                    'order': order,
                    'seasonal_order': seasonal_order,
                    'target_column': target_column
                },
                'metrics': {
                    'mse': float(mse),
                    'mae': float(mae),
                    'aic': float(fitted_model.aic),
                    'bic': float(fitted_model.bic)
                },
                'data_length': len(ts_data),
                'task_type': 'time_series'
            }
            
            self._save_model_metadata()
            
            logger.info(f"SARIMA模型训练完成: {model_id}, AIC: {fitted_model.aic:.2f}")
            
            return {
                'model_id': model_id,
                'metrics': {
                    'mse': float(mse),
                    'mae': float(mae),
                    'aic': float(fitted_model.aic),
                    'bic': float(fitted_model.bic)
                },
                'fitted_values': fitted_values.tolist(),
                'forecast': forecast.tolist(),
                'forecast_steps': forecast_steps
            }
            
        except Exception as e:
            logger.error(f"SARIMA训练失败: {str(e)}")
            raise Exception(f"SARIMA训练失败: {str(e)}")
    
    def predict(self, model_id, data_id, feature_columns=None):
        """使用模型进行预测"""
        try:
            if model_id not in self.models:
                raise Exception(f"模型不存在: {model_id}")
            
            if not self.data_service:
                raise Exception("数据服务未初始化")
            
            df = self.data_service.get_dataset(data_id)
            if df is None:
                raise Exception(f"数据集不存在: {data_id}")
            
            model_data = self.models[model_id]
            model_meta = self.model_metadata[model_id]
            model_type = model_meta['type']
            
            if model_type == 'pca':
                # PCA预测
                pca = model_data['pca']
                scaler = model_data['scaler']
                feature_cols = model_data['feature_columns']
                
                X = df[feature_cols]
                X_scaled = scaler.transform(X)
                X_transformed = pca.transform(X_scaled)
                
                return {
                    'model_id': model_id,
                    'predictions': X_transformed.tolist(),
                    'feature_columns': feature_cols
                }
            
            elif model_type == 'pls':
                # PLS预测
                pls = model_data['pls']
                scaler_X = model_data['scaler_X']
                scaler_y = model_data['scaler_y']
                feature_cols = model_data['feature_columns']
                
                X = df[feature_cols]
                X_scaled = scaler_X.transform(X)
                y_pred_scaled = pls.predict(X_scaled)
                y_pred = scaler_y.inverse_transform(y_pred_scaled.reshape(-1, 1)).ravel()
                
                return {
                    'model_id': model_id,
                    'predictions': y_pred.tolist(),
                    'feature_columns': feature_cols
                }
            
            elif model_type in ['decision_tree', 'random_forest']:
                # 决策树/随机森林预测
                model = model_data['model']
                label_encoders = model_data.get('label_encoders')
                target_encoder = model_data.get('target_encoder')
                feature_cols = model_data['feature_columns']
                
                X = df[feature_cols].copy()
                
                # 应用标签编码
                if label_encoders:
                    for col, encoder in label_encoders.items():
                        if col in X.columns:
                            X[col] = encoder.transform(X[col].astype(str))
                
                y_pred = model.predict(X)
                
                # 反向转换目标变量
                if target_encoder:
                    y_pred = target_encoder.inverse_transform(y_pred)
                
                return {
                    'model_id': model_id,
                    'predictions': y_pred.tolist(),
                    'feature_columns': feature_cols
                }
            
            elif model_type == 'sarima':
                # SARIMA预测
                fitted_model = model_data['model']
                forecast_steps = min(len(df), 10)
                
                forecast = fitted_model.forecast(steps=forecast_steps)
                
                return {
                    'model_id': model_id,
                    'predictions': forecast.tolist(),
                    'forecast_steps': forecast_steps
                }
            
            else:
                raise Exception(f"不支持的模型类型: {model_type}")
            
        except Exception as e:
            logger.error(f"模型预测失败: {str(e)}")
            raise Exception(f"模型预测失败: {str(e)}")
    
    def evaluate_model(self, model_id, data_id, target_column=None):
        """评估模型"""
        try:
            if model_id not in self.models:
                raise Exception(f"模型不存在: {model_id}")
            
            model_meta = self.model_metadata[model_id]
            
            # 返回训练时的评估指标
            return {
                'model_id': model_id,
                'model_type': model_meta['type'],
                'metrics': model_meta.get('metrics', {}),
                'parameters': model_meta.get('parameters', {}),
                'created_at': model_meta.get('created_at')
            }
            
        except Exception as e:
            logger.error(f"模型评估失败: {str(e)}")
            raise Exception(f"模型评估失败: {str(e)}")
    
    def get_model_info(self, model_id):
        """获取模型信息"""
        try:
            if model_id not in self.model_metadata:
                raise Exception(f"模型不存在: {model_id}")
            
            return self.model_metadata[model_id]
            
        except Exception as e:
            logger.error(f"获取模型信息失败: {str(e)}")
            raise Exception(f"获取模型信息失败: {str(e)}")
    
    def list_models(self, model_type=None):
        """列出所有模型"""
        try:
            models_info = []
            
            for model_id, meta in self.model_metadata.items():
                if model_type is None or meta.get('type') == model_type:
                    models_info.append({
                        'model_id': model_id,
                        'name': meta.get('name', 'Unknown'),
                        'type': meta.get('type', 'Unknown'),
                        'algorithm': meta.get('algorithm', 'Unknown'),
                        'created_at': meta.get('created_at'),
                        'task_type': meta.get('task_type', 'Unknown'),
                        'metrics': meta.get('metrics', {})
                    })
            
            return models_info
            
        except Exception as e:
            logger.error(f"列出模型失败: {str(e)}")
            raise Exception(f"列出模型失败: {str(e)}")
    
    def delete_model(self, model_id):
        """删除模型"""
        try:
            if model_id not in self.models:
                return False
            
            # 从内存中删除
            del self.models[model_id]
            
            # 删除文件
            meta = self.model_metadata.get(model_id, {})
            model_path = meta.get('model_path')
            if model_path and os.path.exists(model_path):
                os.remove(model_path)
            
            # 删除元数据
            if model_id in self.model_metadata:
                del self.model_metadata[model_id]
            
            self._save_model_metadata()
            
            logger.info(f"模型已删除: {model_id}")
            return True
            
        except Exception as e:
            logger.error(f"删除模型失败: {str(e)}")
            raise Exception(f"删除模型失败: {str(e)}")