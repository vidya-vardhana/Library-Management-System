# Library Management System

A command-line Library Management System written in Python, developed and managed on GitLab.

## Features
- **Books:** add, view, search (title/author/ID), update, delete
- **Members:** add, view
- **Loans:** issue and return books
  - 14-day loan period
  - Late fine of Rs 2 per day
  - Max 3 books per member
  - Books on loan cannot be deleted

Data is stored in `library.json`.

## Run
```bash
python3 main.py
```

## Test
```bash
python3 -m unittest -v
```

## CI/CD
- **GitHub:** `.github/workflows/ci.yml` runs lint and tests on every push (see the *Actions* tab).
- **GitLab:** `.gitlab-ci.yml` runs three stages on every push: **lint** (flake8), **test** (unittest), **build** (packages into `dist/`, on `main` only).

## Project structure
| File | Purpose |
|---|---|
| `library_manager.py` | Core logic (books, members, loans, fines, JSON storage) |
| `main.py` | Menu-driven CLI |
| `test_library_manager.py` | Unit tests |
| `.gitlab-ci.yml` | GitLab pipeline |
