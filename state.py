from typing import TypedDict, List, Annotated
import operator

class AgentState(TypedDict):
    report_text: str
    factors: list[str]
    factors_history: Annotated[list[str], operator.add]  # <--- Our new permanent memory
    debate_history: Annotated[list[str], operator.add]
    execution_log: Annotated[list[str], operator.add]
    final_report: str