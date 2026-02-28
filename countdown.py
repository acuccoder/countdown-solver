import math

# ========================
# CONFIGURATION LIMITS
# ========================

MAX_VALUE = 10**6
MAX_DEPTH = 6
MAX_FACTORIAL = 8
MAX_EXPONENT = 6
MAX_ROOT = 6


# ========================
# Utility Functions
# ========================

def safe_factorial(n):
    if 0 <= n <= MAX_FACTORIAL:
        return math.factorial(n)
    return None


def safe_power(a, b):
    if 0 <= b <= MAX_EXPONENT:
        try:
            result = a ** b
            if abs(result) <= MAX_VALUE:
                return result
        except:
            pass
    return None


def safe_root(a, k):
    if k < 2 or k > MAX_ROOT:
        return None
    if a < 0:
        return None
    r = round(a ** (1/k))
    if r ** k == a:
        return r
    return None


def canonical(values):
    return tuple(sorted(values))


# ========================
# Solver
# ========================

def solve(numbers, target):

    initial_state = tuple((n, str(n)) for n in numbers)
    visited = set()

    def dfs(state, depth):
        values = [v for v, _ in state]

        if target in values:
            for v, expr in state:
                if v == target:
                    return expr

        if depth >= MAX_DEPTH:
            return None

        key = (canonical(values), depth)
        if key in visited:
            return None
        visited.add(key)

        n = len(state)

        # ========================
        # Unary Operations
        # ========================
        for i in range(n):
            val, expr = state[i]

            # ----- Factorial (blocked if it does nothing) -----
            if isinstance(val, int):
                f = safe_factorial(val)
                if (
                    f is not None
                    and f != val              # <-- blocks 0!, 1!, 2!
                    and abs(f) <= MAX_VALUE
                ):
                    new_state = list(state)
                    new_state[i] = (f, f"({expr}!)")
                    result = dfs(tuple(new_state), depth + 1)
                    if result:
                        return result

            # ----- Roots -----
            for k in range(2, MAX_ROOT + 1):
                r = safe_root(val, k)
                if r is not None and r != val:
                    new_state = list(state)
                    new_state[i] = (r, f"({k}√{expr})")
                    result = dfs(tuple(new_state), depth + 1)
                    if result:
                        return result

        # ========================
        # Binary Operations
        # ========================
        for i in range(n):
            for j in range(i + 1, n):
                a, expr_a = state[i]
                b, expr_b = state[j]

                rest = [state[k] for k in range(n) if k != i and k != j]

                candidates = []

                # Addition
                candidates.append((a + b, f"({expr_a}+{expr_b})"))

                # Subtraction
                candidates.append((a - b, f"({expr_a}-{expr_b})"))
                candidates.append((b - a, f"({expr_b}-{expr_a})"))

                # Multiplication
                candidates.append((a * b, f"({expr_a}*{expr_b})"))

                # Division
                if b != 0 and a % b == 0:
                    candidates.append((a // b, f"({expr_a}/{expr_b})"))
                if a != 0 and b % a == 0:
                    candidates.append((b // a, f"({expr_b}/{expr_a})"))

                # Exponent
                p = safe_power(a, b)
                if p is not None:
                    candidates.append((p, f"({expr_a}^{expr_b})"))

                p = safe_power(b, a)
                if p is not None:
                    candidates.append((p, f"({expr_b}^{expr_a})"))

                for val_new, expr_new in candidates:
                    if abs(val_new) > MAX_VALUE:
                        continue
                    new_state = rest + [(val_new, expr_new)]
                    result = dfs(tuple(new_state), depth + 1)
                    if result:
                        return result

        return None

    return dfs(initial_state, 0)

print("Enter numbers (comma separated with no spaces):")
numbers = list(map(int, input().split(',')))
print("Enter target number:")
target = int(input())

solution = solve(numbers, target)

if solution:
    print("Solution:", solution)
else:
    print("No solution found within limits.")