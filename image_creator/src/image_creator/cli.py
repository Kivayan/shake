from __future__ import annotations

import argparse
import sys
from concurrent.futures import Future, ThreadPoolExecutor, as_completed
from time import perf_counter

from image_creator.config import (
    DEFAULT_CONSTRAINTS_FILE,
    DEFAULT_DATA_FILE,
    DEFAULT_GLOBAL_PROMPT_FILE,
    DEFAULT_OUTPUT_DIR,
    load_environment,
    resolve_project_path,
)
from image_creator.data_loader import load_cocktails, select_all, select_by_id, select_by_ids
from image_creator.garnish import extract_garnish
from image_creator.generator import generate_image, list_supported_models, normalize_error, resolve_model_name
from image_creator.io import create_run_directory, save_image, timestamp_utc, write_manifest
from image_creator.models import Cocktail, RunCounts, RunItemRecord, RunManifest
from image_creator.progress import RunProgress
from image_creator.prompting import build_prompt


def _add_common_generation_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--model",
        required=True,
        help="Friendly model name. Use 'cocktail-images models' to see supported values.",
    )
    parser.add_argument("--global-prompt", default=None)
    parser.add_argument("--global-prompt-file", default=str(DEFAULT_GLOBAL_PROMPT_FILE))
    parser.add_argument("--constraints", default=None)
    parser.add_argument("--constraints-file", default=str(DEFAULT_CONSTRAINTS_FILE))
    parser.add_argument("--size", default="1024x1024")
    parser.add_argument("--quality", default="high")
    parser.add_argument("--response-format", default="b64_json")
    parser.add_argument("--concurrency", type=int, default=2)
    parser.add_argument("--timeout", type=int, default=90)
    parser.add_argument("--num-retries", type=int, default=2)
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument("--data-file", default=str(DEFAULT_DATA_FILE))
    parser.add_argument("--dry-run", action="store_true")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="cocktail-images")
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list", help="List available cocktails")
    list_parser.add_argument("--data-file", default=str(DEFAULT_DATA_FILE))

    subparsers.add_parser("models", help="List supported image models")

    all_parser = subparsers.add_parser("all", help="Generate images for all cocktails")
    _add_common_generation_options(all_parser)
    all_parser.add_argument("--yes", action="store_true", help="Skip confirmation prompt")

    id_parser = subparsers.add_parser("id", help="Generate image for one cocktail")
    id_parser.add_argument("cocktail_id")
    _add_common_generation_options(id_parser)

    select_parser = subparsers.add_parser("select", help="Generate images for selected IDs")
    select_parser.add_argument("--ids", required=True, help="Comma-separated cocktail IDs")
    _add_common_generation_options(select_parser)

    return parser


def _read_prompt_text(inline_value: str | None, file_value: str | None, label: str) -> str:
    if inline_value and inline_value.strip():
        return inline_value.strip()
    if file_value:
        prompt_file_path = resolve_project_path(file_value)
        return prompt_file_path.read_text(encoding="utf-8").strip()
    raise ValueError(f"{label} is required.")


def _confirm_all_mode() -> bool:
    answer = input("Generate images for all cocktails? [y/N]: ").strip().lower()
    return answer in {"y", "yes"}


def _validate_generation_args(args: argparse.Namespace) -> None:
    resolve_model_name(args.model)
    if args.concurrency < 1:
        raise ValueError("--concurrency must be at least 1.")
    if args.timeout < 1:
        raise ValueError("--timeout must be at least 1 second.")
    if args.num_retries < 0:
        raise ValueError("--num-retries cannot be negative.")


def _create_item_record(
    *,
    cocktail_id: str,
    name: str,
    glass: str,
    garnish: str,
    prompt: str,
    status: str,
    output_file: str | None,
    error: str | None,
    duration_ms: int,
) -> RunItemRecord:
    return RunItemRecord(
        id=cocktail_id,
        name=name,
        glass=glass,
        garnish=garnish,
        prompt=prompt,
        status=status,
        output_file=output_file,
        error=error,
        duration_ms=duration_ms,
    )


def _run_list_command(args: argparse.Namespace) -> int:
    data_file = resolve_project_path(args.data_file)
    cocktails = load_cocktails(data_file)
    progress = RunProgress()
    for cocktail in cocktails:
        progress.console.print(f"{cocktail.id}\t{cocktail.name}")
    return 0


def _run_models_command() -> int:
    progress = RunProgress()
    for friendly, provider_model in list_supported_models():
        progress.console.print(f"{friendly}\t{provider_model}")
    return 0


