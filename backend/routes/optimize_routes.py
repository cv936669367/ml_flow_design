from flask import Blueprint, request, jsonify
import logging
from datetime import datetime

# 导入优化服务
from services.optimize_service import OptimizeService

optimize_bp = Blueprint('optimize', __name__)
logger = logging.getLogger(__name__)

@optimize_bp.route('/differential_evolution', methods=['POST'])
def differential_evolution():
    """差分进化算法优化"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        # 获取参数
        objective_function = data.get('objective_function')
        bounds = data.get('bounds')  # [(min1, max1), (min2, max2), ...]
        model_id = data.get('model_id')
        data_id = data.get('data_id')
        
        # 算法参数
        popsize = data.get('popsize', 15)
        maxiter = data.get('maxiter', 1000)
        mutation = data.get('mutation', 0.5)
        recombination = data.get('recombination', 0.7)
        seed = data.get('seed', 42)
        tolerance = data.get('tolerance', 0.01)
        
        # 自定义参数
        custom_params = data.get('custom_params', {})
        
        if not bounds:
            return jsonify({'error': '参数边界不能为空'}), 400
        
        # 执行差分进化优化
        optimize_service = OptimizeService()
        result = optimize_service.differential_evolution(
            objective_function=objective_function,
            bounds=bounds,
            model_id=model_id,
            data_id=data_id,
            popsize=popsize,
            maxiter=maxiter,
            mutation=mutation,
            recombination=recombination,
            seed=seed,
            tolerance=tolerance,
            custom_params=custom_params
        )
        
        logger.info(f"差分进化优化完成: 最优值 {result['fun']}")
        
        return jsonify({
            'success': True,
            'optimization_id': result['optimization_id'],
            'optimal_params': result['x'],
            'optimal_value': result['fun'],
            'iterations': result['nit'],
            'function_evaluations': result['nfev'],
            'success': result['success'],
            'message': result['message'],
            'convergence_history': result.get('convergence_history', []),
            'algorithm': 'differential_evolution'
        })
        
    except Exception as e:
        logger.error(f"差分进化优化失败: {str(e)}")
        return jsonify({'error': f'差分进化优化失败: {str(e)}'}), 500

@optimize_bp.route('/slsqp', methods=['POST'])
def slsqp_optimization():
    """SLSQP序列最小二乘规划优化"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        # 获取参数
        objective_function = data.get('objective_function')
        initial_guess = data.get('initial_guess')
        bounds = data.get('bounds')  # [(min1, max1), (min2, max2), ...]
        constraints = data.get('constraints', [])  # 约束条件
        model_id = data.get('model_id')
        data_id = data.get('data_id')
        
        # 算法参数
        maxiter = data.get('maxiter', 100)
        tolerance = data.get('tolerance', 1e-6)
        
        # 自定义参数
        custom_params = data.get('custom_params', {})
        
        if not initial_guess:
            return jsonify({'error': '初始猜测值不能为空'}), 400
        
        # 执行SLSQP优化
        optimize_service = OptimizeService()
        result = optimize_service.slsqp_optimization(
            objective_function=objective_function,
            initial_guess=initial_guess,
            bounds=bounds,
            constraints=constraints,
            model_id=model_id,
            data_id=data_id,
            maxiter=maxiter,
            tolerance=tolerance,
            custom_params=custom_params
        )
        
        logger.info(f"SLSQP优化完成: 最优值 {result['fun']}")
        
        return jsonify({
            'success': True,
            'optimization_id': result['optimization_id'],
            'optimal_params': result['x'],
            'optimal_value': result['fun'],
            'iterations': result['nit'],
            'function_evaluations': result['nfev'],
            'success': result['success'],
            'message': result['message'],
            'convergence_history': result.get('convergence_history', []),
            'algorithm': 'slsqp'
        })
        
    except Exception as e:
        logger.error(f"SLSQP优化失败: {str(e)}")
        return jsonify({'error': f'SLSQP优化失败: {str(e)}'}), 500

