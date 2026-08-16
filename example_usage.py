# Example: How to use DeepSeek in your corruption tracker

from deepseek_integration import (
    get_deepseek_client, 
    analyze_with_deepseek,
    query_regulations
)

# Example 1: Direct client usage
print("Example 1: Direct client usage")
client = get_deepseek_client()

# Quick analysis
contract_data = "Contract for construction worth £5M awarded without tender process"
analysis = analyze_with_deepseek(contract_data)
print(f"Contract analysis: {analysis}")

# Example 2: Regulations query
print("\nExample 2: Regulations query")
answer = query_regulations("What are the rules for single-source contracts in UK?")
print(f"Regulations answer: {answer[:200]}...")

# Example 3: Batch analysis
print("\nExample 3: Batch analysis (simulated)")
contracts = [
    "£10M IT contract, competitive tender, 3 bidders",
    "£2M consultancy, direct award, family connection",
    "£500k services, framework agreement, proper process"
]

for i, contract in enumerate(contracts, 1):
    result = analyze_with_deepseek(contract)
    risk = result.get('risk_score', 0.5)
    print(f"Contract {i}: Risk score = {risk:.2f}")
