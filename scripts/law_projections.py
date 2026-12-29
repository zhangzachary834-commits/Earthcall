"""Author the evidence and delivery of a view independently.

Zach's cross-Zone reuse request. These functions produce ordinary condition and
action trees. They grant no authority and perform no runtime lookups.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-28 21:33 PST.
"""
from law_transfers import bind_together, cell


def source_match(*conditions, equal_paths=()):
    """All predicates must hold on one candidate. Qualify paths into the view."""
    tests = list(conditions)
    for pair in equal_paths:
        if not isinstance(pair, (tuple, list)) or len(pair) != 2:
            raise ValueError('Supply a pair of paths for each comparison')
        left, right = pair
        if not all(isinstance(p, str) and p.strip() for p in (left, right)):
            raise ValueError('Both sides of a source comparison need paths')
        tests.append(dict(kind=0, path=left, op=0, operandPath=right))
    if not tests or any(not isinstance(c, dict) or 'kind' not in c for c in tests):
        raise ValueError('Supply explicit source evidence')
    return tests[0] if len(tests) == 1 else dict(kind=3, children=tests)


def any_object(*conditions, equal_paths=()):
    """One Object witnesses the whole match. Does not prove uniqueness or ownership."""
    return dict(kind=9, beingKind=1, children=[source_match(*conditions, equal_paths=equal_paths)])


def unverified(*context, evidence):
    """A failed proof may hide a view or report status. It cannot prove deletion."""
    if not context:
        raise ValueError('Scope the fallback to the intended recipient')
    return source_match(*context, dict(kind=5, children=[source_match(evidence)]))


def observe_then(destination, source, confirmation):
    """Confirm only a successful non-owning observation, including viaZone paths."""
    if not isinstance(confirmation, dict) or 'kind' not in confirmation:
        raise ValueError('Supply a confirmation action')
    return dict(kind=5, afterWrite=[cell(destination, source, 'weak'), confirmation])


def snapshot(fields, destination, source):
    """Publish all copied fields and their version together to one recipient."""
    if isinstance(fields, str):
        raise ValueError('Supply a sequence of field names')
    return bind_together(*(cell(destination(key), source(key), 'copy') for key in fields))


def switch_snapshot(fields, live, outgoing, incoming, *, publish=()):
    """Refresh the active page's backup before publishing the next page.

    The live values remain authoritative until the second group commits.
    A publication refusal can leave a newer backup, never an active page
    assembled from two snapshots. Use distinct inline scalar slots.
    Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 03:31 PST.
    """
    if isinstance(fields, str):
        raise ValueError("Supply a sequence of field names")
    paths = [(live(k), outgoing(k), incoming(k)) for k in fields]
    names = {path for row in paths for path in row}
    if not paths or len(names) != 3*len(paths):
        raise ValueError("Use separate slots for live, outgoing and incoming values")
    publish = tuple(publish)
    if any(action.get("path") in names for action in publish):
        raise ValueError("Publication metadata would overwrite a snapshot field")
    install = bind_together(*(cell(dst, src, "copy") for dst, _, src in paths), *publish)
    return bind_together(*(cell(dst, src, "copy") for src, dst, _ in paths), then=[install])
