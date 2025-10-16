/*
 * @Author: H_x
 * @Date: 2025-09-01 18:32:26
 * @LastEditTime: 2025-10-15 23:27:35
 * @LastEditors: H_x
 * @Description: 
 * @FilePath: /ai_flow_design/frontend/src/api/uploadApi.js
 */
import axios from 'axios';
import { ElMessage } from 'element-plus';

/**
 * 上传临时文件
 * @param {File} file - 要上传的文件
 * @param {string} bucket - 存储桶名称
 * @param {string} path - 文件存储路径
 * @returns {Promise} - 返回上传结果
 */
export const uploadFileToMinio = async (file, bucket, path) => {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('bucket', bucket);
  formData.append('path', path);

  try {
    const response = await axios.post('/api/file-storage/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  } catch (error) {
    console.error('文件上传失败:', error);
    ElMessage.error(error.response?.data?.message || '文件上传失败');
    throw error;
  }
};



export const delFileFromMinio = async (bucket, object_name) => {
  try {
    const response = await axios.delete('/api/file-storage/delete', {
      data: {
        bucket,
        object_name,
      }
    });
    return response.data;
  } catch (error) {
    console.error('文件上传失败:', error);
    throw error;
  }
};