@optimize_bp.route('/genetic_algorithm', methods=['POST'])
def genetic_algorithm():
    """遗传算法优化"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        # 获取参数
        objective_function = data.get('objective_function')
        bounds = data.get('bounds')
        model_id = data.get('model_id')
        data_id = data.get('data_id')
        
        # 算法参数
        population_size = data.get('population_size', 50)
        generations = data.get('generations', 100)
        mutation_rate = data.get('mutation_rate', 0.1)
        crossover_rate = data.get('crossover_rate', 0.8)
        elite_size = data.get('elite_size', 5)
        seed = data.get('seed', 42)
        
        # 自定义参数
        custom_params = data.get('custom_params', {})
        
        if not bounds:
            return jsonify({'error': '参数边界不能为空'}), 400
        
        # 执行遗传算法优化
        optimize_service = OptimizeService()
        result = optimize_service.genetic_algorithm(
            objective_function=objective_function,
            bounds=bounds,
            model_id=model_id,
            data_id=data_id,
            population_size=population_size,
            generations=generations,
            mutation_rate=mutation_rate,
            crossover_rate=crossover_rate,
            elite_size=elite_size,
            seed=seed,
            custom_params=custom_params
        )
        
        logger.info(f"遗传算法优化完成: 最优值 {result['optimal_value']}")
        
        return jsonify({
            'success': True,
            'optimization_id': result['optimization_id'],
            'optimal_params': result['optimal_params'],
            'optimal_value': result['optimal_value'],
            'generations': result['generations'],
            'convergence_history': result.get('convergence_history', []),
            'final_population': result.get('final_population', []),
            'algorithm': 'genetic_algorithm'
        })
        
    except Exception as e:
        logger.error(f"遗传算法优化失败: {str(e)}")
        return jsonify({'error': f'遗传算法优化失败: {str(e)}'}), 500

@optimize_bp.route('/particle_swarm', methods=['POST'])
def particle_swarm_optimization():
    """粒子群优化算法"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        # 获取参数
        objective_function = data.get('objective_function')
        bounds = data.get('bounds')
        model_id = data.get('model_id')
        data_id = data.get('data_id')
        
        # 算法参数
        swarm_size = data.get('swarm_size', 30)
        max_iterations = data.get('max_iterations', 100)
        w = data.get('w', 0.5)  # 惯性权重
        c1 = data.get('c1', 1.5)  # 个体学习因子
        c2 = data.get('c2', 1.5)  # 社会学习因子
        seed = data.get('seed', 42)
        
        # 自定义参数
        custom_params = data.get('custom_params', {})
        
        if not bounds:
            return jsonify({'error': '参数边界不能为空'}), 400
        
        # 执行粒子群优化
        optimize_service = OptimizeService()
        result = optimize_service.particle_swarm_optimization(
            objective_function=objective_function,
            bounds=bounds,
            model_id=model_id,
            data_id=data_id,
            swarm_size=swarm_size,
            max_iterations=max_iterations,
            w=w,
            c1=c1,
            c2=c2,
            seed=seed,
            custom_params=custom_params
        )
        
        logger.info(f"粒子群优化完成: 最优值 {result['optimal_value']}")
        
        return jsonify({
            'success': True,
            'optimization_id': result['optimization_id'],
            'optimal_params': result['optimal_params'],
            'optimal_value': result['optimal_value'],
            'iterations': result['iterations'],
            'convergence_history': result.get('convergence_history', []),
            'swarm_history': result.get('swarm_history', []),
            'algorithm': 'particle_swarm'
        })
        
    except Exception as e:
        logger.error(f"粒子群优化失败: {str(e)}")
        return jsonify({'error': f'粒子群优化失败: {str(e)}'}), 500

