import { io } from 'socket.io-client';

class WebSocketClient {
  constructor() {
    this.socket = null;
    this.url = '';
    this.isConnected = false;
    this.eventListeners = new Map();
    this.subscriptions = new Set();
  }

  connect(url) {
    // Remove /ws suffix if present and use Socket.IO default path
    this.url = url.replace('/ws', '');

    this.socket = io(this.url, {
      transports: ['websocket', 'polling'],
      upgrade: true,
      rememberUpgrade: true
    });

    this.socket.on('connect', () => {
      console.log('Socket.IO connected');
      this.isConnected = true;
      this.emit('connect');
    });

    this.socket.on('disconnect', (reason) => {
      console.log('Socket.IO disconnected:', reason);
      this.isConnected = false;
      this.emit('disconnect', { reason });
    });

    this.socket.on('connect_error', (error) => {
      console.error('Socket.IO connection error:', error);
      this.emit('error', error);
    });

    // Handle custom events
    this.socket.on('flow_status_update', (data) => {
      this.emit('flow_status_update', data);
    });

    this.socket.on('node_status_update', (data) => {
      this.emit('node_status_update', data);
    });

    this.socket.on('execution_complete', (data) => {
      this.emit('execution_complete', data);
    });

    this.socket.on('execution_error', (data) => {
      this.emit('execution_error', data);
    });

    this.socket.on('subscription_confirmed', (data) => {
      this.emit('subscription_confirmed', data);
    });

    this.socket.on('unsubscription_confirmed', (data) => {
      this.emit('unsubscription_confirmed', data);
    });

    this.socket.on('execution_status', (data) => {
      this.emit('execution_status', data);
    });

    this.socket.on('system_status_update', (data) => {
      this.emit('system_status_update', data);
    });

    this.socket.on('instance_update', (data) => {
      console.log('WebSocket客户端收到instance_update:', data);
      this.emit('instance_update', data);
    });

    this.socket.on('subscribed', (data) => {
      this.emit('subscribed', data);
    });

    this.socket.on('unsubscribed', (data) => {
      this.emit('unsubscribed', data);
    });
  }

  send(data) {
    if (this.isConnected && this.socket) {
      try {
        const { type, payload } = data;
        this.socket.emit(type, payload);
      } catch (error) {
        console.error('Failed to send message:', error);
      }
    } else {
      console.warn('Socket.IO is not connected');
    }
  }

  close() {
    if (this.socket) {
      this.socket.disconnect();
    }
  }

  on(event, callback) {
    if (!this.eventListeners.has(event)) {
      this.eventListeners.set(event, []);
    }
    this.eventListeners.get(event).push(callback);
  }

  off(event, callback) {
    if (this.eventListeners.has(event)) {
      const listeners = this.eventListeners.get(event);
      const index = listeners.indexOf(callback);
      if (index > -1) {
        listeners.splice(index, 1);
      }
    }
  }

  emit(event, data) {
    if (this.eventListeners.has(event)) {
      this.eventListeners.get(event).forEach(callback => {
        try {
          callback(data);
        } catch (error) {
          console.error(`Error in event listener for ${event}:`, error);
        }
      });
    }
  }

  // Flow subscription methods
  subscribeToFlowExecution(flowInstanceId) {
    if (this.subscriptions.has(flowInstanceId)) {
      return;
    }

    this.subscriptions.add(flowInstanceId);
    if (this.socket) {
      this.socket.emit('subscribe_flow', { instance_id: flowInstanceId });
    }
  }

  unsubscribeFromFlowExecution(flowInstanceId) {
    if (!this.subscriptions.has(flowInstanceId)) {
      return;
    }

    this.subscriptions.delete(flowInstanceId);
    if (this.socket) {
      this.socket.emit('unsubscribe_flow', { instance_id: flowInstanceId });
    }
  }

  subscribeToNodeExecution(flowInstanceId, nodeId) {
    const subscriptionKey = `${flowInstanceId}:${nodeId}`;
    if (this.subscriptions.has(subscriptionKey)) {
      return;
    }

    this.subscriptions.add(subscriptionKey);
    if (this.socket) {
      this.socket.emit('subscribe_node', {
        instance_id: flowInstanceId,
        node_id: nodeId
      });
    }
  }

  unsubscribeFromNodeExecution(flowInstanceId, nodeId) {
    const subscriptionKey = `${flowInstanceId}:${nodeId}`;
    if (!this.subscriptions.has(subscriptionKey)) {
      return;
    }

    this.subscriptions.delete(subscriptionKey);
    if (this.socket) {
      this.socket.emit('unsubscribe_node', {
        instance_id: flowInstanceId,
        node_id: nodeId
      });
    }
  }

  getExecutionStatus(executionId) {
    if (this.socket) {
      this.socket.emit('get_execution_status', { execution_id: executionId });
    }
  }

  // Legacy method compatibility
  subscribeFlowExecution(executionId) {
    this.subscribeToFlowExecution(executionId);
  }

  unsubscribeFlowExecution(executionId) {
    this.unsubscribeFromFlowExecution(executionId);
  }

  subscribeNodeExecution(nodeId) {
    // For backward compatibility, assume flowInstanceId is the same as nodeId
    this.subscribeToNodeExecution(nodeId, nodeId);
  }

  unsubscribeNodeExecution(nodeId) {
    // For backward compatibility, assume flowInstanceId is the same as nodeId
    this.unsubscribeFromNodeExecution(nodeId, nodeId);
  }
}

// 创建全局WebSocket实例
const wsClient = new WebSocketClient();

// 默认导出
export default wsClient;
