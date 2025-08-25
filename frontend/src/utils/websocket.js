import { ElMessage } from "element-plus";

class WebSocketClient {
  constructor() {
    this.ws = null;
    this.url = "";
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 5;
    this.reconnectInterval = 3000;
    this.heartbeatInterval = 30000;
    this.heartbeatTimer = null;
    this.isConnected = false;
    this.listeners = new Map();
    this.messageQueue = [];
  }

  // 连接WebSocket
  connect(url) {
    this.url = url;

    try {
      this.ws = new WebSocket(url);

      this.ws.onopen = this.onOpen.bind(this);
      this.ws.onmessage = this.onMessage.bind(this);
      this.ws.onclose = this.onClose.bind(this);
      this.ws.onerror = this.onError.bind(this);
    } catch (error) {
      console.error("WebSocket连接失败:", error);
      this.scheduleReconnect();
    }
  }

  // 连接成功
  onOpen(event) {
    console.log("WebSocket连接成功");
    this.isConnected = true;
    this.reconnectAttempts = 0;

    // 开始心跳
    this.startHeartbeat();

    // 发送队列中的消息
    this.flushMessageQueue();

    // 触发连接成功事件
    this.emit("connected", event);
  }

  // 接收消息
  onMessage(event) {
    try {
      const data = JSON.parse(event.data);
      console.log("WebSocket收到消息:", data);

      // 处理心跳响应
      if (data.type === "pong") {
        return;
      }

      // 触发消息事件
      this.emit("message", data);

      // 根据消息类型触发特定事件
      if (data.type) {
        this.emit(data.type, data);
      }
    } catch (error) {
      console.error("解析WebSocket消息失败:", error);
    }
  }

  // 连接关闭
  onClose(event) {
    console.log("WebSocket连接关闭:", event.code, event.reason);
    this.isConnected = false;
    this.stopHeartbeat();

    // 触发断开连接事件
    this.emit("disconnected", event);

    // 如果不是主动关闭，尝试重连
    if (event.code !== 1000) {
      this.scheduleReconnect();
    }
  }

  // 连接错误
  onError(event) {
    console.error("WebSocket连接错误:", event);
    this.emit("error", event);
  }

  // 发送消息
  send(data) {
    const message = typeof data === "string" ? data : JSON.stringify(data);

    if (this.isConnected && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(message);
    } else {
      // 连接未就绪，加入队列
      this.messageQueue.push(message);
      console.warn("WebSocket未连接，消息已加入队列");
    }
  }

  // 发送队列中的消息
  flushMessageQueue() {
    while (this.messageQueue.length > 0 && this.isConnected) {
      const message = this.messageQueue.shift();
      this.ws.send(message);
    }
  }

  // 关闭连接
  close() {
    if (this.ws) {
      this.ws.close(1000, "主动关闭");
    }
    this.stopHeartbeat();
    this.isConnected = false;
  }

  // 开始心跳
  startHeartbeat() {
    this.stopHeartbeat();
    this.heartbeatTimer = setInterval(() => {
      if (this.isConnected) {
        this.send({ type: "ping", timestamp: Date.now() });
      }
    }, this.heartbeatInterval);
  }

  // 停止心跳
  stopHeartbeat() {
    if (this.heartbeatTimer) {
      clearInterval(this.heartbeatTimer);
      this.heartbeatTimer = null;
    }
  }

  // 安排重连
  scheduleReconnect() {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      console.error("WebSocket重连次数已达上限");
      ElMessage.error("WebSocket连接失败，请刷新页面重试");
      return;
    }

    this.reconnectAttempts++;
    console.log(
      `WebSocket将在${this.reconnectInterval}ms后进行第${this.reconnectAttempts}次重连`,
    );

    setTimeout(() => {
      if (!this.isConnected) {
        this.connect(this.url);
      }
    }, this.reconnectInterval);
  }

  // 添加事件监听器
  on(event, callback) {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, []);
    }
    this.listeners.get(event).push(callback);
  }

  // 移除事件监听器
  off(event, callback) {
    if (this.listeners.has(event)) {
      const callbacks = this.listeners.get(event);
      const index = callbacks.indexOf(callback);
      if (index > -1) {
        callbacks.splice(index, 1);
      }
    }
  }

  // 触发事件
  emit(event, data) {
    if (this.listeners.has(event)) {
      this.listeners.get(event).forEach((callback) => {
        try {
          callback(data);
        } catch (error) {
          console.error(`WebSocket事件处理器错误 (${event}):`, error);
        }
      });
    }
  }

  // 订阅流程执行状态
  subscribeFlowExecution(executionId) {
    this.send({
      type: "subscribe",
      channel: "flow_execution",
      execution_id: executionId,
    });
  }

  // 取消订阅流程执行状态
  unsubscribeFlowExecution(executionId) {
    this.send({
      type: "unsubscribe",
      channel: "flow_execution",
      execution_id: executionId,
    });
  }

  // 订阅节点执行状态
  subscribeNodeExecution(nodeId) {
    this.send({
      type: "subscribe",
      channel: "node_execution",
      node_id: nodeId,
    });
  }

  // 取消订阅节点执行状态
  unsubscribeNodeExecution(nodeId) {
    this.send({
      type: "unsubscribe",
      channel: "node_execution",
      node_id: nodeId,
    });
  }
}

// 创建全局WebSocket实例
const wsClient = new WebSocketClient();

// 默认导出
export default wsClient;
