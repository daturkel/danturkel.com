"""Don't publish files that are attached only to draft articles.

With DRAFT_SAVE_AS = "" Pelican stops writing draft pages, but files they
pull in with {attach} are still copied to output at their source path. This
drops any static file that sits in a draft's folder and in no published
article's or page's folder.
"""

from pathlib import Path

from pelican import signals


def _dirs(items) -> set[Path]:
    return {Path(item.source_path).parent for item in items}


def drop_draft_attachments(generator) -> None:
    ctx = generator.context
    draft_dirs = _dirs(ctx.get("drafts", [])) | _dirs(ctx.get("draft_pages", []))
    live_dirs = _dirs(ctx.get("articles", [])) | _dirs(ctx.get("pages", []))
    only_drafts = draft_dirs - live_dirs
    kept = [
        f
        for f in generator.staticfiles
        if Path(f.source_path).parent not in only_drafts
    ]
    # generate_output copies from the context, not the attribute
    generator.staticfiles = ctx["staticfiles"] = kept


def register() -> None:
    signals.static_generator_finalized.connect(drop_draft_attachments)
