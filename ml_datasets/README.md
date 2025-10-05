# 机器学习数据集

本文件夹包含三个用于不同机器学习任务的Excel数据文件，所有数据都是基于现实场景生成的模拟数据。

## 📁 文件列表

### 1. regression_house_price.xlsx - 多目标回归任务
**场景**: 房价预测（预测房价和租金）
- **数据量**: 1000条记录
- **特征数**: 14个特征变量
- **目标变量**: 2个（多目标回归）
  - `house_price_10k`: 房价（万元）
  - `monthly_rent`: 月租金（元）

**特征变量说明**:
- `time`: 时间戳
- `area_sqm`: 面积（平方米）
- `bedrooms`: 卧室数量
- `bathrooms`: 卫生间数量
- `floor`: 楼层
- `age_years`: 房龄（年）
- `distance_to_center_km`: 距离市中心距离（公里）
- `nearby_schools`: 附近学校数量
- `nearby_hospitals`: 附近医院数量
- `subway_distance_m`: 地铁距离（米）
- `parking_spaces`: 停车位数量
- `has_elevator`: 是否有电梯（0/1）
- `has_balcony`: 是否有阳台（0/1）
- `decoration_level`: 装修等级（1-3）

### 2. binary_customer_churn.xlsx - 二分类任务
**场景**: 客户流失预测
- **数据量**: 1200条记录
- **特征数**: 20个特征变量
- **目标变量**: 1个（二分类）
  - `churn`: 是否流失（0-未流失, 1-流失）
- **流失率**: 约54.4%

**特征变量说明**:
- `time`: 时间戳
- `customer_age`: 客户年龄
- `account_length_months`: 账户时长（月）
- `monthly_charges`: 月费用
- `total_charges`: 总费用
- `contract_type`: 合同类型（1-月付, 2-年付, 3-两年）
- `payment_method`: 支付方式（1-4）
- `internet_service`: 网络服务（0-无, 1-DSL, 2-光纤）
- `online_security`: 在线安全服务（0/1）
- `online_backup`: 在线备份服务（0/1）
- `device_protection`: 设备保护服务（0/1）
- `tech_support`: 技术支持服务（0/1）
- `streaming_tv`: 流媒体电视服务（0/1）
- `streaming_movies`: 流媒体电影服务（0/1）
- `paperless_billing`: 电子账单（0/1）
- `senior_citizen`: 是否老年客户（0/1）
- `partner`: 是否有伴侣（0/1）
- `dependents`: 是否有家属（0/1）
- `phone_service`: 电话服务（0/1）
- `multiple_lines`: 多线路服务（0/1）

### 3. multiclass_product_category.xlsx - 多分类任务
**场景**: 产品类别预测
- **数据量**: 1500条记录
- **特征数**: 19个特征变量
- **目标变量**: 1个（5分类）
  - `product_category`: 产品类别
    - 0: 电子产品 (16.5%)
    - 1: 服装 (36.4%)
    - 2: 家居用品 (10.1%)
    - 3: 图书 (8.5%)
    - 4: 运动用品 (28.5%)

**特征变量说明**:
- `time`: 时间戳
- `price`: 产品价格
- `weight_kg`: 重量（公斤）
- `length_cm`: 长度（厘米）
- `width_cm`: 宽度（厘米）
- `height_cm`: 高度（厘米）
- `brand_popularity`: 品牌知名度（1-10）
- `customer_rating`: 客户评分（1-5）
- `review_count`: 评论数量
- `discount_percentage`: 折扣百分比
- `is_bestseller`: 是否畅销商品（0/1）
- `has_warranty`: 是否有保修（0/1）
- `shipping_cost`: 运费
- `seller_rating`: 卖家评分（1-5）
- `days_since_launch`: 上市天数
- `seasonal_demand`: 季节性需求系数
- `competitor_count`: 竞争对手数量
- `marketing_spend`: 营销支出
- `return_rate`: 退货率（0-0.5）

## 🎯 数据特点

1. **时间序列格式**: 所有数据集都包含时间列，类似于你提供的示例格式
2. **目标变量位置**: 所有目标变量都放在最后几列
3. **现实场景**: 基于真实业务场景设计，特征之间有合理的相关性
4. **数据质量**: 包含适量的噪声，模拟真实数据的特点
5. **平衡性**: 分类任务的类别分布相对平衡

## 🔧 使用建议

1. **数据预处理**: 可能需要对数值特征进行标准化
2. **特征工程**: 可以基于现有特征创建新的组合特征
3. **模型选择**: 
   - 回归任务: 可尝试线性回归、随机森林、神经网络等
   - 分类任务: 可尝试逻辑回归、SVM、随机森林、梯度提升等
4. **评估指标**:
   - 回归: MAE, MSE, R²
   - 二分类: 准确率, 精确率, 召回率, F1-score, AUC
   - 多分类: 准确率, 宏平均F1, 混淆矩阵

## 📊 数据统计

| 数据集 | 样本数 | 特征数 | 目标数 | 任务类型 |
|--------|--------|--------|--------|----------|
| 房价预测 | 1000 | 14 | 2 | 多目标回归 |
| 客户流失 | 1200 | 20 | 1 | 二分类 |
| 产品分类 | 1500 | 19 | 1 | 多分类(5类) |

---
*数据生成时间: 2024年10月*
*所有数据均为模拟数据，仅用于机器学习实验和教学目的*