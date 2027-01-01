"""First Mover helpers for Earthcall's existing ActionNode JSON.

No world reads, save writes, IDs, authors, permissions or runtime policy here.
See docs/architecture/law/GROUPED_PROPERTY_TRANSFERS.md for the contract.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-24 15:34 PST.
"""


def cell(path, source, mode):
    """One Map. The destination comes first, as in ActionNode::copyCell."""
    for name in (path, source):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("A transfer needs a destination and a source path")
    if mode not in ("copy", "share", "weak"):
        raise ValueError(f"Expected copy, share or weak, got {mode!r}")
    return {"kind": 8, "path": path,
            "function": {"input": "x", "pieces": [{"mathNode": {"op": 1, "var": "_cell_src"}}]},
            "bindings": {"_cell_src": {"path": source, "mode": mode}}}


def bind_together(*writes, then=()):
    """Group whole-slot cell Maps. Optional ordinary actions follow a successful write.

    Check only errors visible in these declarations. Alias resolution, slot
    types, ownership, liveness and authority belong to the native executor.
    """
    if not writes:
        raise ValueError("bindTogether requires at least one transfer")
    destinations, sources = set(), set()
    for write in writes:
        try:
            target = write["path"]
            binding = write["bindings"]["_cell_src"]
            source = binding["path"]
            expected = cell(target, source, binding["mode"])
        except (TypeError, KeyError) as exc:
            raise ValueError("Expected a whole-slot cell Map") from exc
        if write != expected:
            raise ValueError("Only canonical cell Maps belong in this group")
        for path in (target, source):
            if path.split(".", 1)[0] == "@event" or path.startswith("@viaZone("):
                raise ValueError(f"Resolve this participant outside the plain transfer group: {path}")
        if target in destinations:
            raise ValueError(f"Duplicate destination: {target}")
        destinations.add(target)
        sources.add(source)
    overlap = destinations & sources
    if overlap:
        raise ValueError(f"Group would overwrite its own input: {sorted(overlap)}")
    group = {"kind": 5, "bindTogether": list(writes)}
    if not isinstance(then, (tuple, list)) or any(not isinstance(a, dict) for a in then):
        raise ValueError("then requires a list or tuple of ordinary actions")
    if then:
        return {"kind": 5, "afterWrite": [group, {"kind": 5, "children": list(then)}]}
    return group


def screen_handoff(view, source, *, color_from, opacity_from=None, time_from=None, then=()):
    """Redirect a weak view and copy staged path strings into existing Screen slots.

    Each *_from names a Property containing a qualified path. Omitted outputs
    retain their previous bindings. The caller authors visibility and controls.
    """
    writes = [cell(view, source, "weak")]
    for output, staged in (("opacityPath", opacity_from), ("timePath", time_from)):
        if staged is not None:
            writes.append(cell("@screen-channel.output." + output, staged, "copy"))
    writes.append(cell("@screen-channel.output.colorPath", color_from, "copy"))
    return bind_together(*writes, then=then)
