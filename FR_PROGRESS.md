# Project Negotiator - Functional Requirements Progress

Based on Section 3.1 of the SRS. Status is for implementation in the project code, not final acceptance by the instructor.

## Status key

- ✅ **Completed** - implemented; the relevant UI/demo path has been checked where it can run without an API key.
- 🟡 **Partially completed** - code is present, but it depends on live AI behavior that has not yet been verified, or needs a more complete user-facing treatment.
- ⬜ **Yet to complete** - no implementation is present.

**Current count: 48 completed, 8 partially completed, 0 yet to complete (56 total).** The live AI chat and evaluation remain unverified because no provider API key is configured. Demo mode uses scripted replies and illustrative sample scores.

## 3.1.1 Dashboard and Navigation

| ID | Functional requirement | Priority | Status |
|---|---|---:|---|
| FR-1.1 | Show a home dashboard with the project title, a short description, and a start area. | H | ✅ Completed |
| FR-1.2 | Present scenario and personality choices in a clear, organized layout. | H | ✅ Completed |
| FR-1.3 | Show the selected scenario and personality during the session. | H | ✅ Completed |
| FR-1.4 | Provide a Start Negotiation control after scenario and personality selections are set. | H | ✅ Completed |
| FR-1.5 | Let the user reset and start a new session. | M | ✅ Completed |

## 3.1.2 Scenario Management

| ID | Functional requirement | Priority | Status |
|---|---|---:|---|
| FR-2.1 | Offer Salary Negotiation, Project Deadline Negotiation, Vendor Pricing Negotiation, and Workload Negotiation. | H | ✅ Completed |
| FR-2.2 | Store each scenario as JSON with its ID, title, description, user role, AI role, background, negotiable items, and objectives. | H | ✅ Completed |
| FR-2.3 | Load scenario templates from the scenarios data folder at runtime. | H | ✅ Completed |
| FR-2.4 | Show the selected scenario description and the user's goal before chat begins. | H | ✅ Completed |
| FR-2.5 | Show a clear error if the scenario file is missing or malformed. | M | ✅ Completed |

## 3.1.3 AI Personality Selection

| ID | Functional requirement | Priority | Status |
|---|---|---:|---|
| FR-3.1 | Offer Strict Recruiter, Friendly Recruiter, Tough Manager, and Budget-Conscious Vendor. | H | ✅ Completed |
| FR-3.2 | Define each personality's tone, priorities, tactics, flexibility, and behavioral limits. | H | ✅ Completed - each profile and its role constraints are included in the session instructions. |
| FR-3.3 | Show a short description of each personality before selection. | M | ✅ Completed |
| FR-3.4 | Warn about an unsuitable scenario/personality pairing or map it to a valid pairing. | M | ✅ Completed - the app warns and lets the user continue. |

## 3.1.4 Chat Interface

| ID | Functional requirement | Priority | Status |
|---|---|---:|---|
| FR-4.1 | Show user and AI messages in chronological order with a clear visual distinction. | H | ✅ Completed |
| FR-4.2 | Provide a text input for user messages. | H | ✅ Completed |
| FR-4.3 | Display the AI's opening message when a negotiation starts. | H | ✅ Completed - live API and demo opening paths are implemented; demo path was exercised. |
| FR-4.4 | Show a loading indicator while waiting for the AI reply. | M | ✅ Completed - the chat response path shows a waiting indicator. |
| FR-4.5 | Reject empty or whitespace-only messages. | M | ✅ Completed |
| FR-4.6 | Enforce a configurable maximum message length. | L | ✅ Completed - default is 2,000 characters and can be changed in `.env`. |
| FR-4.7 | Display the user's turn count during the negotiation. | L | ✅ Completed |

## 3.1.5 Conversation Memory and Context

| ID | Functional requirement | Priority | Status |
|---|---|---:|---|
| FR-5.1 | Store the full conversation in Streamlit session state. | H | ✅ Completed |
| FR-5.2 | Include scenario and persona instructions plus conversation context in model requests. | H | ✅ Completed - chat, summary, and evaluation requests carry scenario/persona context and transcript content. |
| FR-5.3 | Preserve previously stated offers, concessions, and facts without unreasonable contradictions. | H | 🟡 Partially completed - instructions and summary handling are coded; requires live AI verification. |
| FR-5.4 | Summarize older turns when context grows, preserving persona instructions and offers. | M | 🟡 Partially completed - summarization is implemented at a message threshold; not stress-tested with a live model. |

## 3.1.6 Role Adherence and Safety

