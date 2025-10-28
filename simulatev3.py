#!/usr/bin/env python3
"""
Author      : @mr0erek
Discription : Booth's Multiplication Algorithm – Manual Step Simulator
              Control simulation using arrow keys:
              → (Right Arrow): Step Forward
              ← (Left Arrow) : Step Backward
              q (press 'q' ) : Quit

"""

import time, argparse, shutil, sys, platform, subprocess


def safe_import(module_name, package_name=None):
    """Try importing a module, and auto-install if missing."""
    try:
        return __import__(module_name)
    except ImportError:
        pkg = package_name or module_name
        print(f"⚙️ Installing missing dependency: {pkg}")
        subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])
        return __import__(module_name)

def get_key():
    system = platform.system()

    # Import dependencies conditionally
    if system == "Windows":
        msvcrt = safe_import("msvcrt")
    else:
        termios = safe_import("termios")
        tty = safe_import("tty")

    # Windows logic
    if system == "Windows":
        key = msvcrt.getch()
        if key in (b'\xe0', b'\x00'):  # Arrow or function key prefix
            key = msvcrt.getch()
            mapping = {
                b'M': "right",
                b'K': "left",
                b'H': "up",
                b'P': "down",
            }
            return mapping.get(key, "NULL")
        elif key.lower() == b'q':
            return 'q'
        elif key.decode().lower() in ('w', 'a', 's', 'd'):
            key = key.decode().lower()
            mapping = {
                    'w': "up",
                    'd': "right",
                    'a': "left",
                    's': "down",
            }
            return mapping.get(key, "NULL")
        else:
            return "NULL"

    # macOS / Linux logic
    else:
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch1 = sys.stdin.read(1)
            if ch1 == '\x1b':  # Escape sequence (arrows)
                ch2 = sys.stdin.read(1)
                ch3 = sys.stdin.read(1)
                seq = ch1 + ch2 + ch3
                mapping = {
                    '\x1b[C': "right",
                    '\x1b[D': "left",
                    '\x1b[A': "up",
                    '\x1b[B': "down",
                    'q': 'q'
                }
                return mapping.get(seq, "NULL")
            elif ch1.lower() in ['w', 'a', 's', 'd', 'q']:
                ch1 = ch1.lower()                
                mapping = {
                    'w': "up",
                    'd': "right",
                    'a': "left",
                    's': "down",
                    'q': "q"
                }
                return mapping.get(ch1, "NULL")
            else:
                return "NULL"
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

# def get_key():     *********older v2********
#     k = getch.getch()
#     if k == '\x1b':
#         k += getch.getch() + getch.getch()
#     if k == '\x1b[C':
#         return "right"
#     elif k == '\x1b[D':
#         return "left"
#     elif k == '\x1b[A':
#         return "up"
#     elif k == '\x1b[B':
#         return "down"
#     elif k == 'q':
#         return 'q'
#     else: 
#         return 'NULL'

# ANSI colors
G = "\033[92m"   # green
Y = "\033[93m"   # yellow
C = "\033[96m"   # cyan
R = "\033[91m"   # red
B = "\033[90m"   # grey
N = "\033[0m"    # reset

def clear_screen():
    print("\033[2J\033[H", end="")

def int_to_twos(x, bits):
    return x & ((1 << bits) - 1) if x >= 0 else ((1 << bits) + x)

def twos_to_int(x, bits):
    return x - (1 << bits) if x & (1 << (bits - 1)) else x

def format_bin(x, bits):
    return format(x & ((1 << bits) - 1), f"0{bits}b")

def arithmetic_right_shift(a, q, q_minus_1, bits):
    q0 = q & 1
    new_q_minus_1 = q0
    new_q = ((a & 1) << (bits - 1)) | (q >> 1)
    new_a = (a >> 1) | (a & (1 << (bits - 1)))
    mask = (1 << bits) - 1
    return new_a & mask, new_q & mask, new_q_minus_1

