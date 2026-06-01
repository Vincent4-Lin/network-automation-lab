#!/usr/bin/env python3
"""Back up a Cisco IOS running configuration over SSH."""

from __future__ import annotations

import argparse
import getpass
import os
from pathlib import Path
import sys

import paramiko


LEGACY_KEX = (
    "diffie-hellman-group14-sha1",
    "diffie-hellman-group1-sha1",
    "diffie-hellman-group-exchange-sha1",
)
LEGACY_KEYS = ("ssh-rsa",)
LEGACY_CIPHERS = ("aes128-cbc", "aes192-cbc", "aes256-cbc", "3des-cbc")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run a command on a Cisco IOS device and save the output."
    )
    parser.add_argument(
        "--host",
        default=os.getenv("NETWORK_DEVICE_HOST"),
        help="Device IP or hostname. Defaults to NETWORK_DEVICE_HOST.",
    )
    parser.add_argument(
        "--username",
        default=os.getenv("NETWORK_DEVICE_USER"),
        help="SSH username. Defaults to NETWORK_DEVICE_USER.",
    )
    parser.add_argument(
        "--password",
        default=os.getenv("NETWORK_DEVICE_PASSWORD"),
        help="SSH password. Defaults to NETWORK_DEVICE_PASSWORD or prompts securely.",
    )
    parser.add_argument(
        "--command",
        default="show running-config",
        help="Command to run on the device.",
    )
    parser.add_argument(
        "--output",
        default="outputs/running_config.txt",
        help="Where to write the command output.",
    )
    parser.add_argument(
        "--legacy-ssh",
        action="store_true",
        help="Enable legacy SSH algorithms required by some older Cisco IOS labs.",
    )
    parser.add_argument(
        "--strict-host-key",
        action="store_true",
        help="Reject unknown SSH host keys instead of automatically adding them.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=15.0,
        help="SSH connection timeout in seconds.",
    )
    return parser.parse_args()


def enable_legacy_ssh_algorithms() -> None:
    paramiko.Transport._preferred_kex = LEGACY_KEX
    paramiko.Transport._preferred_keys = LEGACY_KEYS
    paramiko.Transport._preferred_ciphers = LEGACY_CIPHERS


def require_value(value: str | None, name: str) -> str:
    if value:
        return value
    raise ValueError(f"Missing {name}. Set it with an argument or environment variable.")


def run_command(args: argparse.Namespace) -> str:
    host = require_value(args.host, "device host")
    username = require_value(args.username, "SSH username")
    password = args.password or getpass.getpass("SSH password: ")

    if args.legacy_ssh:
        enable_legacy_ssh_algorithms()

    ssh = paramiko.SSHClient()
    ssh.load_system_host_keys()
    ssh.set_missing_host_key_policy(
        paramiko.RejectPolicy() if args.strict_host_key else paramiko.AutoAddPolicy()
    )

    try:
        ssh.connect(
            host,
            username=username,
            password=password,
            timeout=args.timeout,
            look_for_keys=False,
            allow_agent=False,
        )
        _stdin, stdout, stderr = ssh.exec_command(args.command)
        output = stdout.read().decode("utf-8", errors="replace")
        error = stderr.read().decode("utf-8", errors="replace").strip()
        exit_status = stdout.channel.recv_exit_status()
    finally:
        ssh.close()

    if exit_status != 0:
        raise RuntimeError(error or f"Command failed with exit status {exit_status}.")

    return output


def main() -> int:
    args = parse_args()

    try:
        output = run_command(args)
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(output, encoding="utf-8")
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Saved command output to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
