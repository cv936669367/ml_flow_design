import pandas as pd
import numpy as np
import os
import json
import uuid
from datetime import datetime
import requests
import sqlite3
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.impute import SimpleImputer
import logging

logger = logging.getLogger(__name__)

class DataService:
    def __init__(self, data_dir='data'):
        self.data_dir = data_dir
        self.datasets = {}  # 内存中的数据集缓存
        self.metadata = {}  # 数据集元数据
        
        # 确保数据目录存在
        os.makedirs(data_dir, exist_ok=True)
        
        # 加载已存在的数据集
        self._load_existing_datasets()
    
    def _load_existing_datasets(self):
        """加载已存在的数据集"""
        try:
            metadata_file = os.path.join(self.data_dir, 'metadata.json')
            if os.path.exists(metadata_file):
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    self.metadata = json.load(f)
                    
                # 加载数据集到内存
                for data_id, meta in self.metadata.items():
                    file_path = meta.get('file_path')
                    if file_path and os.path.exists(file_path):
                        try:
                            if file_path.endswith('.csv'):
                                self.datasets[data_id] = pd.read_csv(file_path)
                            elif file_path.endswith('.json'):
                                self.datasets[data_id] = pd.read_json(file_path)
                            logger.info(f"已加载数据集: {data_id}")
                        except Exception as e:
                            logger.warning(f"加载数据集失败 {data_id}: {str(e)}")
        except Exception as e:
            logger.error(f"加载数据集元数据失败: {str(e)}")
    
    def _save_metadata(self):
        """保存元数据"""
        try:
            metadata_file = os.path.join(self.data_dir, 'metadata.json')
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(self.metadata, f, ensure_ascii=False, indent=2, default=str)
        except Exception as e:
            logger.error(f"保存元数据失败: {str(e)}")
    
    def import_csv(self, file_path, delimiter=',', encoding='utf-8', has_header=True):
        """导入CSV文件"""
        try:
            # 读取CSV文件
            if has_header:
                df = pd.read_csv(file_path, delimiter=delimiter, encoding=encoding)
            else:
                df = pd.read_csv(file_path, delimiter=delimiter, encoding=encoding, header=None)
            
            # 生成数据集ID
            data_id = str(uuid.uuid4())
            
            # 保存到内存
            self.datasets[data_id] = df
            
            # 保存到文件
            saved_path = os.path.join(self.data_dir, f'{data_id}.csv')
            df.to_csv(saved_path, index=False)
            
            # 更新元数据
            self.metadata[data_id] = {
                'name': os.path.basename(file_path),
                'type': 'csv',
                'source': 'file_upload',
                'file_path': saved_path,
                'created_at': datetime.now().isoformat(),
                'rows': len(df),
                'columns': len(df.columns),
                'column_names': df.columns.tolist(),
                'column_types': df.dtypes.astype(str).to_dict(),
                'size_mb': round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2)
            }
            
            self._save_metadata()
            
            logger.info(f"CSV文件导入成功: {data_id}, 行数: {len(df)}, 列数: {len(df.columns)}")
            
            return {
                'data_id': data_id,
                'rows': len(df),
                'columns': len(df.columns),
                'column_names': df.columns.tolist(),
                'preview': df.head().to_dict('records')
            }
            
        except Exception as e:
            logger.error(f"CSV导入失败: {str(e)}")
            raise Exception(f"CSV导入失败: {str(e)}")
    
    def import_excel(self, file_path, sheet_name=0, has_header=True):
        """导入Excel文件"""
        try:
            # 读取Excel文件
            if has_header:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
            else:
                df = pd.read_excel(file_path, sheet_name=sheet_name, header=None)
            
            # 生成数据集ID
            data_id = str(uuid.uuid4())
            
            # 保存到内存
            self.datasets[data_id] = df
            
            # 保存到文件
            saved_path = os.path.join(self.data_dir, f'{data_id}.csv')
            df.to_csv(saved_path, index=False)
            
            # 更新元数据
            self.metadata[data_id] = {
                'name': os.path.basename(file_path),
                'type': 'excel',
                'source': 'file_upload',
                'file_path': saved_path,
                'sheet_name': sheet_name,
                'created_at': datetime.now().isoformat(),
                'rows': len(df),
                'columns': len(df.columns),
                'column_names': df.columns.tolist(),
                'column_types': df.dtypes.astype(str).to_dict(),
                'size_mb': round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2)
            }
            
            self._save_metadata()
            
            logger.info(f"Excel文件导入成功: {data_id}, 行数: {len(df)}, 列数: {len(df.columns)}")
            
            return {
                'data_id': data_id,
                'rows': len(df),
                'columns': len(df.columns),
                'column_names': df.columns.tolist(),
                'preview': df.head().to_dict('records')
            }
            
        except Exception as e:
            logger.error(f"Excel导入失败: {str(e)}")
            raise Exception(f"Excel导入失败: {str(e)}")
    
    def import_api(self, url, method='GET', headers=None, params=None, data_path=None):
        """从API导入数据"""
        try:
            # 发送API请求
            if method.upper() == 'GET':
                response = requests.get(url, headers=headers, params=params)
            elif method.upper() == 'POST':
                response = requests.post(url, headers=headers, json=params)
            else:
                raise Exception(f"不支持的HTTP方法: {method}")
            
            response.raise_for_status()
            
            # 解析响应数据
            if response.headers.get('content-type', '').startswith('application/json'):
                json_data = response.json()
                
                # 如果指定了数据路径，提取特定字段
                if data_path:
                    for key in data_path.split('.'):
                        json_data = json_data[key]
                
                # 转换为DataFrame
                if isinstance(json_data, list):
                    df = pd.DataFrame(json_data)
                elif isinstance(json_data, dict):
                    df = pd.DataFrame([json_data])
                else:
                    raise Exception("API返回的数据格式不支持")
            else:
                raise Exception("API返回的不是JSON格式数据")
            
            # 生成数据集ID
            data_id = str(uuid.uuid4())
            
            # 保存到内存
            self.datasets[data_id] = df
            
            # 保存到文件
            saved_path = os.path.join(self.data_dir, f'{data_id}.csv')
            df.to_csv(saved_path, index=False)
            
            # 更新元数据
            self.metadata[data_id] = {
                'name': f'API数据_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
                'type': 'api',
                'source': 'api',
                'api_url': url,
                'file_path': saved_path,
                'created_at': datetime.now().isoformat(),
                'rows': len(df),
                'columns': len(df.columns),
                'column_names': df.columns.tolist(),
                'column_types': df.dtypes.astype(str).to_dict(),
                'size_mb': round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2)
            }
            
            self._save_metadata()
            
            logger.info(f"API数据导入成功: {data_id}, 行数: {len(df)}, 列数: {len(df.columns)}")
            
            return {
                'data_id': data_id,
                'rows': len(df),
                'columns': len(df.columns),
                'column_names': df.columns.tolist(),
                'preview': df.head().to_dict('records')
            }
            
        except Exception as e:
            logger.error(f"API数据导入失败: {str(e)}")
            raise Exception(f"API数据导入失败: {str(e)}")
    
    def import_database(self, connection_string, query, db_type='sqlite'):
        """从数据库导入数据"""
        try:
            if db_type == 'sqlite':
                conn = sqlite3.connect(connection_string)
                df = pd.read_sql_query(query, conn)
                conn.close()
            else:
                raise Exception(f"暂不支持的数据库类型: {db_type}")
            
            # 生成数据集ID
            data_id = str(uuid.uuid4())
            
            # 保存到内存
            self.datasets[data_id] = df
            
            # 保存到文件
            saved_path = os.path.join(self.data_dir, f'{data_id}.csv')
            df.to_csv(saved_path, index=False)
            
            # 更新元数据
            self.metadata[data_id] = {
                'name': f'数据库查询_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
                'type': 'database',
                'source': 'database',
                'db_type': db_type,
                'query': query,
                'file_path': saved_path,
                'created_at': datetime.now().isoformat(),
                'rows': len(df),
                'columns': len(df.columns),
                'column_names': df.columns.tolist(),
                'column_types': df.dtypes.astype(str).to_dict(),
                'size_mb': round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2)
            }
            
            self._save_metadata()
            
            logger.info(f"数据库数据导入成功: {data_id}, 行数: {len(df)}, 列数: {len(df.columns)}")
            
            return {
                'data_id': data_id,
                'rows': len(df),
                'columns': len(df.columns),
                'column_names': df.columns.tolist(),
                'preview': df.head().to_dict('records')
            }
            
        except Exception as e:
            logger.error(f"数据库数据导入失败: {str(e)}")
            raise Exception(f"数据库数据导入失败: {str(e)}")
    
    def fill_missing_data(self, data_id, strategy='mean', columns=None):
        """数据补全"""
        try:
            if data_id not in self.datasets:
                raise Exception(f"数据集不存在: {data_id}")
            
            df = self.datasets[data_id].copy()
            
            # 如果没有指定列，使用所有数值列
            if columns is None:
                columns = df.select_dtypes(include=[np.number]).columns.tolist()
            
            # 创建填充器
            if strategy in ['mean', 'median']:
                imputer = SimpleImputer(strategy=strategy)
                df[columns] = imputer.fit_transform(df[columns])
            elif strategy == 'mode':
                for col in columns:
                    mode_value = df[col].mode()
                    if len(mode_value) > 0:
                        df[col].fillna(mode_value[0], inplace=True)
            elif strategy == 'forward_fill':
                df[columns] = df[columns].fillna(method='ffill')
            elif strategy == 'backward_fill':
                df[columns] = df[columns].fillna(method='bfill')
            else:
                raise Exception(f"不支持的填充策略: {strategy}")
            
            # 生成新的数据集ID
            new_data_id = str(uuid.uuid4())
            
            # 保存到内存
            self.datasets[new_data_id] = df
            
            # 保存到文件
            saved_path = os.path.join(self.data_dir, f'{new_data_id}.csv')
            df.to_csv(saved_path, index=False)
            
            # 更新元数据
            original_meta = self.metadata[data_id]
            self.metadata[new_data_id] = {
                'name': f"{original_meta['name']}_填充",
                'type': 'processed',
                'source': 'data_processing',
                'parent_id': data_id,
                'processing_type': 'fill_missing',
                'processing_params': {
                    'strategy': strategy,
                    'columns': columns
                },
                'file_path': saved_path,
                'created_at': datetime.now().isoformat(),
                'rows': len(df),
                'columns': len(df.columns),
                'column_names': df.columns.tolist(),
                'column_types': df.dtypes.astype(str).to_dict(),
                'size_mb': round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2)
            }
            
            self._save_metadata()
            
            logger.info(f"数据补全完成: {new_data_id}, 策略: {strategy}")
            
            return {
                'data_id': new_data_id,
                'rows': len(df),
                'columns': len(df.columns),
                'missing_count_before': self.datasets[data_id][columns].isnull().sum().sum(),
                'missing_count_after': df[columns].isnull().sum().sum(),
                'preview': df.head().to_dict('records')
            }
            
        except Exception as e:
            logger.error(f"数据补全失败: {str(e)}")
            raise Exception(f"数据补全失败: {str(e)}")
    
    def fill_missing_values(self, data_id, method='mean', columns=None):
        """数据补全（别名方法，兼容API调用）"""
        return self.fill_missing_data(data_id, strategy=method, columns=columns)
    
    def clean_data(self, data_id, remove_duplicates=True, remove_outliers=False, outlier_method='iqr'):
        """数据清洗"""
        try:
            if data_id not in self.datasets:
                raise Exception(f"数据集不存在: {data_id}")
            
            df = self.datasets[data_id].copy()
            original_rows = len(df)
            
            # 移除重复行
            if remove_duplicates:
                df = df.drop_duplicates()
                duplicates_removed = original_rows - len(df)
                logger.info(f"移除重复行: {duplicates_removed}")
            
            # 移除异常值
            outliers_removed = 0
            if remove_outliers:
                numeric_columns = df.select_dtypes(include=[np.number]).columns
                
                if outlier_method == 'iqr':
                    for col in numeric_columns:
                        Q1 = df[col].quantile(0.25)
                        Q3 = df[col].quantile(0.75)
                        IQR = Q3 - Q1
                        lower_bound = Q1 - 1.5 * IQR
                        upper_bound = Q3 + 1.5 * IQR
                        
                        before_count = len(df)
                        df = df[(df[col] >= lower_bound) & (df[col] <= upper_bound)]
                        outliers_removed += before_count - len(df)
                
                elif outlier_method == 'zscore':
                    from scipy import stats
                    for col in numeric_columns:
                        z_scores = np.abs(stats.zscore(df[col]))
                        before_count = len(df)
                        df = df[z_scores < 3]
                        outliers_removed += before_count - len(df)
            
            # 生成新的数据集ID
            new_data_id = str(uuid.uuid4())
            
            # 保存到内存
            self.datasets[new_data_id] = df
            
            # 保存到文件
            saved_path = os.path.join(self.data_dir, f'{new_data_id}.csv')
            df.to_csv(saved_path, index=False)
            
            # 更新元数据
            original_meta = self.metadata[data_id]
            self.metadata[new_data_id] = {
                'name': f"{original_meta['name']}_清洗",
                'type': 'processed',
                'source': 'data_processing',
                'parent_id': data_id,
                'processing_type': 'clean_data',
                'processing_params': {
                    'remove_duplicates': remove_duplicates,
                    'remove_outliers': remove_outliers,
                    'outlier_method': outlier_method
                },
                'file_path': saved_path,
                'created_at': datetime.now().isoformat(),
                'rows': len(df),
                'columns': len(df.columns),
                'column_names': df.columns.tolist(),
                'column_types': df.dtypes.astype(str).to_dict(),
                'size_mb': round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2)
            }
            
            self._save_metadata()
            
            logger.info(f"数据清洗完成: {new_data_id}, 原始行数: {original_rows}, 清洗后行数: {len(df)}")
            
            return {
                'data_id': new_data_id,
                'original_rows': original_rows,
                'cleaned_rows': len(df),
                'duplicates_removed': duplicates_removed if remove_duplicates else 0,
                'outliers_removed': outliers_removed,
                'preview': df.head().to_dict('records')
            }
            
        except Exception as e:
            logger.error(f"数据清洗失败: {str(e)}")
            raise Exception(f"数据清洗失败: {str(e)}")
    
    def split_train_test(self, data_id, test_size=0.2, target_column=None, random_state=42):
        """训练测试分割"""
        try:
            if data_id not in self.datasets:
                raise Exception(f"数据集不存在: {data_id}")
            
            df = self.datasets[data_id].copy()
            
            if target_column and target_column in df.columns:
                # 有监督学习分割
                X = df.drop(columns=[target_column])
                y = df[target_column]
                X_train, X_test, y_train, y_test = train_test_split(
                    X, y, test_size=test_size, random_state=random_state, stratify=y if y.dtype == 'object' else None
                )
                
                # 重新组合训练和测试数据
                train_df = pd.concat([X_train, y_train], axis=1)
                test_df = pd.concat([X_test, y_test], axis=1)
            else:
                # 无监督学习分割
                train_df, test_df = train_test_split(
                    df, test_size=test_size, random_state=random_state
                )
            
            # 生成新的数据集ID
            train_data_id = str(uuid.uuid4())
            test_data_id = str(uuid.uuid4())
            
            # 保存到内存
            self.datasets[train_data_id] = train_df
            self.datasets[test_data_id] = test_df
            
            # 保存到文件
            train_path = os.path.join(self.data_dir, f'{train_data_id}.csv')
            test_path = os.path.join(self.data_dir, f'{test_data_id}.csv')
            train_df.to_csv(train_path, index=False)
            test_df.to_csv(test_path, index=False)
            
            # 更新元数据
            original_meta = self.metadata[data_id]
            
            # 训练集元数据
            self.metadata[train_data_id] = {
                'name': f"{original_meta['name']}_训练集",
                'type': 'processed',
                'source': 'data_processing',
                'parent_id': data_id,
                'processing_type': 'train_test_split',
                'split_type': 'train',
                'processing_params': {
                    'test_size': test_size,
                    'target_column': target_column,
                    'random_state': random_state
                },
                'file_path': train_path,
                'created_at': datetime.now().isoformat(),
                'rows': len(train_df),
                'columns': len(train_df.columns),
                'column_names': train_df.columns.tolist(),
                'column_types': train_df.dtypes.astype(str).to_dict(),
                'size_mb': round(train_df.memory_usage(deep=True).sum() / 1024 / 1024, 2)
            }
            
            # 测试集元数据
            self.metadata[test_data_id] = {
                'name': f"{original_meta['name']}_测试集",
                'type': 'processed',
                'source': 'data_processing',
                'parent_id': data_id,
                'processing_type': 'train_test_split',
                'split_type': 'test',
                'processing_params': {
                    'test_size': test_size,
                    'target_column': target_column,
                    'random_state': random_state
                },
                'file_path': test_path,
                'created_at': datetime.now().isoformat(),
                'rows': len(test_df),
                'columns': len(test_df.columns),
                'column_names': test_df.columns.tolist(),
                'column_types': test_df.dtypes.astype(str).to_dict(),
                'size_mb': round(test_df.memory_usage(deep=True).sum() / 1024 / 1024, 2)
            }
            
            self._save_metadata()
            
            logger.info(f"训练测试分割完成: 训练集 {train_data_id} ({len(train_df)} 行), 测试集 {test_data_id} ({len(test_df)} 行)")
            
            return {
                'train_data_id': train_data_id,
                'test_data_id': test_data_id,
                'train_rows': len(train_df),
                'test_rows': len(test_df),
                'train_preview': train_df.head().to_dict('records'),
                'test_preview': test_df.head().to_dict('records')
            }
            
        except Exception as e:
            logger.error(f"训练测试分割失败: {str(e)}")
            raise Exception(f"训练测试分割失败: {str(e)}")
    
    def get_data_info(self, data_id):
        """获取数据信息"""
        try:
            if data_id not in self.datasets:
                raise Exception(f"数据集不存在: {data_id}")
            
            df = self.datasets[data_id]
            meta = self.metadata.get(data_id, {})
            
            # 计算统计信息
            numeric_columns = df.select_dtypes(include=[np.number]).columns
            categorical_columns = df.select_dtypes(include=['object']).columns
            
            statistics = {
                'basic': {
                    'rows': len(df),
                    'columns': len(df.columns),
                    'numeric_columns': len(numeric_columns),
                    'categorical_columns': len(categorical_columns),
                    'missing_values': df.isnull().sum().sum(),
                    'memory_usage_mb': round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2)
                },
                'numeric_stats': {},
                'categorical_stats': {},
                'missing_by_column': df.isnull().sum().to_dict()
            }
            
            # 数值列统计
            if len(numeric_columns) > 0:
                statistics['numeric_stats'] = df[numeric_columns].describe().to_dict()
            
            # 分类列统计
            for col in categorical_columns:
                statistics['categorical_stats'][col] = {
                    'unique_values': df[col].nunique(),
                    'most_frequent': df[col].mode().iloc[0] if len(df[col].mode()) > 0 else None,
                    'value_counts': df[col].value_counts().head(10).to_dict()
                }
            
            return {
                'data_id': data_id,
                'metadata': meta,
                'statistics': statistics,
                'column_info': {
                    'names': df.columns.tolist(),
                    'types': df.dtypes.astype(str).to_dict(),
                    'numeric': numeric_columns.tolist(),
                    'categorical': categorical_columns.tolist()
                }
            }
            
        except Exception as e:
            logger.error(f"获取数据信息失败: {str(e)}")
            raise Exception(f"获取数据信息失败: {str(e)}")
    
    def preview_data(self, data_id, rows=10):
        """预览数据"""
        try:
            if data_id not in self.datasets:
                raise Exception(f"数据集不存在: {data_id}")
            
            df = self.datasets[data_id]
            
            return {
                'data_id': data_id,
                'total_rows': len(df),
                'preview_rows': min(rows, len(df)),
                'columns': df.columns.tolist(),
                'data': df.head(rows).to_dict('records')
            }
            
        except Exception as e:
            logger.error(f"预览数据失败: {str(e)}")
            raise Exception(f"预览数据失败: {str(e)}")
    
    def list_datasets(self):
        """列出所有数据集"""
        try:
            datasets_info = []
            
            for data_id, meta in self.metadata.items():
                if data_id in self.datasets:
                    df = self.datasets[data_id]
                    datasets_info.append({
                        'data_id': data_id,
                        'name': meta.get('name', 'Unknown'),
                        'type': meta.get('type', 'Unknown'),
                        'source': meta.get('source', 'Unknown'),
                        'rows': len(df),
                        'columns': len(df.columns),
                        'created_at': meta.get('created_at'),
                        'size_mb': meta.get('size_mb', 0)
                    })
            
            return datasets_info
            
        except Exception as e:
            logger.error(f"列出数据集失败: {str(e)}")
            raise Exception(f"列出数据集失败: {str(e)}")
    
    def delete_dataset(self, data_id):
        """删除数据集"""
        try:
            if data_id not in self.datasets:
                return False
            
            # 从内存中删除
            del self.datasets[data_id]
            
            # 删除文件
            meta = self.metadata.get(data_id, {})
            file_path = meta.get('file_path')
            if file_path and os.path.exists(file_path):
                os.remove(file_path)
            
            # 删除元数据
            if data_id in self.metadata:
                del self.metadata[data_id]
            
            self._save_metadata()
            
            logger.info(f"数据集已删除: {data_id}")
            return True
            
        except Exception as e:
            logger.error(f"删除数据集失败: {str(e)}")
            raise Exception(f"删除数据集失败: {str(e)}")
    
    def get_dataset(self, data_id):
        """获取数据集"""
        if data_id in self.datasets:
            return self.datasets[data_id]
        return None