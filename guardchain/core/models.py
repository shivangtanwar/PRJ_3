"""Core data models for GuardChain findings and scan results."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class UnifiedSeverity(Enum):
    """Unified severity levels across all tools.

    Mapping defined in Evaluation Spec v4.
    """
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class ToolName(Enum):
    SLITHER = "slither"
    MYTHRIL = "mythril"
    SOLHINT = "solhint"
    ECHIDNA = "echidna"


@dataclass(frozen=True)
class LineRange:
    """Represents a line span in a source file (1-indexed, inclusive)."""
    start: int
    end: int

    def __post_init__(self):
        if self.start < 1:
            raise ValueError(f"start must be >= 1, got {self.start}")
        if self.end < self.start:
            raise ValueError(f"end ({self.end}) must be >= start ({self.start})")

    @property
    def length(self) -> int:
        return self.end - self.start + 1

    def overlap_with(self, other: "LineRange") -> int:
        """Return the number of overlapping lines."""
        overlap_start = max(self.start, other.start)
        overlap_end = min(self.end, other.end)
        return max(0, overlap_end - overlap_start + 1)

    def contains(self, other: "LineRange") -> bool:
        """True if this range fully contains the other."""
        return self.start <= other.start and self.end >= other.end

    def min_distance_to(self, other: "LineRange") -> int:
        """Minimum gap between two non-overlapping spans. 0 if overlapping."""
        if self.overlap_with(other) > 0:
            return 0
        if self.end < other.start:
            return other.start - self.end
        return self.start - other.end


@dataclass
class Finding:
    """A single finding from a security analysis tool.

    This is the unified internal representation after parsing tool output.
    Raw tool output is preserved in the `raw` field.
    """
    tool: ToolName
    swc_id: str                          # e.g., "SWC-107", "SWC-UNKNOWN"
    unified_severity: UnifiedSeverity
    file_path: str
    line_range: LineRange
    description: str
    confidence: float = 1.0              # Normalized 0-1; default 1.0 if tool doesn't report
    raw_severity: str = ""               # Tool's native severity string, preserved
    raw_confidence: str = ""             # Tool's native confidence string, preserved
    raw: dict = field(default_factory=dict)  # Full original tool output

    @property
    def instance_key(self) -> str:
        """Key for deduplication grouping: SWC + file."""
        return f"{self.swc_id}::{self.file_path}"


@dataclass
class GroundTruthInstance:
    """A single ground-truth vulnerability instance for evaluation."""
    contract_path: str
    swc_id: str
    line_range: LineRange
    description: str = ""
    source: str = ""                     # "SWC Registry", "not-so-smart-contracts", etc.


@dataclass
class MatchResult:
    """Result of matching a tool finding to a ground-truth instance.

    Used in evaluation to compute TP/FP/FN.
    """
    ground_truth: GroundTruthInstance
    matched_by: dict[ToolName, Optional[Finding]] = field(default_factory=dict)

    def is_tp(self, tool: ToolName) -> bool:
        return self.matched_by.get(tool) is not None

    def is_fn(self, tool: ToolName) -> bool:
        return self.matched_by.get(tool) is None

    def is_fn_combined(self) -> bool:
        return all(f is None for f in self.matched_by.values())


@dataclass
class MergedFinding:
    """A deduplicated finding from multiple tools."""
    swc_id: str
    unified_severity: UnifiedSeverity
    file_path: str
    line_range: LineRange
    contributing_findings: list[Finding] = field(default_factory=list)
    composite_score: float = 0.0

    @property
    def tools(self) -> list[ToolName]:
        return [f.tool for f in self.contributing_findings]


@dataclass
class ScanResult:
    """Complete output from running all scanners on a single contract."""
    contract_path: str
    findings: list[Finding] = field(default_factory=list)
    scan_times: dict[ToolName, float] = field(default_factory=dict)  # seconds
    crashes: dict[ToolName, str] = field(default_factory=dict)       # tool -> error msg
    merged_findings: list[MergedFinding] = field(default_factory=list)
