# CSCE4350 Project – Persistent Key-Value Database

**Author:** Kacey Banks  
**Course:** CSCE 4350.401  
**Language:** Python 3 

## Project Overview

This project implements a persistent key-value database that supports string operations, hashes, lists, counters, expiration times, range queries, and transactions. The database accepts commands through standard input and returns results through standard output.

The database uses an append-only storage file and a custom in-memory index implemented without Python dictionaries or built-in maps as the database index.

## Project Structure

| File | Description |
|---|---|
| `main.py` | Command parsing and input/output handling |
| `database.py` | Database operations and transaction management |
| `index.py` | Custom in-memory index |
| `storage.py` | Persistent storage and crash recovery |
| `tests/test_index.py` | Index unit tests |
| `tests/test_storage.py` | Storage unit tests |
| `tests/test_database.py` | Database unit tests |
| `data.db` | Automatically generated persistent storage file |
| `README.md` | Project documentation |

## Requirements

- Python 3
- Git for version control
- No external Python libraries are required to run the database.

## Running the Database

From the project directory, run:

```bash
python main.py
```

On Linux systems, Python may be invoked using:

```bash
python3 main.py
```

Enter one database command per line. Use `EXIT` to close the program.

## Supported Commands

| Command | Syntax | Description |
|---|---|---|
| SET | `SET key value` | Stores a value |
| GET | `GET key` | Retrieves a value |
| EXIT | `EXIT` | Closes the program |
| DEL | `DEL key` | Deletes a key |
| EXISTS | `EXISTS key` | Checks whether a key exists |
| MSET | `MSET key1 value1 key2 value2` | Stores multiple values |
| MGET | `MGET key1 key2` | Retrieves multiple values |
| EXPIRE | `EXPIRE key seconds` | Sets a key expiration time |
| TTL | `TTL key` | Returns the remaining expiration time |
| RANGE | `RANGE start end` | Returns sorted keys within a range |
| BEGIN | `BEGIN` | Starts a transaction |
| COMMIT | `COMMIT` | Saves transaction changes |
| ABORT | `ABORT` | Discards transaction changes |
| HSET | `HSET hash field value` | Stores a hash field |
| HGET | `HGET hash field` | Retrieves a hash field |
| HGETALL | `HGETALL hash` | Retrieves all hash fields and values |
| LPUSH | `LPUSH key value` | Inserts a value at the beginning of a list |
| RPUSH | `RPUSH key value` | Inserts a value at the end of a list |
| LRANGE | `LRANGE key start end` | Retrieves a range of list values |
| INCR | `INCR key` | Increases an integer value by one |
| DECR | `DECR key` | Decreases an integer value by one |
| FLUSHDB | `FLUSHDB` | Removes all database entries |

## Example Usage

```text
SET name Alice
OK
GET name
Alice
SET counter 10
OK
INCR counter
11
BEGIN
OK
SET name Bob
OK
ABORT
OK
GET name
Alice
EXIT
```

## Index Implementation

The database uses a custom index implemented with Python lists containing key-value pairs. The index supports insertion, retrieval, updating, deletion, and existence checks.

When an existing key is updated, the latest value replaces the previous value. This follows the last-write-wins principle.

The index uses linear searches rather than a built-in hash map.

## Persistent Storage

Database modifications are recorded in an append-only file named `data.db`. Each operation is stored as a JSON record.

When the program starts, it replays stored operations to reconstruct the in-memory index. Previously committed data remains available after restarting the program.

The storage system flushes and synchronizes writes to disk. During recovery, incomplete trailing records are removed while complete records are preserved.

## Transaction Management

Transactions allow multiple database operations to be grouped together.

- `BEGIN` creates a backup of the current database state.
- `COMMIT` persists buffered operations as a single transaction record.
- `ABORT` restores the previous database state.

Uncommitted transaction changes are not written to persistent storage.

## Expiration Management

The database stores expiration timestamps in a separate custom index. Expired keys are removed when accessed or detected during startup recovery.

Expiration timestamps are persisted so that expiration behavior continues across program restarts.

## Testing

Run the automated unit tests using:

```bash
python -m unittest discover -s tests -v
```

The test suite covers:

- Custom index operations
- Persistent storage
- Basic database commands
- Multiple-key operations
- Expiration and range queries
- Transaction commits and rollbacks
- Hash operations
- List operations
- Counter operations
- Database clearing
- Incomplete-record recovery
- Mixed data type handling

## Limitations

The custom index uses linear searches, which may become slower as the database grows. The append-only storage file also grows as operations are performed.

The database is designed for single-process command-line operation and does not implement concurrent client connections. 