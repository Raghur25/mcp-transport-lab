# 1. SCHEMA — what the model is told about the tool

convert_currency_schema = {
    "name": "convert_currency",
    "description":"Converts currency from one type to another",
    "parameters" : {
        "type" : "object",
        "properties" : {
            "amount" : {"type": "number"},
            "from_currency" : {"type": "string", "enum": ["USD", "EUR","INR"]},
            "to_currency" : {"type" : "string" , "enum": ["USD","EUR","INR"]}
        },
        "required" : ["amount", "from_currency","to_currency"]
    }
}

#2 Handler

def convert_currency(amount: float, from_currency: str, to_currency: str):
    rates = {"USD": 1, "EUR": 0.9 , "INR": 83}
    amount_in_usd = amount/rates[from_currency]
    converted_amount = amount_in_usd * rates[to_currency]
    return f"{amount} {from_currency} = {converted_amount:.2f} {to_currency}"

tool_registry = {
    "convert_currency" : convert_currency
}

fake_model_tool_call = {
    "name":"convert_currency",
    "arguments": {"amount": 50, "from_currency": "EUR", "to_currency": "INR"}
}
function_to_run = tool_registry[fake_model_tool_call["name"]]
result = function_to_run(**fake_model_tool_call["arguments"])
print(result)