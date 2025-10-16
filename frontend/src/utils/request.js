import axios from "axios";
import { ElMessage } from "element-plus";

// 创建axios实例
const request = axios.create({
  baseURL: "/", // 后端API基础URL
  timeout: 60000, // 请求超时时间
  headers: {
    "Content-Type": "application/json",
  },
});

// 请求拦截器
request.interceptors.request.use(
  (config) => {
    // 在发送请求之前做些什么
    console.log("发送请求:", config.method?.toUpperCase(), config.url);
    console.log(config, 'configconfig')
    return config;
  },
  (error) => {
    // 对请求错误做些什么
    console.error("请求错误:", error);
    return Promise.reject(error);
  },
);

// 响应拦截器
request.interceptors.response.use(
  (response) => {
    // 对响应数据做点什么
    const { data } = response;

    // 如果响应成功
    if (data.success) {
      return data;
    } else {
      // 业务错误
      const errorMsg = data.error || "请求失败";
      ElMessage.error(errorMsg);
      return Promise.reject(new Error(errorMsg));
    }
  },
  (error) => {
    // 对响应错误做点什么
    console.error("响应错误:", error);

    let errorMsg = "网络错误";

    if (error.response) {
      // 服务器响应了错误状态码
      const { status, data } = error.response;
      console.log(status, data, 'status, data')
      switch (status) {
        case 400:
          errorMsg = data.message || "请求参数错误";
          break;
        case 401:
          errorMsg = "未授权访问";
          break;
        case 403:
          errorMsg = "禁止访问";
          break;
        case 404:
          errorMsg = "请求的资源不存在";
          break;
        case 500:
          errorMsg = data.message || "服务器内部错误";
          break;
        default:
          errorMsg = data.message || `请求失败 (${status})`;
      }
    } else if (error.request) {
      // 请求已发出但没有收到响应
      errorMsg = "网络连接超时，请检查网络连接";
    } else {
      // 其他错误
      errorMsg = error.message || "请求失败";
    }

    ElMessage.error(errorMsg);
    return Promise.reject(error);
  },
);

export default request;

// 导出常用的请求方法
export const get = (url, params) => {
  return request({
    method: "GET",
    url,
    params,
  });
};

export const post = (url, data) => {
  return request({
    method: "POST",
    url,
    data,
  });
};

export const put = (url, data) => {
  return request({
    method: "PUT",
    url,
    data,
  });
};

export const del = (url, params) => {
  return request({
    method: "DELETE",
    url,
    params,
  });
};

// 文件上传方法
export const upload = (url, formData, onUploadProgress) => {
  return request({
    method: "POST",
    url,
    data: formData,
    headers: {
      "Content-Type": "multipart/form-data",
    },
    onUploadProgress,
  });
};
