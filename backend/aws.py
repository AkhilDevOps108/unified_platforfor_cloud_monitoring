from __future__ import annotations

from typing import Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError


class AWSController:
    def __init__(self, region_name: str | None = None) -> None:
        self.ec2 = boto3.client("ec2", region_name=region_name)

    def start_instance(self, instance_id: str) -> dict[str, Any]:
        response = self.ec2.start_instances(InstanceIds=[instance_id])
        state = response["StartingInstances"][0]
        return {
            "instance_id": instance_id,
            "previous_state": state["PreviousState"]["Name"],
            "current_state": state["CurrentState"]["Name"],
        }

    def stop_instance(self, instance_id: str) -> dict[str, Any]:
        response = self.ec2.stop_instances(InstanceIds=[instance_id])
        state = response["StoppingInstances"][0]
        return {
            "instance_id": instance_id,
            "previous_state": state["PreviousState"]["Name"],
            "current_state": state["CurrentState"]["Name"],
        }

    def get_instance_status(self, instance_id: str) -> dict[str, Any]:
        response = self.ec2.describe_instances(InstanceIds=[instance_id])
        reservations = response.get("Reservations", [])
        if not reservations or not reservations[0].get("Instances"):
            return {"instance_id": instance_id, "state": "unknown"}

        instance = reservations[0]["Instances"][0]
        return {
            "instance_id": instance_id,
            "state": instance.get("State", {}).get("Name", "unknown"),
            "instance_type": instance.get("InstanceType"),
            "public_ip": instance.get("PublicIpAddress"),
            "private_ip": instance.get("PrivateIpAddress"),
        }


def _wrap_aws_call(func_name: str, instance_id: str, region_name: str | None = None) -> dict[str, Any]:
    try:
        controller = AWSController(region_name=region_name)
        if func_name == "start":
            return {"success": True, "action": "start", "result": controller.start_instance(instance_id)}
        if func_name == "stop":
            return {"success": True, "action": "stop", "result": controller.stop_instance(instance_id)}
        return {"success": True, "action": "status", "result": controller.get_instance_status(instance_id)}
    except (BotoCoreError, ClientError, Exception) as exc:
        return {
            "success": False,
            "action": func_name,
            "instance_id": instance_id,
            "error": str(exc),
        }


def start_ec2_instance(instance_id: str, region_name: str | None = None) -> dict[str, Any]:
    return _wrap_aws_call("start", instance_id, region_name=region_name)


def stop_ec2_instance(instance_id: str, region_name: str | None = None) -> dict[str, Any]:
    return _wrap_aws_call("stop", instance_id, region_name=region_name)


def get_ec2_status(instance_id: str, region_name: str | None = None) -> dict[str, Any]:
    return _wrap_aws_call("status", instance_id, region_name=region_name)
