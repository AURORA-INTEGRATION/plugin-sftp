"""Shared client for the `sftp` connector (paramiko)."""
from __future__ import annotations

import io
from contextlib import contextmanager
from typing import Any

import paramiko


@contextmanager
def _sftp(config: dict[str, Any]):
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    pkey = None
    if config.get("private_key"):
        pkey = paramiko.RSAKey.from_private_key(
            io.StringIO(config["private_key"]),
            password=config.get("private_key_passphrase") or None)
    ssh.connect(hostname=config["host"], port=int(config.get("port") or 22),
                username=config.get("username"), password=config.get("password") or None,
                pkey=pkey, timeout=30)
    try:
        yield ssh.open_sftp()
    finally:
        ssh.close()


def upload(config, remote_path, content):
    data = content.encode("utf-8") if isinstance(content, str) else content
    with _sftp(config) as sftp:
        sftp.putfo(io.BytesIO(data), remote_path)
    return {"remote_path": remote_path, "bytes": len(data), "ok": True}


def download(config, remote_path):
    buf = io.BytesIO()
    with _sftp(config) as sftp:
        sftp.getfo(remote_path, buf)
    data = buf.getvalue()
    return {"body": data, "size": len(data)}


def list_files(config, path="."):
    with _sftp(config) as sftp:
        items = sftp.listdir_attr(path)
    return {"files": [{"name": a.filename, "size": a.st_size, "mtime": a.st_mtime,
                       "is_dir": bool(a.st_mode and (a.st_mode & 0o040000))} for a in items]}


def delete(config, remote_path):
    with _sftp(config) as sftp:
        sftp.remove(remote_path)
    return {"remote_path": remote_path, "ok": True}


def test_connection(config: dict[str, Any]) -> dict[str, Any]:
    try:
        with _sftp(config) as sftp:
            sftp.listdir(".")
        return {"ok": True}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": str(exc)}
