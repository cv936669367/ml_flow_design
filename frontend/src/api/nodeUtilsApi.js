import request, { upload } from "@/utils/request";

// 流程相关API
export const nodeUtilsApi = {
    // ========== 流程实例管理 ==========
    // 创建流程实例
    get_temp_input_options(params) {
        return request({
            method: "GET",
            url: "/api/node-utils/get_temp_input_options",
            params
        });
    },
}