def _run_generation(args: argparse.Namespace) -> int:
    _validate_generation_args(args)
    resolved_model = resolve_model_name(args.model)

    data_file = resolve_project_path(args.data_file)
    output_dir = resolve_project_path(args.output_dir)
    global_prompt = _read_prompt_text(args.global_prompt, args.global_prompt_file, "Global prompt")
    constraints_prompt = _read_prompt_text(args.constraints, args.constraints_file, "Constraints prompt")
    if args.command == "all" and not args.yes and not _confirm_all_mode():
        print("Cancelled.")
        return 1

    api_key = ""
    if not args.dry_run:
        api_key = load_environment()

    cocktails = load_cocktails(data_file)
    if args.command == "all":
        targets = select_all(cocktails)
    elif args.command == "id":
        targets = select_by_id(cocktails, args.cocktail_id)
    else:
        ids = [chunk.strip() for chunk in args.ids.split(",") if chunk.strip()]
        targets = select_by_ids(cocktails, ids)

    if not targets:
        raise ValueError("Selection is empty.")

    timestamp = timestamp_utc()
    run_dir = create_run_directory(output_dir, resolved_model, timestamp)
    progress = RunProgress()

    run_records: list[RunItemRecord] = []
    interrupted = False

    if args.dry_run:
        progress.start(total=len(targets))
        for cocktail in targets:
            garnish = extract_garnish(cocktail)
            prompt = build_prompt(cocktail, garnish, global_prompt, constraints_prompt)
            progress.print_prompt_preview(cocktail.id, prompt)
            run_records.append(
                _create_item_record(
                    cocktail_id=cocktail.id,
                    name=cocktail.name,
                    glass=cocktail.glass or "unspecified glass",
                    garnish=garnish,
                    prompt=prompt,
                    status="skipped",
                    output_file=None,
                    error=None,
                    duration_ms=0,
                )
            )
            progress.advance(f"Prepared {cocktail.id}")
        progress.stop()
    else:
        by_id = {cocktail.id: cocktail for cocktail in targets}

        def process_one(c: Cocktail) -> RunItemRecord:
            started = perf_counter()
            try:
                garnish = extract_garnish(c)
                prompt = build_prompt(c, garnish, global_prompt, constraints_prompt)
                image = generate_image(
                    model=resolved_model,
                    api_key=api_key,
                    prompt=prompt,
                    size=args.size,
                    quality=args.quality,
                    response_format=args.response_format,
                    timeout=args.timeout,
                    num_retries=args.num_retries,
                )
                output_file = save_image(run_dir, c.id, image.image_bytes)
                return _create_item_record(
                    cocktail_id=c.id,
                    name=c.name,
                    glass=c.glass or "unspecified glass",
                    garnish=garnish,
                    prompt=prompt,
                    status="success",
                    output_file=str(output_file),
                    error=None,
                    duration_ms=int((perf_counter() - started) * 1000),
                )
            except Exception as exc:  # noqa: BLE001
                garnish = extract_garnish(c)
                prompt = build_prompt(c, garnish, global_prompt, constraints_prompt)
                return _create_item_record(
                    cocktail_id=c.id,
                    name=c.name,
                    glass=c.glass or "unspecified glass",
                    garnish=garnish,
                    prompt=prompt,
                    status="failed",
                    output_file=None,
                    error=normalize_error(exc),
                    duration_ms=int((perf_counter() - started) * 1000),
                )

        progress.start(total=len(targets))
        future_to_id: dict[Future[RunItemRecord], str] = {}

        with ThreadPoolExecutor(max_workers=args.concurrency) as executor:
            for cocktail in targets:
                future = executor.submit(process_one, cocktail)
                future_to_id[future] = cocktail.id

            try:
                for future in as_completed(future_to_id):
                    record = future.result()
                    run_records.append(record)
                    progress.advance(f"Processed {record.id}")
            except KeyboardInterrupt:
                interrupted = True
                for future, cocktail_id in future_to_id.items():
                    if not future.done():
                        future.cancel()
                        cocktail = by_id[cocktail_id]
                        garnish = extract_garnish(cocktail)
                        prompt = build_prompt(cocktail, garnish, global_prompt, constraints_prompt)
                        run_records.append(
                            _create_item_record(
                                cocktail_id=cocktail_id,
                                name=cocktail.name,
                                glass=cocktail.glass or "unspecified glass",
                                garnish=garnish,
                                prompt=prompt,
                                status="skipped",
                                output_file=None,
                                error="Cancelled by Ctrl+C",
                                duration_ms=0,
                            )
                        )
                        progress.advance(f"Cancelled {cocktail_id}")
            finally:
                progress.stop()

    run_records = sorted(run_records, key=lambda item: item.id)
    counts = RunCounts(
        success=sum(1 for record in run_records if record.status == "success"),
        failed=sum(1 for record in run_records if record.status == "failed"),
        skipped=sum(1 for record in run_records if record.status == "skipped"),
    )

    options = {
        "requested_model": args.model,
        "size": args.size,
        "quality": args.quality,
        "response_format": args.response_format,
        "concurrency": args.concurrency,
        "timeout": args.timeout,
        "num_retries": args.num_retries,
        "dry_run": args.dry_run,
        "global_prompt_file": args.global_prompt_file,
        "constraints_file": args.constraints_file,
    }

    manifest = RunManifest(
        timestamp=timestamp,
        model=resolved_model,
        mode=args.command,
        options=options,
        source_data_path=str(data_file),
        interrupted=interrupted,
        items=run_records,
        counts=counts,
    )

    manifest_path = write_manifest(run_dir, manifest)
    progress.print_summary(manifest, str(manifest_path))

    if interrupted or counts.failed > 0:
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "list":
            return _run_list_command(args)
        if args.command == "models":
            return _run_models_command()
        return _run_generation(args)
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def app() -> None:
    raise SystemExit(main())


if __name__ == "__main__":
    app()
