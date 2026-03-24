import os
import time
from datetime import datetime
from dotenv import load_dotenv
from groq import Groq
from state import AgentState

load_dotenv()

# Check for Groq API Key
key = os.getenv("GROQ_API_KEY")
if key:
    print("✅ Groq API Key found!")
else:
    print("❌ Groq API Key NOT found. Check your .env file.")

# Initialize Groq client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def call_llm(system_prompt: str, user_content: str, max_retries: int = 5) -> str:
    """Helper function to call Groq LLM with retry logic for rate limiting."""
    for attempt in range(max_retries):
        try:
            # Small delay between calls to avoid rate limiting
            if attempt > 0:
                wait_time = 2 ** attempt  # exponential backoff: 2, 4, 8, 16s
                print(f"⏳ Rate limited. Retrying in {wait_time}s (attempt {attempt + 1}/{max_retries})...")
                time.sleep(wait_time)
            else:
                time.sleep(1)  # 1s gap between calls

            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content}
                ],
                temperature=0
            )
            return response.choices[0].message.content
        except Exception as e:
            error_str = str(e)
            if "rate_limit" in error_str.lower() or "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                if attempt == max_retries - 1:
                    raise
                continue
            else:
                raise
    raise Exception("Max retries exceeded for LLM call")


def factor_extractor(state: AgentState):
    """Analyzes the report and identifies key factors."""
    
    system_prompt = (
        "You are the Lead Architect for Project AETHER. "
        "Extract exactly 3 key factors from the report that require deep analysis. "
        "Return them as a simple comma-separated list."
    )
    
    response_content = call_llm(system_prompt, state["report_text"])
    
    factors_list = [f.strip() for f in response_content.split(",")]
    
    return {
        "factors": factors_list, 
        "factors_history": factors_list,
        "execution_log": [f"[{datetime.now().strftime('%H:%M:%S')}] 🏗️ ARCHITECT completed — Extracted {len(factors_list)} factors: {', '.join(factors_list)}"]
    }


def believer_agent(state: AgentState):
    """Generates supportive arguments for a specific factor."""
    current_factor = state["factors"][0]
    
    system_prompt = (
        f"You are the Supportive Agent. Focus only on the factor: {current_factor}. "
        "Provide 3 strong, evidence-based reasons why this is a STRENGTH or an OPPORTUNITY. "
        "Be persuasive and professional."
    )
    
    response_content = call_llm(system_prompt, state["report_text"])
    
    return {
        "debate_history": [f"BELIEVER: {response_content}"],
        "execution_log": [f"[{datetime.now().strftime('%H:%M:%S')}] ✅ BELIEVER completed — Factor: {current_factor}"]
    }


def skeptic_agent(state: AgentState):
    """Challenges the supportive arguments."""
    current_factor = state["factors"][0]
    last_argument = state["debate_history"][-1]
    
    system_prompt = (
        f"You are the Opposing Agent. Challenge this argument for {current_factor}: "
        f"'{last_argument}'"
    )
    
    response_content = call_llm(system_prompt, state["report_text"])
    
    return {
        "debate_history": [f"SKEPTIC: {response_content}"],
        "execution_log": [f"[{datetime.now().strftime('%H:%M:%S')}] ⚔️ SKEPTIC completed — Factor: {current_factor}"]
    }

def rebuttal_agent(state: AgentState):
    current_factor = state["factors"][0]
    believer_argument = state["debate_history"][-2]
    skeptic_challenge = state["debate_history"][-1]
    
    system_prompt = (
        f"You are the Believer who previously argued: '{believer_argument}' "
        f"for the factor: {current_factor}. "
        f"The Skeptic has challenged you with: '{skeptic_challenge}'. "
        f"Understand the Skeptic's points, refine your original arguments, "
        f"and challenge back with stronger evidence and reasoning."
    )
    
    response_content = call_llm(system_prompt, state["report_text"])
    
    remaining_factors = state["factors"][1:]  # skip first factor
    
    return {
        "debate_history": [f"REBUTTAL: {response_content}"],
        "factors": remaining_factors,
        "execution_log": [f"[{datetime.now().strftime('%H:%M:%S')}] 🔄 REBUTTAL completed — Factor: {current_factor}"]
    }

def judge_agent(state: AgentState):
    """Synthesizes the debate into a final actionable report."""
    debate_text = "\n".join(state["debate_history"])
    
    system_prompt = (
        "You are the Final Judge and Synthesizer. "
         "Review the following debate between a Believer and a Skeptic. "
        "Your task is to produce a Final Report that: "
        "1. Summarizes the key benefits and the critical risks found. "
        "2. Provides a 'Mitigation Strategy' for each risk. "
        "3. Gives a final 'Go/No-Go' recommendation based on the evidence. "
        "Ensure the tone is objective and transparent."
    )
    
    response_content = call_llm(system_prompt, debate_text)
    
    return {
        "final_report": response_content,
        "execution_log": [f"[{datetime.now().strftime('%H:%M:%S')}] ⚖️ JUDGE completed — Final report generated"]
    }
