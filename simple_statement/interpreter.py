# Simple Statement - PHP Script (Interpreter)

from lexical_analyzer import tokenize, read_source, print_tokens
from syntax_analyzer import parse, print_ast

def execute(ast):
    return ''.join(statement['value'] for statement in ast['body'])

def run(source):
    result = {'tokens': [], 'ast': None, 'output': '', 'errors': []}

    token_list, errors = tokenize(source)
    result['tokens'] = [
        {'line': t.lineno, 'type': t.type, 'value': t.value} for t in token_list]
    if errors:
        result['errors'] = errors
        return result

    try:
        result['ast'] = parse(token_list)
    except SyntaxError as e:
        result['errors'] = [str(e)]
        return result

    result['output'] = execute(result['ast'])
    return result

def main():
    source = read_source()
    print("SOURCE:")
    print(source)

    result = run(source)

    print("=== 1. LEXICAL ANALYSIS ===")
    print_tokens(tokenize(source)[0])

    if result['ast']:
        print("\n=== 2. SYNTAX ANALYSIS ===")
        print_ast(result['ast'])

    if result['errors']:
        print("\n=== ERROR ===")
        print('\n'.join(result['errors']))
    else:
        print("\n=== 3. INTERPRETER OUTPUT ===")
        print(result['output'])

if __name__ == '__main__':
    main()
