def prompt_int(message: str) -> int:
  
    while True:
        raw = input(message).strip()
        try:
            return int(raw)
        except ValueError:
            print("Please enter a valid whole number.")


def prompt_float(message: str) -> float:
   
    while True:
        raw = input(message).strip()
        try:
            return float(raw)
        except ValueError:
            print("Please enter a valid number.")


def prompt_nonempty(message: str) -> str:
  
    while True:
        raw = input(message).strip()
        if raw:
            return raw
        print("This field cannot be empty.")


def print_divider() -> None:
    
    print("-" * 40)
