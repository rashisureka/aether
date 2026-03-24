from langgraph.graph import StateGraph, END
from state import AgentState
from agents import factor_extractor, believer_agent, skeptic_agent, judge_agent, rebuttal_agent

# 1. Initialize the Graph with our State definition
workflow = StateGraph(AgentState)

# 2. Add our "Nodes" (the functions we wrote)
workflow.add_node("architect", factor_extractor)
workflow.add_node("believer", believer_agent)
workflow.add_node("skeptic", skeptic_agent)
workflow.add_node("rebuttal", rebuttal_agent)
workflow.add_node("judge", judge_agent)
def should_continue(state: AgentState):
    # If we have factors left in the list, keep debating
    if len(state["factors"]) > 0:
        return "continue"
    return "end"
# 1. Define the start and the fixed transitions
workflow.set_entry_point("architect")
workflow.add_edge("architect", "believer")
workflow.add_edge("believer", "skeptic")
workflow.add_edge("skeptic", "rebuttal")
# 2. Define the Conditional Edge
# This tells the graph where to go AFTER the skeptic finishes
workflow.add_conditional_edges(
    "rebuttal",
    should_continue,
    {
        "continue": "believer", # If factors remain, go back to Believer
        "end": "judge"          # If list is empty, go to the Judge
    }
)

# 3. Final step
workflow.add_edge("judge", END)

# Compile the graph at module level for import
app = workflow.compile()

if __name__ == "__main__":
   

    # 2. Define a sample input report
    sample_report = """
    The company is considering a shift to a 'Remote-First' work model. 
    Proponents argue it will save $2M in office rent and attract global talent. 
    However, some managers fear a drop in spontaneous collaboration 
    and have concerns about data security in home environments.
    """

    # 3. Run the system
    # We pass the report into our AgentState
    initial_input = {"report_text": sample_report, "factors": [], "debate_history": []}
    final_state = app.invoke(initial_input)

    # 4. Display the results
    print("--- PROJECT AETHER: FINAL REPORT ---")
    print(final_state["final_report"])

    print("\n--- DEBATE TRACE (Transparency Log) ---")
    for entry in final_state["debate_history"]:
        print(f"\n{entry}")
