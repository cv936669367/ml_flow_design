#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试WebSocket通信的API端点
"""

import time
import threading
from flask import Blueprint, request, jsonify
from websocket.events import get_websocket_manager
import logging

logger = logging.getLogger(__name__)

test_bp = Blueprint('test', __name__, url_prefix='/api/test')

@test_bp.route('/simulate_flow_execution', methods=['POST'])
def simulate_flow_execution():
    """
    模拟流程执行，测试WebSocket通信
    """
    try:
        data = request.get_json() or {}
        execution_id = data.get('execution_id', 'test-execution-001')
        instance_id = data.get('instance_id', 'test-instance')
        
        logger.info(f"开始模拟流程执行: execution_id={execution_id}, instance_id={instance_id}")
        
        # 启动异步执行模拟
        thread = threading.Thread(
            target=_simulate_execution_async,
            args=(execution_id, instance_id)
        )
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'success': True,
            'message': '流程执行模拟已启动',
            'data': {
                'execution_id': execution_id,
                'instance_id': instance_id
            }
        })
        
    except Exception as e:
        logger.error(f"模拟流程执行失败: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def _simulate_execution_async(execution_id: str, instance_id: str):
    """
    异步模拟流程执行
    """
    try:
        websocket_manager = get_websocket_manager()
        
        # 模拟流程开始
        logger.info(f"模拟流程开始: {execution_id}")
        websocket_manager.broadcast_flow_status_update(execution_id, {
            'status': 'running',
            'message': '流程开始执行',
            'progress': 0,
            'current_node': 'node_1'
        })
        
        # 模拟节点1执行
        time.sleep(2)
        logger.info(f"模拟节点1开始执行: {execution_id}")
        websocket_manager.broadcast_node_status_update('node_1', execution_id, {
            'status': 'running',
            'message': '节点1开始执行'
        })
        
        # 模拟节点1完成
        time.sleep(3)
        logger.info(f"模拟节点1执行完成: {execution_id}")
        websocket_manager.broadcast_node_status_update('node_1', execution_id, {
            'status': 'success',
            'message': '节点1执行成功',
            'output_data': {
                'result': '节点1的输出结果',
                'timestamp': time.time()
            },
            'execution_time': 3000
        })
        
        # 更新流程进度
        websocket_manager.broadcast_flow_status_update(execution_id, {
            'status': 'running',
            'message': '流程执行中',
            'progress': 50,
            'current_node': 'node_2'
        })
        
        # 模拟节点2执行
        time.sleep(2)
        logger.info(f"模拟节点2开始执行: {execution_id}")
        websocket_manager.broadcast_node_status_update('node_2', execution_id, {
            'status': 'running',
            'message': '节点2开始执行'
        })
        
        # 模拟节点2完成
        time.sleep(2)
        logger.info(f"模拟节点2执行完成: {execution_id}")
        websocket_manager.broadcast_node_status_update('node_2', execution_id, {
            'status': 'success',
            'message': '节点2执行成功',
            'output_data': {
                'result': '节点2的输出结果',
                'processed_data': [1, 2, 3, 4, 5]
            },
            'execution_time': 2000
        })
        
        # 流程完成
        time.sleep(1)
        logger.info(f"模拟流程完成: {execution_id}")
        websocket_manager.broadcast_flow_status_update(execution_id, {
            'status': 'completed',
            'message': '流程执行完成',
            'progress': 100,
            'total_time': 8000
        })
        
        logger.info(f"流程执行模拟完成: {execution_id}")
        
    except Exception as e:
        logger.error(f"模拟流程执行异常: {str(e)}")
        try:
            websocket_manager = get_websocket_manager()
            websocket_manager.broadcast_flow_status_update(execution_id, {
                'status': 'error',
                'message': f'流程执行失败: {str(e)}',
                'error': str(e)
            })
        except:
            pass

@test_bp.route('/websocket_stats', methods=['GET'])
def get_websocket_stats():
    """
    获取WebSocket连接统计信息
    """
    try:
        websocket_manager = get_websocket_manager()
        stats = websocket_manager.get_connection_stats()
        
        return jsonify({
            'success': True,
            'data': stats
        })
        
    except Exception as e:
        logger.error(f"获取WebSocket统计信息失败: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500