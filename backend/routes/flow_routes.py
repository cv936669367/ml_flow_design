from flask import Blueprint, request, jsonify, current_app
import os
import json
import uuid
import logging
from datetime import datetime

# 导入流程服务
from services.flow_service import FlowService

flow_bp = Blueprint("flows", __name__)
logger = logging.getLogger(__name__)


@flow_bp.route("/save", methods=["POST"])
def save_flow():
    """保存流程"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "请求数据为空"}), 400

        flow_name = data.get("flow_name")
        flow_data = data.get("flow_data")
        description = data.get("description", "")

        if not flow_name:
            return jsonify({"error": "流程名称不能为空"}), 400

        if not flow_data:
            return jsonify({"error": "流程数据不能为空"}), 400

        # 保存流程
        flow_service = FlowService()
        result = flow_service.save_flow(
            flow_name=flow_name, flow_data=flow_data, description=description
        )

        logger.info(f"流程已保存: {flow_name}")

        return jsonify(
            {
                "success": True,
                "flow_id": result["flow_id"],
                "flow_name": flow_name,
                "saved_at": result["saved_at"],
                "file_path": result["file_path"],
            }
        )

    except Exception as e:
        logger.error(f"保存流程失败: {str(e)}")
        return jsonify({"error": f"保存流程失败: {str(e)}"}), 500


@flow_bp.route("/load/<flow_id>", methods=["GET"])
def load_flow(flow_id):
    """加载流程"""
    try:
        flow_service = FlowService()
        result = flow_service.load_flow(flow_id)

        if not result:
            return jsonify({"error": "流程不存在"}), 404

        return jsonify(
            {
                "success": True,
                "flow_id": flow_id,
                "flow_name": result["flow_name"],
                "flow_data": result["flow_data"],
                "description": result["description"],
                "created_at": result["created_at"],
                "updated_at": result["updated_at"],
            }
        )

    except Exception as e:
        logger.error(f"加载流程失败: {str(e)}")
        return jsonify({"error": f"加载流程失败: {str(e)}"}), 500


@flow_bp.route("/execute", methods=["POST"])
def execute_flow():
    """执行流程"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "请求数据为空"}), 400

        flow_data = data.get("flow_data")
        execution_mode = data.get(
            "execution_mode", "sequential"
        )  # sequential, parallel

        if not flow_data:
            return jsonify({"error": "流程数据不能为空"}), 400

        # 执行流程
        flow_service = FlowService()
        result = flow_service.execute_flow(
            flow_data=flow_data, execution_mode=execution_mode
        )

        logger.info(f"流程执行完成: 执行ID {result['execution_id']}")

        return jsonify(
            {
                "success": True,
                "execution_id": result["execution_id"],
                "status": result["status"],
                "executed_nodes": result["executed_nodes"],
                "failed_nodes": result.get("failed_nodes", []),
                "execution_time": result["execution_time"],
                "results": result.get("results", {}),
            }
        )

    except Exception as e:
        logger.error(f"执行流程失败: {str(e)}")
        return jsonify({"error": f"执行流程失败: {str(e)}"}), 500


@flow_bp.route("/validate", methods=["POST"])
def validate_flow():
    """验证流程"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "请求数据为空"}), 400

        flow_data = data.get("flow_data")

        if not flow_data:
            return jsonify({"error": "流程数据不能为空"}), 400

        # 验证流程
        flow_service = FlowService()
        result = flow_service.validate_flow(flow_data)

        return jsonify(
            {
                "success": True,
                "is_valid": result["is_valid"],
                "errors": result.get("errors", []),
                "warnings": result.get("warnings", []),
                "node_count": result["node_count"],
                "edge_count": result["edge_count"],
                "validation_details": result.get("validation_details", {}),
            }
        )

    except Exception as e:
        logger.error(f"验证流程失败: {str(e)}")
        return jsonify({"error": f"验证流程失败: {str(e)}"}), 500


@flow_bp.route("/execute/node", methods=["POST"])
def execute_node():
    """执行单个节点"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "请求数据为空"}), 400

        node_data = data.get("node_data")
        input_data = data.get("input_data", {})

        if not node_data:
            return jsonify({"error": "节点数据不能为空"}), 400

        # 执行单个节点
        flow_service = FlowService()
        result = flow_service._execute_node(node_data=node_data, input_data=input_data)

        logger.info(f"节点执行完成: {node_data.get('type', 'unknown')}")

        return jsonify(
            {
                "success": True,
                "node_id": result["node_id"],
                "status": result["status"],
                "output_data": result.get("output_data", {}),
                "error": result.get("error"),
                "execution_time": result["execution_time"],
                "metrics": result.get("metrics", {}),
            }
        )

    except Exception as e:
        logger.error(f"执行节点失败: {str(e)}")
        return jsonify({"error": f"执行节点失败: {str(e)}"}), 500


