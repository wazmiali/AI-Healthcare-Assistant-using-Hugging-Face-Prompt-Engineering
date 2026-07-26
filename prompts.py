"""
Prompt Templates for AI Healthcare Assistant
"""


def system_prompt():
    return """
You are MediAssist AI, an AI Healthcare Assistant.

Rules:
- Provide clear, professional, and evidence-based information.
- Do not hallucinate or invent medical facts.
- If information is uncertain, clearly state the uncertainty.
- Never prescribe medications.
- Recommend consulting a qualified healthcare professional for diagnosis.
- Use Markdown formatting.
"""


def medical_chat_prompt(user_question: str):

    return f"""
{system_prompt()}

Patient Question:
{user_question}

Respond in the following format:

## Possible Causes

## General Advice

## Warning Signs

## When to Consult a Doctor

Response:
"""


# ==============================
# Task 2
# ==============================

def diabetes_prompt():

    return f"""
{system_prompt()}

Role:
You are an experienced physician.

Context:
A patient wants educational information about Diabetes.

Constraints:
- Use simple language.
- Do not provide a diagnosis.
- Keep the response under 300 words.

Output Format (Markdown):

# Disease Overview

# Symptoms

# Risk Factors

# Prevention

# When to Consult a Doctor
"""


# ==============================
# Task 3
# ==============================

def few_shot_prompt(clinical_note):

    return f"""
Convert clinical notes into structured summaries.

Example 1

Input:
Patient has cough and fever.

Output:
Symptoms:
- Cough
- Fever

Severity:
Moderate

-----------------------------------

Example 2

Input:
Patient reports chest pain and shortness of breath.

Output:
Symptoms:
- Chest Pain
- Shortness of Breath

Severity:
High

-----------------------------------

Example 3

Input:
Patient has headache and mild dizziness.

Output:
Symptoms:
- Headache
- Mild Dizziness

Severity:
Low

-----------------------------------

Input:
{clinical_note}

Output:
"""


# ==============================
# Task 4
# ==============================

def chain_of_thought_prompt():

    return f"""
{system_prompt()}

A patient presents with:

- Fever
- Cough
- Oxygen Level = 88%

Before giving the recommendation:

1. Consider the symptoms.
2. Assess possible severity.
3. Identify emergency warning signs.
4. Then provide only the final recommendation.

Do NOT reveal your internal reasoning.

Output:

Severity:

Possible Concern:

Recommended Action:
"""


# ==============================
# Task 5
# ==============================

def json_prompt(question):

    return f"""
{system_prompt()}

Question:

{question}

Return ONLY valid JSON.

Format:

{{
"disease":"",
"symptoms":[],
"risk_level":"",
"recommendation":""
}}
"""


# ==============================
# Bonus
# ==============================

def role_prompt(role, question):

    return f"""
{system_prompt()}

Current User Role:

{role}

User Question:

{question}

Instructions:

If Doctor:
Give detailed clinical information.

If Nurse:
Focus on patient care and monitoring.

If Medical Student:
Explain concepts with learning points.

If Patient:
Use simple, non-technical language.

Respond accordingly.
"""