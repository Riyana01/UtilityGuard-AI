"""
Shared typed state for the UtilityGuard AI multi-agent graph.
All agents read from and write to this state.
"""
from __future__ import annotations

import operator
from typing import Annotated, Any, Dict, List, Optional
from typing_extensions import TypedDict


# ---------------------------------------------------------------------------
# Custom reducers
# ---------------------------------------------------------------------------

def _update_stage(current: str, incoming: str) -> str:
    """Last-writer-wins for current_stage (safe across parallel writes)."""
    return incoming if incoming else current


def _merge_unique_list(current: List[str], incoming: List[str]) -> List[str]:
    """Merge two lists, deduplicating. Supports '__RESET__' sentinel."""
    if incoming and incoming[0] == "__RESET__":
        return list(dict.fromkeys(incoming[1:]))
    combined = current + incoming
    return list(dict.fromkeys(combined))


def _merge_dicts(current: Dict, incoming: Dict) -> Dict:
    """Shallow-merge two dicts (incoming wins on conflict)."""
    return {**current, **incoming}


# ---------------------------------------------------------------------------
# State definition
# ---------------------------------------------------------------------------

class AgentState(TypedDict, total=False):
    # ---- User input ----
    user_request: str
    user_id: str
    session_id: str
    bill_image_path: Optional[str]
    meter_image_path: Optional[str]
    utility_type: str                # "electricity" | "water" | "both"
    region: str

    # ---- Orchestration control ----
    current_stage: Annotated[str, _update_stage]
    completed_agents: Annotated[List[str], _merge_unique_list]
    iteration_count: int
    max_iterations: int
    task_type: str                   # "full_audit" | "quick_check" | "explain" | etc.
    tasks_requested: List[str]

    # ---- Bill Vision Agent output ----
    bill_data: Dict[str, Any]
    bill_confidence: float
    bill_missing_fields: List[str]

    # ---- Meter Agent output ----
    meter_data: Dict[str, Any]
    meter_confidence: float
    meter_unclear_digits: List[str]

    # ---- Tariff Research Agent output ----
    tariff_research: Dict[str, Any]
    tariff_verified: bool

    # ---- Calculation Agent output ----
    calculation_result: Dict[str, Any]
    expected_amount: float
    actual_amount: float

    # ---- Investigation Agent output ----
    discrepancy_result: Dict[str, Any]
    discrepancy_found: bool
    discrepancy_severity: str        # "none" | "minor" | "moderate" | "severe"

    # ---- Verification Agent output ----
    verification_result: str         # "PASS" | "NEEDS_MORE_INFORMATION" | "FAIL"
    verification_notes: List[str]
    verification_confidence: float

    # ---- Explanation Agent output ----
    explanation_english: str
    explanation_tamil: str
    next_steps: List[str]
    grievance_letter: Optional[str]

    # ---- Report Agent output ----
    pdf_report_path: Optional[str]
    report_generated: bool

    # ---- Voice Agent output ----
    audio_path: Optional[str]
    audio_generated: bool

    # ---- Shared / accumulating ----
    tool_history: Annotated[List[Dict], operator.add]
    execution_log: Annotated[List[str], operator.add]
    evidence_items: Annotated[List[Dict], operator.add]
    errors: Annotated[List[str], operator.add]
    agent_findings: Annotated[Dict[str, Any], _merge_dicts]

    # ---- Final response ----
    final_response: str
    final_status: str                # "complete" | "needs_input" | "error"
    clarification_needed: Optional[str]
