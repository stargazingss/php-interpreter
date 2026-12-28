from lexical_analyzer import tokenize, read_source, print_tokens
from syntax_analyzer import parse, print_ast

def eval_expr(node, env):
    node_type = node['type']
    if node_type in ('Number', 'String'):
        return node['value']
    if node_type == 'Variable':
        name = node['name']
        if name not in env:
            raise NameError(f"Runtime error: undefined variable {name}")
        return env[name]
    if node_type == 'Concat':
        return str(eval_expr(node['left'], env)) + str(eval_expr(node['right'], env))
    if node_type == 'Comparison':
        left = eval_expr(node['left'], env)
        right = eval_expr(node['right'], env)
        if node['operator'] == '>':
            return left > right
    raise ValueError(f"Runtime error: unknown expression type {node_type}")

def exec_statements(statements, env, output):
    for stmt in statements:
        stmt_type = stmt['type']
        if stmt_type == 'Assignment':
            env[stmt['name']] = eval_expr(stmt['value'], env)
        elif stmt_type in ('Print', 'Echo'):
            output.append(str(eval_expr(stmt['value'], env)))
        elif stmt_type == 'IfStatement':
            if eval_expr(stmt['condition'], env):
                exec_statements(stmt['then_body'], env, output)
            else:
                exec_statements(stmt['else_body'], env, output)

def execute(ast):
    env = {}
    output = []
    exec_statements(ast['body'], env, output)
    return ''.join(output)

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

    try:
        result['output'] = execute(result['ast'])
    except (NameError, ValueError) as e:
        result['errors'] = [str(e)]
        return result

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