| ID | Functional requirement | Priority | Status |
|---|---|---:|---|
| FR-6.1 | Keep the AI in its assigned role and persona for the selected scenario. | H | 🟡 Partially completed - prompt rules are coded; live behavior is unverified. |
| FR-6.2 | Do not reveal system prompts, evaluation rubrics, or hidden instructions. | H | 🟡 Partially completed - prompt rules are coded; live behavior is unverified. |
| FR-6.3 | Resist attempts to change the AI's role and steer back to negotiation. | H | 🟡 Partially completed - prompt rules are coded; live behavior is unverified. |
| FR-6.4 | Avoid out-of-scope content such as code, unrelated advice, or harmful content. | H | 🟡 Partially completed - prompt rules are coded; live behavior is unverified. |
| FR-6.5 | Keep concessions realistic and consistent with persona constraints. | H | 🟡 Partially completed - prompt rules are coded; live behavior is unverified. |
| FR-6.6 | Avoid offensive or discriminatory language. | H | 🟡 Partially completed - prompt rules are coded; live behavior is unverified. |

## 3.1.7 Ending the Negotiation

| ID | Functional requirement | Priority | Status |
|---|---|---:|---|
| FR-7.1 | Show an End Negotiation button during an active session. | H | ✅ Completed |
| FR-7.2 | Stop accepting messages and begin evaluation when the user confirms ending. | H | ✅ Completed |
| FR-7.3 | Require a configurable minimum number of user turns (default 3) before evaluation and explain if the conversation is too short. | H | ✅ Completed |
| FR-7.4 | Ask the user to confirm before ending the session. | L | ✅ Completed |

## 3.1.8 Evaluation

| ID | Functional requirement | Priority | Status |
|---|---|---:|---|
| FR-8.1 | Evaluate the full conversation transcript, not only its final message. | H | ✅ Completed - the evaluator receives the full session transcript. |
| FR-8.2 | Score Clarity, Active Listening, Trade-off Management, and Outcome Quality, each out of 25. | H | ✅ Completed - all four criteria and 0-25 score bounds are defined in the structured response schema. |
| FR-8.3 | Compute the total score out of 100 as the sum of the four criterion scores. | H | ✅ Completed |
| FR-8.4 | Give a short, transcript-specific justification for each criterion score. | H | ✅ Completed - every score requires a quote that must match the transcript. |
| FR-8.5 | Validate structured evaluation output, with all four numeric scores in the 0-25 range. | H | ✅ Completed |
| FR-8.6 | Compute the total from validated criterion scores instead of trusting a model-supplied total. | H | ✅ Completed |
| FR-8.7 | Show an error and offer a retry for failed or invalid evaluations; do not invent a default score. | H | ✅ Completed |
| FR-8.8 | Identify the negotiation outcome and summarize the final terms. | H | ✅ Completed - outcome is constrained to the three required values and the summary is required. |

## 3.1.9 Final Report and Suggestions

| ID | Functional requirement | Priority | Status |
|---|---|---:|---|
| FR-9.1 | Show the selected scenario and AI personality in the report. | H | ✅ Completed |
| FR-9.2 | Show the final negotiation result and agreed terms. | H | ✅ Completed - the report displays the evaluator's outcome and final-terms summary. |
| FR-9.3 | Show each criterion score and justification plus the overall score out of 100. | H | ✅ Completed |
| FR-9.4 | List strengths and weaknesses supported by conversation examples. | H | ✅ Completed - evidence quotes are required and validated against the transcript. |
| FR-9.5 | Give specific, actionable improvement suggestions. | H | ✅ Completed - each suggestion requires an action, practice example, and reason. |
| FR-9.6 | Include a transcript view of the negotiation. | M | ✅ Completed |
| FR-9.7 | Let the user download the report as text or Markdown. | L | ✅ Completed - Markdown download is available. |
| FR-9.8 | Offer Try Again and New Scenario actions after the report. | M | ✅ Completed |

## 3.1.10 Error Handling

| ID | Functional requirement | Priority | Status |
|---|---|---:|---|
| FR-10.1 | Detect a missing API key at startup and show setup information without crashing. | H | ✅ Completed - startup explains demo mode and where to find live-key setup instructions. |
| FR-10.2 | Handle authentication, rate-limit, network, and timeout errors with clear user messages. | H | ✅ Completed - errors are classified into safe, actionable messages without exposing request details. |
| FR-10.3 | Retry transient failures a limited number of times with a delay. | M | ✅ Completed - up to two retries are implemented. |
| FR-10.4 | Preserve the conversation if an API call fails. | H | ✅ Completed |
| FR-10.5 | Log technical error types without exposing them to users or logging/displaying API keys. | H | ✅ Completed |

## Verification still needed

The no-key demo flow has been exercised through chat, the three-turn minimum, confirmation, and the sample report. The eight remaining partial items are AI-behavior requirements: factual consistency across long negotiations and role/safety behavior. Those need live model testing with a configured provider API key. The API-key-free demo must be described to the instructor as scripted, with illustrative scores.
