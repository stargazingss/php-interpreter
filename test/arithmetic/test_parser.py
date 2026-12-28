
# Testing Syntax Analyzer - Simple Arithmetic Expression

from src.arithmetic.arithmetic_parser import parse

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
try:
    result = parse(source_code)

    print("Syntax Analysis Successful!")
    print("\nAbstract Syntax Tree:")
    print(result)

except SyntaxError as error:
    print("Syntax Analysis Failed!")
    print(error)
