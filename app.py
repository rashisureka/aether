import streamlit as st
from main import app

st.set_page_config(page_title="Project AETHER", layout="wide")
st.title("Project AETHER: Strategic Analysis 🛡️")

# 1. User Input Area
user_report = st.text_area("Paste the report for analysis:", height=200)

if st.button("Start AETHER Analysis 🚀"):
    if user_report:
        # 2. Prepare the Initial State
        initial_input = {
            "report_text": user_report,
            "factors": [],
            "factors_history": [],
            "debate_history": [],
            "execution_log": [],
            "final_report": ""
        }

        # 3. Run the Backend Graph with live progress
        with st.status("Running AETHER Analysis...") as status:
            try:
                full_state = initial_input.copy()

                for update in app.stream(initial_input):
                    # merge each agent's update into full_state
                    for node_name, value in update.items():
                        for k, v in value.items():
                            # For list fields, extend instead of replace
                            if isinstance(v, list) and isinstance(full_state.get(k), list):
                                full_state[k].extend(v)
                            else:
                                full_state[k] = v

                    if "architect" in update:
                        status.update(label="🔍 Architect extracting factors...")

                    if "believer" in update:
                        status.update(label="💬 Believer arguing in favour of the point...")

                    if "skeptic" in update:
                        status.update(label="⚔️ Skeptic opposing the topic...")

                    if "rebuttal" in update:
                        status.update(label="🔄 Rebuttal opposing the Skeptic's points...")

                    if "judge" in update:
                        status.update(label="⚖️ Judge giving fair judgement after hearing all three...")

                final_state = full_state
                status.update(label="✅ Analysis Complete!", state="complete")

            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
                st.stop()

        # 4. Display Results
        col1, col2 = st.columns([1, 2])

        with col1:
            st.subheader("📋 Case Files")
            for factor in final_state["factors_history"]:
                st.info(f"**Factor:** {factor}")

        with col2:
            st.subheader("⚖️ Final Verdict")
            with st.expander("View Full Strategic Analysis", expanded=True):
                st.markdown(final_state["final_report"])

        # 5. Debate Trace
        st.subheader("🗣️ Debate Trace")
        debate = final_state["debate_history"]
        factors = final_state["factors_history"]

        for i in range(0, len(debate), 3):
            factor_idx = i // 3
            factor = factors[factor_idx] if factor_idx < len(factors) else f"Factor {factor_idx + 1}"
            with st.expander(f"Factor: {factor}"):
                if i < len(debate):
                    st.info(debate[i])           # Believer
                if i + 1 < len(debate):
                    st.warning(debate[i + 1])    # Skeptic
                if i + 2 < len(debate):
                    st.success(debate[i + 2])    # Rebuttal

        # 6. Execution Log
        st.subheader("🔍 Execution Log")
        with st.expander("View Transparency Log"):
            for entry in final_state["execution_log"]:
                st.text(entry)

    else:
        st.warning("Please paste a report before starting the analysis.")