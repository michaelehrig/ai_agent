def calculate_fibonacci(n):
    if n <= 0:
        return "Input should be a positive integer"
    elif n == 1:
        return 0
    elif n == 2:
        return 1
    else:
        a, b = 0, 1
        for _ in range(2, n):
            a, b = b, a + b
        return b

if __name__ == "__main__":
    # Example usage:
    print(f"The 1st Fibonacci number is: {calculate_fibonacci(1)}")
    print(f"The 2nd Fibonacci number is: {calculate_fibonacci(2)}")
    print(f"The 7th Fibonacci number is: {calculate_fibonacci(7)}")
    print(f"The 10th Fibonacci number is: {calculate_fibonacci(10)}")
    print(f"The 0th Fibonacci number is: {calculate_fibonacci(0)}")