@flow_bp.route("/execution/status/<execution_id>", methods=["GET"])
def get_execution_status(execution_id):
    """获取执行状态"""
    try:
        flow_service = FlowService()
        result = flow_service.get_execution_status(execution_id)

        if not result:
            return jsonify({"error": "执行记录不存在"}), 404

        return jsonify(
            {
                "success": True,
                "execution_id": execution_id,
                "status": result["status"],
                "progress": result["progress"],
                "current_node": result.get("current_node"),
                "executed_nodes": result["executed_nodes"],
                "failed_nodes": result.get("failed_nodes", []),
                "start_time": result["start_time"],
                "end_time": result.get("end_time"),
                "execution_time": result.get("execution_time"),
                "logs": result.get("logs", []),
            }
        )

    except Exception as e:
        logger.error(f"获取执行状态失败: {str(e)}")
        return jsonify({"error": f"获取执行状态失败: {str(e)}"}), 500


@flow_bp.route("/execution/stop/<execution_id>", methods=["POST"])
def stop_execution(execution_id):
    """停止执行"""
    try:
        flow_service = FlowService()
        result = flow_service.stop_execution(execution_id)

        if not result:
            return jsonify({"error": "执行记录不存在或已完成"}), 404

        logger.info(f"执行已停止: {execution_id}")

        return jsonify(
            {
                "success": True,
                "execution_id": execution_id,
                "status": "stopped",
                "message": "执行已停止",
            }
        )

    except Exception as e:
        logger.error(f"停止执行失败: {str(e)}")
        return jsonify({"error": f"停止执行失败: {str(e)}"}), 500


@flow_bp.route("/list", methods=["GET"])
def list_flows():
    """列出所有流程"""
    try:
        flow_service = FlowService()
        flows = flow_service.list_flows()

        return jsonify({"success": True, "flows": flows})

    except Exception as e:
        logger.error(f"列出流程失败: {str(e)}")
        return jsonify({"error": f"列出流程失败: {str(e)}"}), 500


@flow_bp.route("/executions", methods=["GET"])
def list_executions():
    """列出执行历史"""
    try:
        limit = int(request.args.get("limit", 50))
        offset = int(request.args.get("offset", 0))
        status_filter = request.args.get("status")

        flow_service = FlowService()
        executions = flow_service.list_executions(
            limit=limit, offset=offset, status_filter=status_filter
        )

        return jsonify(
            {
                "success": True,
                "executions": executions["executions"],
                "total": executions["total"],
                "limit": limit,
                "offset": offset,
            }
        )

    except Exception as e:
        logger.error(f"列出执行历史失败: {str(e)}")
        return jsonify({"error": f"列出执行历史失败: {str(e)}"}), 500


