"""sftp connector — upload."""
from __future__ import annotations

from aurora_engine.connector_helper import get_connector_config

from connectors.sftp import client


def run(input: dict, context: dict) -> dict:
    config = get_connector_config("sftp", input["sftp_alias"])
    return client.upload(config, input["remote_path"], input["content"])
