import axios from 'axios';

/**
 * 上传临时文件
 * @param {File} file - 要上传的文件
 * @returns {Promise} - 返回上传结果
 */
export const uploadTempFile = async (file) => {
  const formData = new FormData();
  formData.append('file', file);

  try {
    const response = await axios.post('/api/file-storage/upload-temp', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  } catch (error) {
    console.error('文件上传失败:', error);
    throw error;
  }
};