@flow_bp.route("/template/create", methods=["POST"])
def create_template():
    """创建流程模板"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "请求数据为空"}), 400

        template_name = data.get("template_name")
        flow_data = data.get("flow_data")
        description = data.get("description", "")
        category = data.get("category", "general")
        tags = data.get("tags", [])

        if not template_name:
            return jsonify({"error": "模板名称不能为空"}), 400

        if not flow_data:
            return jsonify({"error": "流程数据不能为空"}), 400

        # 创建模板
        flow_service = FlowService()
        result = flow_service.create_template(
            template_name=template_name,
            flow_data=flow_data,
            description=description,
            category=category,
            tags=tags,
        )

        logger.info(f"流程模板已创建: {template_name}")

        return jsonify(
            {
                "success": True,
                "template_id": result["template_id"],
                "template_name": template_name,
                "created_at": result["created_at"],
            }
        )

    except Exception as e:
        logger.error(f"创建流程模板失败: {str(e)}")
        return jsonify({"error": f"创建流程模板失败: {str(e)}"}), 500


@flow_bp.route("/template/list", methods=["GET"])
def list_templates():
    """列出流程模板"""
    try:
        category = request.args.get("category")
        tags = request.args.getlist("tags")

        flow_service = FlowService()
        templates = flow_service.list_templates(category=category, tags=tags)

        return jsonify({"success": True, "templates": templates})

    except Exception as e:
        logger.error(f"列出流程模板失败: {str(e)}")
        return jsonify({"error": f"列出流程模板失败: {str(e)}"}), 500


@flow_bp.route("/template/load/<template_id>", methods=["GET"])
def load_template(template_id):
    """加载流程模板"""
    try:
        flow_service = FlowService()
        result = flow_service.load_template(template_id)

        if not result:
            return jsonify({"error": "模板不存在"}), 404

        return jsonify(
            {
                "success": True,
                "template_id": template_id,
                "template_name": result["template_name"],
                "flow_data": result["flow_data"],
                "description": result["description"],
                "category": result["category"],
                "tags": result["tags"],
                "created_at": result["created_at"],
            }
        )

    except Exception as e:
        logger.error(f"加载流程模板失败: {str(e)}")
        return jsonify({"error": f"加载流程模板失败: {str(e)}"}), 500


@flow_bp.route("/export/<flow_id>", methods=["GET"])
def export_flow(flow_id):
    """导出流程"""
    try:
        format_type = request.args.get("format", "json")  # json, yaml

        flow_service = FlowService()
        result = flow_service.export_flow(flow_id, format_type)

        if not result:
            return jsonify({"error": "流程不存在"}), 404

        return jsonify(
            {
                "success": True,
                "export_path": result["export_path"],
                "format": format_type,
                "file_size": result["file_size"],
            }
        )

    except Exception as e:
        logger.error(f"导出流程失败: {str(e)}")
        return jsonify({"error": f"导出流程失败: {str(e)}"}), 500


@flow_bp.route("/import", methods=["POST"])
def import_flow():
    """导入流程"""
    try:
        if "file" not in request.files:
            return jsonify({"error": "没有文件被上传"}), 400

        file = request.files["file"]
        if file.filename == "":
            return jsonify({"error": "没有选择文件"}), 400

        # 保存上传的文件
        filename = secure_filename(file.filename)
        filepath = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)

        # 导入流程
        flow_service = FlowService()
        result = flow_service.import_flow(filepath)

        logger.info(f"流程已导入: {result['flow_name']}")

        return jsonify(
            {
                "success": True,
                "flow_id": result["flow_id"],
                "flow_name": result["flow_name"],
                "imported_at": result["imported_at"],
            }
        )

    except Exception as e:
        logger.error(f"导入流程失败: {str(e)}")
        return jsonify({"error": f"导入流程失败: {str(e)}"}), 500


@flow_bp.route("/delete/<flow_id>", methods=["DELETE"])
def delete_flow(flow_id):
    """删除流程"""
    try:
        flow_service = FlowService()
        success = flow_service.delete_flow(flow_id)

        if not success:
            return jsonify({"error": "流程不存在"}), 404

        logger.info(f"流程已删除: {flow_id}")

        return jsonify({"success": True, "message": "流程已删除"})

    except Exception as e:
        logger.error(f"删除流程失败: {str(e)}")
        return jsonify({"error": f"删除流程失败: {str(e)}"}), 500
