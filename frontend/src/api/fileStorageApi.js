/*
 * @Author: H_x
 * @Date: 2025-10-13 12:40:33
 * @LastEditTime: 2025-10-13 12:40:59
 * @LastEditors: H_x
 * @Description: 
 * @FilePath: /ai_flow_design/frontend/src/api/fileStorageApi.js
 */
// MinIO 文件存储相关 API
import axios from 'axios';

/**
 * 获取MinIO文件的预签名下载URL
 * @param {string} bucket - 存储桶名称
 * @param {string} objectName - 对象名称（文件路径）
 * @returns {Promise<{code:number,data:{downloadUrl:string}}>} - 后端统一响应
 */
export const getDownloadUrl = async (bucket, objectName) => {
  const encodedObject = encodeURIComponent(objectName);
  const url = `/api/file-storage/download/${bucket}/${encodedObject}`;
  const resp = await axios.get(url);
  return resp.data;
};

export default {
  getDownloadUrl,
};