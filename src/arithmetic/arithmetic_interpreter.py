
# Simple Arithmetic Expression - Interpreter

from src.arithmetic.arithmetic_parser import parse

# Simpan nilai variabel
variables = {}

# Convert value to PHP-like string
def to_string(value):
    if isinstance(value, float) and value.is_integer():
        return str(int(value))

    return str(value)

# Evaluasi expression
def evaluate(expression):

    # Number
    if expression[0] == 'number':
        return expression[1]

    # Variable
    elif expression[0] == 'variable':
        name = expression[1]

        if name not in variables:
            raise NameError(f"Undefined variable: {name}")

        return variables[name]

    # String
    elif expression[0] == 'string':
        return expression[1][1:-1].replace(r'\n', '\n')

    # Binary operation
    elif expression[0] == 'binary':
        operator = expression[1]
        left = evaluate(expression[2])
        right = evaluate(expression[3])

        if operator == '+':
            return left + right
        elif operator == '-':
            return left - right
        elif operator == '*':
            return left * right
        elif operator == '/':
            return left / right
        elif operator == '.':
            return to_string(left) + to_string(right)

    raise ValueError("Invalid expression")


# Menjalankan statement
def execute(statements):

    global variables
    variables = {}

    for statement in statements:

        # Assignment statement
        if statement[0] == 'assign':
            name = statement[1]
            value = evaluate(statement[2])
            variables[name] = value

        # Print statement
        elif statement[0] == 'print':
            result = evaluate(statement[1])
            print(result, end='')


# Menjalankan source code PHP
def interpret(source_code):
    syntax_tree = parse(source_code)
    execute(syntax_tree)
