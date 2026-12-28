
# Testing Lexical Analyzer - Simple Arithmetic Expression

from src.arithmetic.arithmetic_lexer import lexer

# Sample PHP source code pada soal
source_code = r'''<?php
$num1 = 10;
$num2 = 20;
$num3 = 30;
$sum = $num1 + $num2 + $num3;
$avg = $sum/3;
PRINT "Num1 is " . $num1 . "\n";
PRINT "Num2 is " . $num2 . "\n";
PRINT "Num3 is " . $num3 . "\n";
PRINT "Sum 3 numbers is " . $sum . "\n";
PRINT "Average is " . $avg;
?>'''

# Analisa source code
lexer.lineno = 1
lexer.input(source_code)

print(f"{'TOKEN TYPE':<15} {'TOKEN VALUE':<25} LINE")
print("-" * 50)

for token in lexer:
    print(f"{token.type:<15} {str(token.value):<25} {token.lineno}")
