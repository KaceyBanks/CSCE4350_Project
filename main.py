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
                print("", flush=True)
            elif not isinstance(value, str):
                print("ERROR", flush=True)
            else:
                print(value, flush=True)

        elif command == "DEL" and len(parts) == 2:
            print(db.delete(parts[1]), flush=True)

        elif command == "EXISTS" and len(parts) == 2:
            print(db.exists(parts[1]), flush=True)

        elif command == "MSET" and len(parts) >= 3 and len(parts) % 2 == 1:
            pairs = []

            for i in range(1, len(parts), 2):
                pairs.append([parts[i], parts[i + 1]])

            print(db.mset(pairs), flush=True)

        elif command == "MGET" and len(parts) >= 2:
            values = db.mget(parts[1:])

            for value in values:
                print("" if value is None else value, flush=True)

        elif command == "EXPIRE" and len(parts) == 3:
            try:
                seconds = int(parts[2])
                print(db.expire(parts[1], seconds), flush=True)
            except ValueError:
                print("ERROR", flush=True)

        elif command == "TTL" and len(parts) == 2:
            print(db.ttl(parts[1]), flush=True)

        elif command == "RANGE" and len(parts) == 3:
            start = parts[1].strip('"')
            end = parts[2].strip('"')

            keys = db.range_query(start, end)

            for key in keys:
                print(key, flush=True)

            print("END", flush=True)

        elif command == "BEGIN" and len(parts) == 1:
            print(db.begin(), flush=True)

        elif command == "COMMIT" and len(parts) == 1:
            print(db.commit(), flush=True)

        elif command == "ABORT" and len(parts) == 1:
            print(db.abort(), flush=True)

        elif command == "HSET" and len(parts) == 4:
            print(db.hset(parts[1], parts[2], parts[3]), flush=True)

        elif command == "HGET" and len(parts) == 3:
            value = db.hget(parts[1], parts[2])

            if value is None:
                print("NULL", flush=True)
            else:
                print(value, flush=True)

        elif command == "HGETALL" and len(parts) == 2:
            fields = db.hgetall(parts[1])
            output = [" ".join(field) for field in fields]
            print(" ".join(output), flush=True)

        elif command == "HSET" and len(parts) == 4:
            print(db.hset(parts[1], parts[2], parts[3]), flush=True)

        elif command == "HGET" and len(parts) == 3:
            value = db.hget(parts[1], parts[2])
            print("NULL" if value is None else value, flush=True)

        elif command == "HGETALL" and len(parts) == 2:
            fields = db.hgetall(parts[1])
            output = []

            for key, value in fields:
                output.extend([key, value])

            print(" ".join(output), flush=True)

        elif command == "LPUSH" and len(parts) == 3:
            print(db.lpush(parts[1], parts[2]), flush=True)

        elif command == "RPUSH" and len(parts) == 3:
            print(db.rpush(parts[1], parts[2]), flush=True)

        elif command == "LRANGE" and len(parts) == 4:
            try:
                start = int(parts[2])
                end = int(parts[3])
                values = db.lrange(parts[1], start, end)

                for value in values:
                    print(value, flush=True)

                print("END", flush=True)

            except ValueError:
                print("ERROR", flush=True)

        elif command == "INCR" and len(parts) == 2:
            print(db.incr(parts[1]), flush=True)

        elif command == "DECR" and len(parts) == 2:
            print(db.decr(parts[1]), flush=True)

        elif command == "FLUSHDB" and len(parts) == 1:
            print(db.flushdb(), flush=True)

        elif command == "LPOP" and len(parts) == 2:
            value = db.lpop(parts[1])
            print("" if value is None else value, flush=True)

        elif command == "RPOP" and len(parts) == 2:
            value = db.rpop(parts[1])
            print("" if value is None else value, flush=True)

        elif command == "EXIT" and len(parts) == 1:
            break

        else:
            print("ERROR", flush=True)


if __name__ == "__main__":
    main()
