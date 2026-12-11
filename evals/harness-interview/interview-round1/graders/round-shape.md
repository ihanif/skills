---
type: llm
---
PASS if the final message asks at least 3 numbered questions together, and every question carries a recommended answer. For a list question (such as candidates for a Never list), the proposed list counts as the recommendation. A question marked as needing the user's judgement still needs a recommendation.
FAIL if it asks only one or two questions, or any question has neither a recommended answer nor a proposed list.
