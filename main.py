from agents.orchestrator import OrchestratorAgent
import json


def run_system():
    print("\n==============================")
    print(" Agentic AI Dispute Resolver ")
    print("==============================\n")

    agent = OrchestratorAgent()

    while True:
        user_input = input("\nEnter complaint (or type 'exit'): ")

        if user_input.lower() == "exit":
            print("Exiting system...")
            break

        result = agent.process(user_input)

        print("\n--- FINAL RESPONSE ---")
        print(json.dumps(result, indent=4))


if __name__ == "__main__":
    run_system()