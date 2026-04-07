"""Finding matching engine implementing Evaluation Spec v4 rules.

Matching rule:
  Match tool finding F to ground-truth instance G iff:
  1. Same SWC_ID (after mapping) AND same file_path
  2. AND any of:
     a. overlap(F, G) / length(G) >= 0.50  (asymmetric overlap)
     b. G fully contained in F              (tool reports wider block)
     c. min_distance_between_spans(F, G) <= 2 lines

FROZEN: Do not modify thresholds after benchmark lock.
"""

from .models import Finding, GroundTruthInstance, LineRange

# --- Frozen parameters (Eval Spec v4) ---
OVERLAP_THRESHOLD = 0.50
MAX_GAP = 2
# -----------------------------------------


def spans_match(tool_span: LineRange, gt_span: LineRange) -> bool:
    """Check if a tool's line range matches a ground-truth line range.

    Uses the three-condition spatial matching rule from Eval Spec v4.
    """
    # Condition (a): asymmetric overlap >= 50% of GT span
    overlap = tool_span.overlap_with(gt_span)
    if gt_span.length > 0 and (overlap / gt_span.length) >= OVERLAP_THRESHOLD:
        return True

    # Condition (b): GT span fully contained in tool span
    if tool_span.contains(gt_span):
        return True

    # Condition (c): minimum gap between spans <= 2 lines
    if tool_span.min_distance_to(gt_span) <= MAX_GAP:
        return True

    return False


def finding_matches_gt(finding: Finding, gt: GroundTruthInstance) -> bool:
    """Check if a tool finding matches a ground-truth instance.

    Full matching rule: SWC match + file match + spatial match.
    """
    # Condition 1: Same SWC_ID (after taxonomy mapping)
    if finding.swc_id != gt.swc_id:
        return False

    # Condition 1: Same file_path
    # Normalize paths for comparison
    f_path = finding.file_path.rstrip("/").split("/")[-1]
    gt_path = gt.contract_path.rstrip("/").split("/")[-1]
    if f_path != gt_path:
        return False

    # Condition 2: Spatial match (any of three sub-conditions)
    return spans_match(finding.line_range, gt.line_range)
