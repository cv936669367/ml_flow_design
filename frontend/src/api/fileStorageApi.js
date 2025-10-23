/*
 * @Author: H_x
 * @Date: 2025-10-13 12:40:33
 * @LastEditTime: 2025-10-23 13:13:24
 * @LastEditors: H_x
 * @Description: 
 * @FilePath: /ai_flow_design/frontend/src/api/fileStorageApi.js
 */
// MinIO 文件存储相关 API
import axios from 'axios';

/**
 * 获取MinIO文件的预签名下载URL
 * @param {string} bucket - 存储桶名称
 * @param {string} object_name - 对象名称（文件路径）
 * @returns {Promise<{code:number,data:{downloadUrl:string}}>} - 后端统一响应
 */
export const getDownloadUrl = async (bucket, object_name) => {
  const url = `/api/file-storage/download`;
  const resp = await axios.post(url, { bucket, object_name });
  return resp.data;
};

export default {
  getDownloadUrl,
};