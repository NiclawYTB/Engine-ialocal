"""Command-line entry point for the first LocalAI Engine runtime prototype."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .comfyui import ComfyUIClient, ComfyUIError


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="localai-engine",
        description="Local-first image generation prototype powered by a local ComfyUI server.",
    )
    parser.add_argument("--server", default="http://127.0.0.1:8188", help="Local ComfyUI server URL.")
    parser.add_argument("--request-timeout", type=float, default=15.0, help="HTTP request timeout in seconds.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status", help="Check the local ComfyUI server.")
    generate = commands.add_parser("generate", help="Run a ComfyUI API-format workflow.")
    generate.add_argument("--workflow", required=True, type=Path, help="Path to API-format workflow JSON.")
    generate.add_argument("--output", type=Path, default=Path("output"), help="Directory for generated images.")
    generate.add_argument("--timeout", type=float, default=900.0, help="Maximum generation wait in seconds.")
    generate.add_argument("--poll-interval", type=float, default=1.0, help="History polling interval in seconds.")
    return parser


def main() -> int:
    args = _parser().parse_args()
    client: ComfyUIClient | None = None
    generation_started = False
    try:
        client = ComfyUIClient(args.server, timeout=args.request_timeout)
        if args.command == "status":
            print(json.dumps(client.system_stats(), indent=2, ensure_ascii=False))
            return 0
        if not args.workflow.is_file():
            raise FileNotFoundError(f"Workflow file not found: {args.workflow}")
        workflow = json.loads(args.workflow.read_text(encoding="utf-8"))
        if not isinstance(workflow, dict):
            raise ValueError("Workflow JSON root must be an object.")
        generation_started = True
        prompt_id, images = client.generate(
            workflow,
            output_dir=args.output,
            timeout=args.timeout,
            poll_interval=args.poll_interval,
        )
        print(json.dumps({"prompt_id": prompt_id, "images": [str(path) for path in images]}, indent=2))
        return 0
    except KeyboardInterrupt:
        if client is not None and generation_started:
            try:
                client.interrupt_active()
                print("Generation interrupted; ComfyUI was asked to interrupt its only tracked generation.", file=sys.stderr)
            except ComfyUIError as exc:
                print(f"Generation interrupted, but ComfyUI could not be notified: {exc}", file=sys.stderr)
        else:
            print("Interrupted.", file=sys.stderr)
        return 130
    except (ComfyUIError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
