import request from "@/utils/request";

// 优化算法相关API
export const optimizeApi = {
  // 差分进化算法
  differentialEvolution: {
    // 运行差分进化优化
    optimize(modelId, options = {}) {
      return request({
        method: "POST",
        url: "/api/optimize/differential_evolution",
        data: {
          model_id: modelId,
          bounds: options.bounds || [],
          objective_function: options.objective_function || "minimize",
          population_size: options.population_size || 15,
          max_iterations: options.max_iterations || 100,
          mutation_factor: options.mutation_factor || 0.8,
          crossover_probability: options.crossover_probability || 0.7,
          tolerance: options.tolerance || 1e-6,
          random_state: options.random_state || 42,
        },
      });
    },
  },

  // 粒子群优化算法
  particleSwarm: {
    // 运行粒子群优化
    optimize(modelId, options = {}) {
      return request({
        method: "POST",
        url: "/api/optimize/particle_swarm",
        data: {
          model_id: modelId,
          bounds: options.bounds || [],
          objective_function: options.objective_function || "minimize",
          swarm_size: options.swarm_size || 30,
          max_iterations: options.max_iterations || 100,
          inertia_weight: options.inertia_weight || 0.9,
          cognitive_coefficient: options.cognitive_coefficient || 2.0,
          social_coefficient: options.social_coefficient || 2.0,
          tolerance: options.tolerance || 1e-6,
          random_state: options.random_state || 42,
        },
      });
    },
  },

  // 遗传算法
  geneticAlgorithm: {
    // 运行遗传算法优化
    optimize(modelId, options = {}) {
      return request({
        method: "POST",
        url: "/api/optimize/genetic_algorithm",
        data: {
          model_id: modelId,
          bounds: options.bounds || [],
          objective_function: options.objective_function || "minimize",
          population_size: options.population_size || 50,
          max_generations: options.max_generations || 100,
          mutation_rate: options.mutation_rate || 0.1,
          crossover_rate: options.crossover_rate || 0.8,
          selection_method: options.selection_method || "tournament",
          elitism_ratio: options.elitism_ratio || 0.1,
          tolerance: options.tolerance || 1e-6,
          random_state: options.random_state || 42,
        },
      });
    },
  },

  // 模拟退火算法
  simulatedAnnealing: {
    // 运行模拟退火优化
    optimize(modelId, options = {}) {
      return request({
        method: "POST",
        url: "/api/optimize/simulated_annealing",
        data: {
          model_id: modelId,
          bounds: options.bounds || [],
          objective_function: options.objective_function || "minimize",
          initial_temperature: options.initial_temperature || 100.0,
          cooling_rate: options.cooling_rate || 0.95,
          min_temperature: options.min_temperature || 1e-8,
          max_iterations: options.max_iterations || 1000,
          step_size: options.step_size || 1.0,
          random_state: options.random_state || 42,
        },
      });
    },
  },

  // 贝叶斯优化
  bayesianOptimization: {
    // 运行贝叶斯优化
    optimize(modelId, options = {}) {
      return request({
        method: "POST",
        url: "/api/optimize/bayesian_optimization",
        data: {
          model_id: modelId,
          bounds: options.bounds || [],
          objective_function: options.objective_function || "minimize",
          n_initial_points: options.n_initial_points || 10,
          n_calls: options.n_calls || 50,
          acquisition_function: options.acquisition_function || "EI",
          kernel: options.kernel || "RBF",
          alpha: options.alpha || 1e-6,
          random_state: options.random_state || 42,
        },
      });
    },
  },

  // 网格搜索
  gridSearch: {
    // 运行网格搜索
    optimize(modelId, paramGrid, options = {}) {
      return request({
        method: "POST",
        url: "/api/optimize/grid_search",
        data: {
          model_id: modelId,
          param_grid: paramGrid,
          scoring: options.scoring || "accuracy",
          cv: options.cv || 5,
          n_jobs: options.n_jobs || -1,
          verbose: options.verbose || 1,
        },
      });
    },
  },

  // 随机搜索
  randomSearch: {
    // 运行随机搜索
    optimize(modelId, paramDistributions, options = {}) {
      return request({
        method: "POST",
        url: "/api/optimize/random_search",
        data: {
          model_id: modelId,
          param_distributions: paramDistributions,
          n_iter: options.n_iter || 100,
          scoring: options.scoring || "accuracy",
          cv: options.cv || 5,
          n_jobs: options.n_jobs || -1,
          random_state: options.random_state || 42,
          verbose: options.verbose || 1,
        },
      });
    },
  },

  // 通用优化操作

  // 获取优化结果
  getOptimizationResult(optimizationId) {
    return request({
      method: "GET",
      url: `/api/optimize/result/${optimizationId}`,
    });
  },

  // 获取优化状态
  getOptimizationStatus(optimizationId) {
    return request({
      method: "GET",
      url: `/api/optimize/status/${optimizationId}`,
    });
  },

  // 停止优化
  stopOptimization(optimizationId) {
    return request({
      method: "POST",
      url: `/api/optimize/stop/${optimizationId}`,
    });
  },

  // 列出优化历史
  listOptimizations(modelId = null) {
    return request({
      method: "GET",
      url: "/api/optimize/list",
      params: modelId ? { model_id: modelId } : {},
    });
  },

  // 删除优化结果
  deleteOptimization(optimizationId) {
    return request({
      method: "DELETE",
      url: `/api/optimize/delete/${optimizationId}`,
    });
  },

  // 比较优化结果
  compareOptimizations(optimizationIds) {
    return request({
      method: "POST",
      url: "/api/optimize/compare",
      data: {
        optimization_ids: optimizationIds,
      },
    });
  },

  // 导出优化结果
  exportOptimization(optimizationId, format = "json") {
    return request({
      method: "GET",
      url: `/api/optimize/export/${optimizationId}`,
      params: { format },
      responseType: "blob",
    });
  },

  // 应用优化结果到模型
  applyOptimizationToModel(optimizationId, modelId) {
    return request({
      method: "POST",
      url: `/api/optimize/apply/${optimizationId}`,
      data: {
        model_id: modelId,
      },
    });
  },
};

export default optimizeApi;
