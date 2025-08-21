import numpy as np
import pandas as pd
import os
import json
import uuid
import pickle
from datetime import datetime
import logging
from typing import Dict, List, Tuple, Any, Callable

# 优化算法
from scipy.optimize import differential_evolution, minimize
try:
    from deap import base, creator, tools, algorithms
    DEAP_AVAILABLE = True
except ImportError:
    DEAP_AVAILABLE = False

# 机器学习相关
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV
from sklearn.metrics import make_scorer

logger = logging.getLogger(__name__)

class OptimizeService:
    def __init__(self, optimize_dir='optimize_results', data_service=None, model_service=None):
        self.optimize_dir = optimize_dir
        self.data_service = data_service
        self.model_service = model_service
        self.optimization_results = {}  # 内存中的优化结果缓存
        self.optimization_metadata = {}  # 优化结果元数据
        
        # 确保优化结果目录存在
        os.makedirs(optimize_dir, exist_ok=True)
        
        # 加载已存在的优化结果
        self._load_existing_results()
    
    def _load_existing_results(self):
        """加载已存在的优化结果"""
        try:
            metadata_file = os.path.join(self.optimize_dir, 'optimize_metadata.json')
            if os.path.exists(metadata_file):
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    self.optimization_metadata = json.load(f)
                    
                # 加载优化结果到内存
                for result_id, meta in self.optimization_metadata.items():
                    result_path = meta.get('result_path')
                    if result_path and os.path.exists(result_path):
                        try:
                            with open(result_path, 'rb') as f:
                                self.optimization_results[result_id] = pickle.load(f)
                            logger.info(f"已加载优化结果: {result_id}")
                        except Exception as e:
                            logger.warning(f"加载优化结果失败 {result_id}: {str(e)}")
        except Exception as e:
            logger.error(f"加载优化结果元数据失败: {str(e)}")
    
    def _save_optimization_metadata(self):
        """保存优化结果元数据"""
        try:
            metadata_file = os.path.join(self.optimize_dir, 'optimize_metadata.json')
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(self.optimization_metadata, f, ensure_ascii=False, indent=2, default=str)
        except Exception as e:
            logger.error(f"保存优化结果元数据失败: {str(e)}")
    
    def _save_optimization_result(self, result_id, result):
        """保存优化结果到文件"""
        try:
            result_path = os.path.join(self.optimize_dir, f'{result_id}.pkl')
            with open(result_path, 'wb') as f:
                pickle.dump(result, f)
            return result_path
        except Exception as e:
            logger.error(f"保存优化结果失败: {str(e)}")
            raise Exception(f"保存优化结果失败: {str(e)}")
    
    def differential_evolution_optimize(self, objective_function_code, bounds, 
                                      maxiter=1000, popsize=15, seed=None, 
                                      strategy='best1bin', mutation=(0.5, 1), 
                                      recombination=0.7):
        """差分进化算法优化"""
        try:
            # 创建目标函数
            def objective_function(x):
                # 执行用户提供的目标函数代码
                local_vars = {'x': x, 'np': np}
                exec(objective_function_code, {}, local_vars)
                return local_vars.get('result', float('inf'))
            
            # 运行差分进化算法
            result = differential_evolution(
                objective_function,
                bounds,
                maxiter=maxiter,
                popsize=popsize,
                seed=seed,
                strategy=strategy,
                mutation=mutation,
                recombination=recombination
            )
            
            # 生成结果ID
            result_id = str(uuid.uuid4())
            
            # 整理结果
            optimization_result = {
                'algorithm': 'differential_evolution',
                'success': result.success,
                'message': result.message,
                'optimal_solution': result.x.tolist(),
                'optimal_value': float(result.fun),
                'iterations': result.nit,
                'function_evaluations': result.nfev,
                'bounds': bounds,
                'parameters': {
                    'maxiter': maxiter,
                    'popsize': popsize,
                    'strategy': strategy,
                    'mutation': mutation,
                    'recombination': recombination
                }
            }
            
            # 保存结果
            self.optimization_results[result_id] = optimization_result
            result_path = self._save_optimization_result(result_id, optimization_result)
            
            # 更新元数据
            self.optimization_metadata[result_id] = {
                'name': f'差分进化_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
                'algorithm': 'differential_evolution',
                'result_path': result_path,
                'created_at': datetime.now().isoformat(),
                'success': result.success,
                'optimal_value': float(result.fun),
                'iterations': result.nit,
                'function_evaluations': result.nfev
            }
            
            self._save_optimization_metadata()
            
            logger.info(f"差分进化优化完成: {result_id}, 最优值: {result.fun:.6f}")
            
            return {
                'result_id': result_id,
                'success': result.success,
                'optimal_solution': result.x.tolist(),
                'optimal_value': float(result.fun),
                'iterations': result.nit,
                'function_evaluations': result.nfev,
                'message': result.message
            }
            
        except Exception as e:
            logger.error(f"差分进化优化失败: {str(e)}")
            raise Exception(f"差分进化优化失败: {str(e)}")
    
    def slsqp_optimize(self, objective_function_code, x0, bounds=None, 
                      constraints=None, options=None):
        """SLSQP算法优化"""
        try:
            # 创建目标函数
            def objective_function(x):
                local_vars = {'x': x, 'np': np}
                exec(objective_function_code, {}, local_vars)
                return local_vars.get('result', float('inf'))
            
            # 处理约束条件
            constraint_objects = []
            if constraints:
                for constraint in constraints:
                    if constraint['type'] == 'eq':
                        def eq_constraint(x, code=constraint['code']):
                            local_vars = {'x': x, 'np': np}
                            exec(code, {}, local_vars)
                            return local_vars.get('result', 0)
                        constraint_objects.append({'type': 'eq', 'fun': eq_constraint})
                    elif constraint['type'] == 'ineq':
                        def ineq_constraint(x, code=constraint['code']):
                            local_vars = {'x': x, 'np': np}
                            exec(code, {}, local_vars)
                            return local_vars.get('result', 0)
                        constraint_objects.append({'type': 'ineq', 'fun': ineq_constraint})
            
            # 运行SLSQP算法
            result = minimize(
                objective_function,
                x0,
                method='SLSQP',
                bounds=bounds,
                constraints=constraint_objects,
                options=options or {}
            )
            
            # 生成结果ID
            result_id = str(uuid.uuid4())
            
            # 整理结果
            optimization_result = {
                'algorithm': 'slsqp',
                'success': result.success,
                'message': result.message,
                'optimal_solution': result.x.tolist(),
                'optimal_value': float(result.fun),
                'iterations': result.nit,
                'function_evaluations': result.nfev,
                'initial_point': x0,
                'bounds': bounds,
                'constraints': constraints,
                'options': options
            }
            
            # 保存结果
            self.optimization_results[result_id] = optimization_result
            result_path = self._save_optimization_result(result_id, optimization_result)
            
            # 更新元数据
            self.optimization_metadata[result_id] = {
                'name': f'SLSQP_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
                'algorithm': 'slsqp',
                'result_path': result_path,
                'created_at': datetime.now().isoformat(),
                'success': result.success,
                'optimal_value': float(result.fun),
                'iterations': result.nit,
                'function_evaluations': result.nfev
            }
            
            self._save_optimization_metadata()
            
            logger.info(f"SLSQP优化完成: {result_id}, 最优值: {result.fun:.6f}")
            
            return {
                'result_id': result_id,
                'success': result.success,
                'optimal_solution': result.x.tolist(),
                'optimal_value': float(result.fun),
                'iterations': result.nit,
                'function_evaluations': result.nfev,
                'message': result.message
            }
            
        except Exception as e:
            logger.error(f"SLSQP优化失败: {str(e)}")
            raise Exception(f"SLSQP优化失败: {str(e)}")
    
    def genetic_algorithm_optimize(self, objective_function_code, bounds, 
                                 population_size=50, generations=100, 
                                 crossover_prob=0.8, mutation_prob=0.1, 
                                 tournament_size=3, seed=None):
        """遗传算法优化"""
        try:
            if not DEAP_AVAILABLE:
                raise Exception("DEAP库未安装，无法使用遗传算法")
            
            # 设置随机种子
            if seed is not None:
                np.random.seed(seed)
            
            # 创建适应度类和个体类
            if not hasattr(creator, "FitnessMin"):
                creator.create("FitnessMin", base.Fitness, weights=(-1.0,))
            if not hasattr(creator, "Individual"):
                creator.create("Individual", list, fitness=creator.FitnessMin)
            
            # 创建工具箱
            toolbox = base.Toolbox()
            
            # 定义个体生成函数
            def create_individual():
                return [np.random.uniform(bound[0], bound[1]) for bound in bounds]
            
            toolbox.register("individual", tools.initIterate, creator.Individual, create_individual)
            toolbox.register("population", tools.initRepeat, list, toolbox.individual)
            
            # 定义评估函数
            def evaluate(individual):
                x = np.array(individual)
                local_vars = {'x': x, 'np': np}
                exec(objective_function_code, {}, local_vars)
                return (local_vars.get('result', float('inf')),)
            
            toolbox.register("evaluate", evaluate)
            toolbox.register("mate", tools.cxBlend, alpha=0.5)
            toolbox.register("mutate", tools.mutGaussian, mu=0, sigma=1, indpb=0.1)
            toolbox.register("select", tools.selTournament, tournsize=tournament_size)
            
            # 创建初始种群
            population = toolbox.population(n=population_size)
            
            # 评估初始种群
            fitnesses = list(map(toolbox.evaluate, population))
            for ind, fit in zip(population, fitnesses):
                ind.fitness.values = fit
            
            # 记录统计信息
            stats = tools.Statistics(lambda ind: ind.fitness.values)
            stats.register("avg", np.mean)
            stats.register("min", np.min)
            stats.register("max", np.max)
            
            # 运行遗传算法
            population, logbook = algorithms.eaSimple(
                population, toolbox, 
                cxpb=crossover_prob, 
                mutpb=mutation_prob, 
                ngen=generations, 
                stats=stats, 
                verbose=False
            )
            
            # 找到最优个体
            best_individual = tools.selBest(population, 1)[0]
            best_fitness = best_individual.fitness.values[0]
            
            # 生成结果ID
            result_id = str(uuid.uuid4())
            
            # 整理结果
            optimization_result = {
                'algorithm': 'genetic_algorithm',
                'success': True,
                'optimal_solution': list(best_individual),
                'optimal_value': float(best_fitness),
                'generations': generations,
                'population_size': population_size,
                'bounds': bounds,
                'parameters': {
                    'population_size': population_size,
                    'generations': generations,
                    'crossover_prob': crossover_prob,
                    'mutation_prob': mutation_prob,
                    'tournament_size': tournament_size
                },
                'evolution_log': [dict(gen=record['gen'], avg=record['avg'], 
                                     min=record['min'], max=record['max']) 
                                for record in logbook]
            }
            
            # 保存结果
            self.optimization_results[result_id] = optimization_result
            result_path = self._save_optimization_result(result_id, optimization_result)
            
            # 更新元数据
            self.optimization_metadata[result_id] = {
                'name': f'遗传算法_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
                'algorithm': 'genetic_algorithm',
                'result_path': result_path,
                'created_at': datetime.now().isoformat(),
                'success': True,
                'optimal_value': float(best_fitness),
                'generations': generations,
                'population_size': population_size
            }
            
            self._save_optimization_metadata()
            
            logger.info(f"遗传算法优化完成: {result_id}, 最优值: {best_fitness:.6f}")
            
            return {
                'result_id': result_id,
                'success': True,
                'optimal_solution': list(best_individual),
                'optimal_value': float(best_fitness),
                'generations': generations,
                'population_size': population_size,
                'evolution_log': optimization_result['evolution_log']
            }
            
        except Exception as e:
            logger.error(f"遗传算法优化失败: {str(e)}")
            raise Exception(f"遗传算法优化失败: {str(e)}")
    
    def particle_swarm_optimize(self, objective_function_code, bounds, 
                              n_particles=30, max_iterations=100, 
                              w=0.5, c1=1.5, c2=1.5, seed=None):
        """粒子群优化算法"""
        try:
            # 设置随机种子
            if seed is not None:
                np.random.seed(seed)
            
            # 初始化参数
            n_dimensions = len(bounds)
            lower_bounds = np.array([bound[0] for bound in bounds])
            upper_bounds = np.array([bound[1] for bound in bounds])
            
            # 初始化粒子位置和速度
            positions = np.random.uniform(lower_bounds, upper_bounds, (n_particles, n_dimensions))
            velocities = np.random.uniform(-1, 1, (n_particles, n_dimensions))
            
            # 初始化个体最优和全局最优
            personal_best_positions = positions.copy()
            personal_best_values = np.full(n_particles, float('inf'))
            global_best_position = None
            global_best_value = float('inf')
            
            # 目标函数
            def objective_function(x):
                local_vars = {'x': x, 'np': np}
                exec(objective_function_code, {}, local_vars)
                return local_vars.get('result', float('inf'))
            
            # 记录迭代历史
            iteration_history = []
            
            # 主循环
            for iteration in range(max_iterations):
                for i in range(n_particles):
                    # 评估当前位置
                    current_value = objective_function(positions[i])
                    
                    # 更新个体最优
                    if current_value < personal_best_values[i]:
                        personal_best_values[i] = current_value
                        personal_best_positions[i] = positions[i].copy()
                    
                    # 更新全局最优
                    if current_value < global_best_value:
                        global_best_value = current_value
                        global_best_position = positions[i].copy()
                
                # 更新速度和位置
                for i in range(n_particles):
                    # 更新速度
                    r1, r2 = np.random.random(2)
                    velocities[i] = (w * velocities[i] + 
                                   c1 * r1 * (personal_best_positions[i] - positions[i]) +
                                   c2 * r2 * (global_best_position - positions[i]))
                    
                    # 更新位置
                    positions[i] += velocities[i]
                    
                    # 边界处理
                    positions[i] = np.clip(positions[i], lower_bounds, upper_bounds)
                
                # 记录迭代信息
                avg_value = np.mean([objective_function(pos) for pos in positions])
                iteration_history.append({
                    'iteration': iteration,
                    'global_best_value': float(global_best_value),
                    'average_value': float(avg_value)
                })
            
            # 生成结果ID
            result_id = str(uuid.uuid4())
            
            # 整理结果
            optimization_result = {
                'algorithm': 'particle_swarm',
                'success': True,
                'optimal_solution': global_best_position.tolist(),
                'optimal_value': float(global_best_value),
                'iterations': max_iterations,
                'n_particles': n_particles,
                'bounds': bounds,
                'parameters': {
                    'n_particles': n_particles,
                    'max_iterations': max_iterations,
                    'w': w,
                    'c1': c1,
                    'c2': c2
                },
                'iteration_history': iteration_history
            }
            
            # 保存结果
            self.optimization_results[result_id] = optimization_result
            result_path = self._save_optimization_result(result_id, optimization_result)
            
            # 更新元数据
            self.optimization_metadata[result_id] = {
                'name': f'粒子群_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
                'algorithm': 'particle_swarm',
                'result_path': result_path,
                'created_at': datetime.now().isoformat(),
                'success': True,
                'optimal_value': float(global_best_value),
                'iterations': max_iterations,
                'n_particles': n_particles
            }
            
            self._save_optimization_metadata()
            
            logger.info(f"粒子群优化完成: {result_id}, 最优值: {global_best_value:.6f}")
            
            return {
                'result_id': result_id,
                'success': True,
                'optimal_solution': global_best_position.tolist(),
                'optimal_value': float(global_best_value),
                'iterations': max_iterations,
                'n_particles': n_particles,
                'iteration_history': iteration_history
            }
            
        except Exception as e:
            logger.error(f"粒子群优化失败: {str(e)}")
            raise Exception(f"粒子群优化失败: {str(e)}")
    
    def hyperparameter_tuning(self, model_type, data_id, target_column, 
                            param_grid, cv=5, scoring='accuracy', 
                            search_type='grid', n_iter=10, random_state=42):
        """超参数调优"""
        try:
            if not self.data_service or not self.model_service:
                raise Exception("数据服务或模型服务未初始化")
            
            df = self.data_service.get_dataset(data_id)
            if df is None:
                raise Exception(f"数据集不存在: {data_id}")
            
            if target_column not in df.columns:
                raise Exception(f"目标列不存在: {target_column}")
            
            # 准备数据
            X = df.drop(columns=[target_column])
            y = df[target_column]
            
            # 处理分类特征
            from sklearn.preprocessing import LabelEncoder
            categorical_columns = X.select_dtypes(include=['object']).columns
            if len(categorical_columns) > 0:
                for col in categorical_columns:
                    le = LabelEncoder()
                    X[col] = le.fit_transform(X[col].astype(str))
            
            # 处理目标变量
            if y.dtype == 'object':
                target_encoder = LabelEncoder()
                y = target_encoder.fit_transform(y)
            
            # 选择模型
            if model_type == 'decision_tree':
                from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
                if scoring in ['accuracy', 'precision', 'recall', 'f1']:
                    model = DecisionTreeClassifier(random_state=random_state)
                else:
                    model = DecisionTreeRegressor(random_state=random_state)
            elif model_type == 'random_forest':
                from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
                if scoring in ['accuracy', 'precision', 'recall', 'f1']:
                    model = RandomForestClassifier(random_state=random_state)
                else:
                    model = RandomForestRegressor(random_state=random_state)
            else:
                raise Exception(f"不支持的模型类型: {model_type}")
            
            # 执行超参数搜索
            if search_type == 'grid':
                search = GridSearchCV(
                    model, param_grid, cv=cv, scoring=scoring, 
                    n_jobs=-1, verbose=0
                )
            elif search_type == 'random':
                search = RandomizedSearchCV(
                    model, param_grid, cv=cv, scoring=scoring,
                    n_iter=n_iter, random_state=random_state,
                    n_jobs=-1, verbose=0
                )
            else:
                raise Exception(f"不支持的搜索类型: {search_type}")
            
            # 执行搜索
            search.fit(X, y)
            
            # 生成结果ID
            result_id = str(uuid.uuid4())
            
            # 整理结果
            optimization_result = {
                'algorithm': 'hyperparameter_tuning',
                'model_type': model_type,
                'search_type': search_type,
                'best_params': search.best_params_,
                'best_score': float(search.best_score_),
                'cv_results': {
                    'mean_test_score': search.cv_results_['mean_test_score'].tolist(),
                    'std_test_score': search.cv_results_['std_test_score'].tolist(),
                    'params': search.cv_results_['params']
                },
                'data_id': data_id,
                'target_column': target_column,
                'scoring': scoring,
                'cv_folds': cv,
                'param_grid': param_grid
            }
            
            # 保存结果
            self.optimization_results[result_id] = optimization_result
            result_path = self._save_optimization_result(result_id, optimization_result)
            
            # 更新元数据
            self.optimization_metadata[result_id] = {
                'name': f'超参数调优_{model_type}_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
                'algorithm': 'hyperparameter_tuning',
                'model_type': model_type,
                'result_path': result_path,
                'created_at': datetime.now().isoformat(),
                'best_score': float(search.best_score_),
                'search_type': search_type,
                'cv_folds': cv
            }
            
            self._save_optimization_metadata()
            
            logger.info(f"超参数调优完成: {result_id}, 最佳得分: {search.best_score_:.4f}")
            
            return {
                'result_id': result_id,
                'model_type': model_type,
                'best_params': search.best_params_,
                'best_score': float(search.best_score_),
                'search_type': search_type,
                'cv_folds': cv,
                'scoring': scoring
            }
            
        except Exception as e:
            logger.error(f"超参数调优失败: {str(e)}")
            raise Exception(f"超参数调优失败: {str(e)}")
    
    def get_optimization_result(self, result_id):
        """获取优化结果"""
        try:
            if result_id not in self.optimization_results:
                raise Exception(f"优化结果不存在: {result_id}")
            
            return self.optimization_results[result_id]
            
        except Exception as e:
            logger.error(f"获取优化结果失败: {str(e)}")
            raise Exception(f"获取优化结果失败: {str(e)}")
    
    def list_optimization_results(self, algorithm=None):
        """列出所有优化结果"""
        try:
            results_info = []
            
            for result_id, meta in self.optimization_metadata.items():
                if algorithm is None or meta.get('algorithm') == algorithm:
                    results_info.append({
                        'result_id': result_id,
                        'name': meta.get('name', 'Unknown'),
                        'algorithm': meta.get('algorithm', 'Unknown'),
                        'created_at': meta.get('created_at'),
                        'success': meta.get('success', False),
                        'optimal_value': meta.get('optimal_value'),
                        'best_score': meta.get('best_score')
                    })
            
            return results_info
            
        except Exception as e:
            logger.error(f"列出优化结果失败: {str(e)}")
            raise Exception(f"列出优化结果失败: {str(e)}")
    
    def compare_optimization_results(self, result_ids):
        """比较多个优化结果"""
        try:
            comparison = []
            
            for result_id in result_ids:
                if result_id in self.optimization_results:
                    result = self.optimization_results[result_id]
                    meta = self.optimization_metadata[result_id]
                    
                    comparison.append({
                        'result_id': result_id,
                        'name': meta.get('name', 'Unknown'),
                        'algorithm': result.get('algorithm', 'Unknown'),
                        'optimal_value': result.get('optimal_value') or result.get('best_score'),
                        'optimal_solution': result.get('optimal_solution') or result.get('best_params'),
                        'success': result.get('success', False),
                        'iterations': result.get('iterations') or result.get('generations'),
                        'created_at': meta.get('created_at')
                    })
            
            return comparison
            
        except Exception as e:
            logger.error(f"比较优化结果失败: {str(e)}")
            raise Exception(f"比较优化结果失败: {str(e)}")
    
    def delete_optimization_result(self, result_id):
        """删除优化结果"""
        try:
            if result_id not in self.optimization_results:
                return False
            
            # 从内存中删除
            del self.optimization_results[result_id]
            
            # 删除文件
            meta = self.optimization_metadata.get(result_id, {})
            result_path = meta.get('result_path')
            if result_path and os.path.exists(result_path):
                os.remove(result_path)
            
            # 删除元数据
            if result_id in self.optimization_metadata:
                del self.optimization_metadata[result_id]
            
            self._save_optimization_metadata()
            
            logger.info(f"优化结果已删除: {result_id}")
            return True
            
        except Exception as e:
            logger.error(f"删除优化结果失败: {str(e)}")
            raise Exception(f"删除优化结果失败: {str(e)}")
    
    def export_optimization_result(self, result_id, format_type='json'):
        """导出优化结果"""
        try:
            if result_id not in self.optimization_results:
                raise Exception(f"优化结果不存在: {result_id}")
            
            result = self.optimization_results[result_id]
            meta = self.optimization_metadata[result_id]
            
            export_data = {
                'metadata': meta,
                'result': result
            }
            
            # 生成导出文件路径
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            if format_type == 'json':
                export_path = os.path.join(self.optimize_dir, f'export_{result_id}_{timestamp}.json')
                with open(export_path, 'w', encoding='utf-8') as f:
                    json.dump(export_data, f, ensure_ascii=False, indent=2, default=str)
            else:
                raise Exception(f"不支持的导出格式: {format_type}")
            
            logger.info(f"优化结果已导出: {export_path}")
            
            return {
                'export_path': export_path,
                'format': format_type,
                'file_size': os.path.getsize(export_path)
            }
            
        except Exception as e:
            logger.error(f"导出优化结果失败: {str(e)}")
            raise Exception(f"导出优化结果失败: {str(e)}")