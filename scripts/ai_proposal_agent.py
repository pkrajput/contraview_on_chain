import os
from typing import Dict, Any
from openai import OpenAI

def generate_response(
    prompt: str,
    model: str = "gpt-4o",
    temperature: float = 0.0,
    max_tokens: int = 2048,
) -> str:
    """
    Returns LLM response. Strips code fences if present.
    Requires OPENAI_API_KEY in env.
    """
    client = OpenAI()
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature,
        max_tokens=max_tokens,
    )
    out = (resp.choices[0].message.content or "").strip()
    if out.startswith("```"):
        lines = out.splitlines()
        if len(lines) >= 2:
            out = "\n".join(lines[1:-1]).strip()
    return out


class AIProposalAgent:
    """AI agent that analyzes and generates DAO proposals"""
    
    def analyze_proposal(self, proposal_desc: str, context: Dict[str, Any] = None) -> str:
        """Analyze a proposal and provide recommendation"""
        prompt = f"""You are an AI advisor for a DAO. Analyze this proposal:

Proposal: {proposal_desc}

Context: {context or 'No additional context'}

Provide:
1. Risk assessment (Low/Medium/High)
2. Potential impacts
3. Recommendation (Approve/Reject/Request Changes)
4. Reasoning (2-3 sentences)

Format as JSON."""
        
        return generate_response(prompt)
    
    def generate_proposal(self, intent: str, dao_state: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a proposal based on intent"""
        prompt = f"""You are an AI DAO proposal generator. 

Intent: {intent}
DAO State: {dao_state}

Generate a structured proposal with:
1. Title
2. Description (2-3 sentences)
3. Action calldata (function name and parameters as JSON)
4. Justification

Format as JSON with keys: title, description, action, justification"""
        
        response = generate_response(prompt)
        
        import json
        try:
            return json.loads(response)
        except:
            return {"raw": response}
    
    def voting_recommendation(self, proposal_id: int, proposal_data: Dict) -> str:
        """Get voting recommendation for a proposal"""
        prompt = f"""As a DAO voting advisor, analyze proposal #{proposal_id}:

{proposal_data}

Provide voting recommendation:
- Vote: FOR/AGAINST/ABSTAIN
- Confidence: 0-100%
- Key reasons (bullet points)

Format as JSON."""
        
        return generate_response(prompt)


if __name__ == "__main__":
    # Demo
    agent = AIProposalAgent()
    
    analysis = agent.analyze_proposal(
        "Allocate 100,000 tokens to community treasury",
        {"treasury_balance": "500,000 tokens", "total_supply": "1,000,000"}
    )
    print("Analysis:", analysis)