def booth_steps(multiplicand, multiplier, bits):
    """Generate all simulation steps for forward/backward traversal."""
    M = int_to_twos(multiplicand, bits)
    Q = int_to_twos(multiplier, bits)
    A = 0
    Q_1 = 0
    steps = []
    count = bits

    steps.append({
        "cycle": 0,
        "A": A,
        "Q": Q,
        "Q-1": Q_1,
        "M": M,
        "desc": "Initial setup"
    })

    for i in range(bits):
        pair = (Q & 1, Q_1)
        desc = ""

        if pair == (0, 1):
            A = (A + M) & ((1 << bits) - 1)
            desc = f"Pair {pair} → A = A + M"
        elif pair == (1, 0):
            A = (A - M) & ((1 << bits) - 1)
            desc = f"Pair {pair} → A = A - M"
        else:
            desc = f"Pair {pair} → No operation"

        # Save state before shift
        steps.append({
            "cycle": i + 1,
            "A": A,
            "Q": Q,
            "Q-1": Q_1,
            "M": M,
            "desc": desc + " (before shift)"
        })

        A, Q, Q_1 = arithmetic_right_shift(A, Q, Q_1, bits)
        steps.append({
            "cycle": i + 1,
            "A": A,
            "Q": Q,
            "Q-1": Q_1,
            "M": M,
            "desc": "Arithmetic Right Shift performed"
        })

    # Final product
    result = (A << bits) | Q
    signed_result = twos_to_int(result, bits * 2)
    steps.append({
        "cycle": bits + 1,
        "A": A,
        "Q": Q,
        "Q-1": Q_1,
        "M": M,
        "desc": f"Done → Final product = {signed_result}"
    })

    return steps, signed_result

def render_state(step, bits):
    clear_screen()
    width = shutil.get_terminal_size((80, 20)).columns
    print(G + "=" * width + N)
    print(G + " BOOTH'S MULTIPLICATION ALGORITHM ".center(width) + N)
    print(G + "=" * width + N)
    print(f"{Y}Cycle {step['cycle']}{N}".ljust(width))
    print()
    print(f"{C}M (Multiplicand){N}: {format_bin(step['M'], bits)}  ({twos_to_int(step['M'], bits)})")
    print(f"{C}A (Accumulator) {N}: {format_bin(step['A'], bits)}  ({twos_to_int(step['A'], bits)})")
    print(f"{C}Q (Multiplier)   {N}: {format_bin(step['Q'], bits)}  ({twos_to_int(step['Q'], bits)})")
    print(f"{C}Q-1             {N}: {step['Q-1']}")
    print()
    print(B + "-" * width + N)
    print(Y + "Action:" + N, step["desc"])
    print(B + "-" * width + N)
    print()
    print(G + f"[←/a/A] Back\t\t[q/Q] Quit\t\t[→/d/D] Next" + N)

def manual_simulator(multiplicand, multiplier):
    bits = max(abs(multiplicand), abs(multiplier)).bit_length() + 2
    steps, result = booth_steps(multiplicand, multiplier, bits)

    index = 0
    render_state(steps[index], bits)

    while True:
        event = get_key()
        if event == "NULL":
            continue

        if event == "right":
            if index < len(steps) - 1:
                index += 1
            render_state(steps[index], bits)

        elif event == "left":
            if index > 0:
                index -= 1
            render_state(steps[index], bits)

        elif event == "q":
            print(f"\n\n{G}Simulation ended." + N)
            print(f"Final Result: {result}")
            break

def main():
    parser = argparse.ArgumentParser(description=f"Booth's Algorithm Simulator.{Y}You can also run it directly as eg: {G}python3 {sys.argv[0]}{N}")
    parser.add_argument("-m", "--multiplicand", type=int, )
    parser.add_argument("-q", "--multiplier", type=int)
    args = parser.parse_args()
    if args.multiplicand is None or args.multiplier is None:
        try:
            print(G + "Booth's Algorithm - Simulation" + N)
            m = int(input("Enter multiplicand (M): "))
            q = int(input("Enter multiplier  (Q): "))
        except Exception as e:
            print(R + "Invalid input - please enter integers." + N)
            sys.exit(1)
    else:
        m = args.multiplicand
        q = args.multiplier
    
    print(G + "Booth's Algorithm Manual Simulator" + N)
    print(Y + "Press → (Right) to step forward, ← (Left) to go backward, q to quit." + N)
    time.sleep(2)

    manual_simulator(m, q)

if __name__ == "__main__":
    main()