@optimize_bp.route('/hyperparameter_tuning', methods=['POST'])
def hyperparameter_tuning():
    """超参数调优"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        model_type = data.get('model_type')
        data_id = data.get('data_id')
        target_column = data.get('target_column')
        param_grid = data.get('param_grid', {})
        cv_folds = data.get('cv_folds', 5)
        scoring = data.get('scoring', 'accuracy')
        n_jobs = data.get('n_jobs', -1)
        
        if not model_type:
            return jsonify({'error': '模型类型不能为空'}), 400
        
        if not data_id:
            return jsonify({'error': '数据ID不能为空'}), 400
        
        if not target_column:
            return jsonify({'error': '目标列不能为空'}), 400
        
        # 执行超参数调优
        optimize_service = OptimizeService()
        result = optimize_service.hyperparameter_tuning(
            model_type=model_type,
            data_id=data_id,
            target_column=target_column,
            param_grid=param_grid,
            cv_folds=cv_folds,
            scoring=scoring,
            n_jobs=n_jobs
        )
        
        logger.info(f"超参数调优完成: 最佳得分 {result['best_score']}")
        
        return jsonify({
            'success': True,
            'optimization_id': result['optimization_id'],
            'best_params': result['best_params'],
            'best_score': result['best_score'],
            'cv_results': result['cv_results'],
            'model_id': result['model_id'],
            'algorithm': 'hyperparameter_tuning'
        })
        
    except Exception as e:
        logger.error(f"超参数调优失败: {str(e)}")
        return jsonify({'error': f'超参数调优失败: {str(e)}'}), 500

@optimize_bp.route('/info/<optimization_id>', methods=['GET'])
def get_optimization_info(optimization_id):
    """获取优化结果信息"""
    try:
        optimize_service = OptimizeService()
        result = optimize_service.get_optimization_info(optimization_id)
        
        if not result:
            return jsonify({'error': '优化结果不存在'}), 404
        
        return jsonify({
            'success': True,
            'optimization_id': optimization_id,
            'algorithm': result['algorithm'],
            'optimal_params': result['optimal_params'],
            'optimal_value': result['optimal_value'],
            'convergence_history': result.get('convergence_history', []),
            'created_at': result['created_at'],
            'execution_time': result.get('execution_time'),
            'parameters': result.get('parameters', {})
        })
        
    except Exception as e:
        logger.error(f"获取优化信息失败: {str(e)}")
        return jsonify({'error': f'获取优化信息失败: {str(e)}'}), 500

@optimize_bp.route('/list', methods=['GET'])
def list_optimizations():
    """列出所有优化结果"""
    try:
        optimize_service = OptimizeService()
        optimizations = optimize_service.list_optimizations()
        
        return jsonify({
            'success': True,
            'optimizations': optimizations
        })
        
    except Exception as e:
        logger.error(f"列出优化结果失败: {str(e)}")
        return jsonify({'error': f'列出优化结果失败: {str(e)}'}), 500

@optimize_bp.route('/compare', methods=['POST'])
def compare_optimizations():
    """比较多个优化结果"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        optimization_ids = data.get('optimization_ids', [])
        
        if not optimization_ids:
            return jsonify({'error': '优化ID列表不能为空'}), 400
        
        # 比较优化结果
        optimize_service = OptimizeService()
        result = optimize_service.compare_optimizations(optimization_ids)
        
        return jsonify({
            'success': True,
            'comparison': result['comparison'],
            'best_optimization': result['best_optimization'],
            'summary_statistics': result['summary_statistics']
        })
        
    except Exception as e:
        logger.error(f"比较优化结果失败: {str(e)}")
        return jsonify({'error': f'比较优化结果失败: {str(e)}'}), 500

@optimize_bp.route('/delete/<optimization_id>', methods=['DELETE'])
def delete_optimization(optimization_id):
    """删除优化结果"""
    try:
        optimize_service = OptimizeService()
        success = optimize_service.delete_optimization(optimization_id)
        
        if not success:
            return jsonify({'error': '优化结果不存在'}), 404
        
        logger.info(f"优化结果已删除: {optimization_id}")
        
        return jsonify({
            'success': True,
            'message': '优化结果已删除'
        })
        
    except Exception as e:
        logger.error(f"删除优化结果失败: {str(e)}")
        return jsonify({'error': f'删除优化结果失败: {str(e)}'}), 500

@optimize_bp.route('/export/<optimization_id>', methods=['GET'])
def export_optimization(optimization_id):
    """导出优化结果"""
    try:
        format_type = request.args.get('format', 'json')  # json, csv, excel
        
        optimize_service = OptimizeService()
        result = optimize_service.export_optimization(optimization_id, format_type)
        
        if not result:
            return jsonify({'error': '优化结果不存在'}), 404
        
        return jsonify({
            'success': True,
            'export_path': result['export_path'],
            'format': format_type,
            'file_size': result['file_size']
        })
        
    except Exception as e:
        logger.error(f"导出优化结果失败: {str(e)}")
        return jsonify({'error': f'导出优化结果失败: {str(e)}'}), 500