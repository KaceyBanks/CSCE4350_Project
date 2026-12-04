import sys

from database import Database


def main():
    """Process database commands from standard input."""
    db = Database()

    for line in sys.stdin:
        parts = line.strip().split()

        if not parts:
            continue

        command = parts[0].upper()

        if command == "SET" and len(parts) == 3:
            print(db.set(parts[1], parts[2]), flush=True)

        elif command == "GET" and len(parts) == 2:
            value = db.get(parts[1])

            if value is None:
                print("NULL", flush=True)
            else:
                print(value, flush=True)

        elif command == "DEL" and len(parts) == 2:
            print(db.delete(parts[1]), flush=True)

        elif command == "EXISTS" and len(parts) == 2:
            print(db.exists(parts[1]), flush=True)

        elif command == "EXIT" and len(parts) == 1:
            break

        else:
            print("ERROR", flush=True)


if __name__ == "__main__":
    main()