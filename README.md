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
| `.github/workflows/ci.yml` | Automated GitHub Actions linting and testing |
| `.flake8` | Python linting configuration |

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
| LPOP | `LPOP key` | Removes and returns the first item of a list |
| RPOP | `RPOP key` | Removes and returns the last item of a list |

## Command Output Format

The database communicates through standard input and standard output without displaying interactive prompts.

- Successful operations return an appropriate confirmation, value, or integer result.
- Missing keys accessed through `GET` return an empty line.
- `MGET` returns each requested value on a separate line.
- `RANGE` returns sorted keys on separate lines, followed by an `END` marker.
- `RANGE` supports open-ended boundaries using empty quotation marks (`""`).
- `LRANGE` returns list elements on separate lines, followed by an `END` marker.
- `LPOP` and `RPOP` return the removed item or an empty line when the list does not exist.
- Invalid or unsupported commands return `ERROR`.
- `EXIT` terminates the program without additional output.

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

## Continuous Integration

The project uses GitHub Actions to automatically check code quality and execute unit tests when changes are pushed or pull requests are created.

The workflow runs on Ubuntu using Python 3.13 and performs the following checks:

- Python linting using Flake8.
- Automated unit testing using Python's unittest framework.

To run linting locally:

```bash
python -m flake8 .
```

To execute the automated test suite:

```bash
python -m unittest discover -s tests -v
```

The current test suite contains 102 automated tests covering database operations, persistence, transactions, crash recovery, expiration, and edge cases.

## Gradebot Evaluation

The project was evaluated using the official CSCE 4350 Gradebot grading client.

Gradebot release page:
https://github.com/jh125486/CSCE4350_gradebot/releases

The project can be evaluated using the following command from the Gradebot executable directory:

```bash
gradebot project-1 --dir="path/to/project" --run="python main.py"
```

The project achieved a score of 99.25%, passing all functional tests, repository checks, continuous integration checks, and test-presence requirements.

## Limitations

The custom index uses linear searches, which may become slower as the database grows. The append-only storage file also grows as operations are performed.

The database is designed for single-process command-line operation and does not implement concurrent client connections.
