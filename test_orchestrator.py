from agents.orchestrator import OrchestratorAgent

agent = OrchestratorAgent()

TEST_CASES = [
    {
        "name": "✅ Valid refund",
        "input": "I want a refund for order 1001",
        "user_id": 1,                           # customer 1 owns 1001 ✔
    },
    {
        "name": "✅ Valid return",
        "input": "I'd like to return my order 1002",
        "user_id": 2,                           # customer 2 owns 1002 ✔
    },
    {
        "name": "✅ Valid replacement",
        "input": "Please send a replacement for order 1003",
        "user_id": 3,                           # customer 3 owns 1003 ✔
    },
    {
        "name": "❌ Wrong user (unauthorized)",
        "input": "Refund for order 1001",
        "user_id": 2,                           # FIX: user 2 doesn't own 1001
    },
    {
        "name": "❌ Already refunded",
        "input": "I want a refund for order 1005",
        "user_id": 2,                           # FIX: customer 2 owns 1005, refunded=1
    },
    {
        "name": "❌ Fraud detection",
        "input": "I want a refund for order 1004",
        "user_id": 1,                           # FIX: customer 1 owns 1004
                                                # add 2 more disputes first (see below)
    },
    {
        "name": "❌ Unclear intent",
        "input": "I have a problem with order 1001",
        "user_id": 1,
    },
    {
        "name": "❌ No order ID",
        "input": "I want a refund please",
        "user_id": 1,
    },
]
print("\n" + "="*60)
print("  ORCHESTRATOR TEST RUN")
print("="*60)

for case in TEST_CASES:
    print(f"\n🔹 {case['name']}")
    print(f"   Input   : {case['input']}")
    result = agent.process(case["input"], case["user_id"])
    print(f"   Intent  : {result.get('intent')}")
    print(f"   Decision: {result.get('decision')}")
    print(f"   Reason  : {result.get('reason')}")
    print(f"   Steps   : {' → '.join(result.get('steps', []))}")
    print("-"*60)