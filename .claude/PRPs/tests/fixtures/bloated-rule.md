---
paths: ["**/*"]
---

# Development Conventions

This document explains our development conventions and why they exist. Understanding the reasoning
behind each convention will help you make better decisions when writing code for this project.


## Why We Have These Rules

Software engineering is a craft that requires discipline. These conventions exist because of hard-won
experience. When engineers follow consistent patterns, the codebase becomes more maintainable.

## Python Conventions


When writing Python code, you should follow PEP 8 style guidelines. This is the standard Python style guide.
Use type hints for all function parameters and return values because this makes code more readable. Import
statements should be sorted alphabetically using isort. Always prefer f-strings over .format() or % formatting
because f-strings are more readable and performant.

Use `const` for variables that don't change (wait, this is Python not JavaScript — but still, use constants).
Line length should be kept under 88 characters which is the default for Black formatter.

## Go Conventions

When writing Go, follow the official Go style guide. Use `gofmt` for formatting — it enforces the standard.
Error handling should always check errors explicitly. Never use `_` to discard errors silently.
Package names should be lowercase single words.

## Testing

Write tests for all new functionality. Tests should be clear and readable. Test files should be named
with `_test.go` or `test_*.py` suffixes depending on language. Mock external dependencies.


## Git Conventions

Always write meaningful commit messages. Use present tense. Keep lines under 72 characters.
Branch names should use kebab-case with prefixes like feature/, fix/, docs/.

## Code Quality

Write clean, readable code. Follow SOLID principles. Avoid deep nesting. Keep functions small.
Document public APIs. Code review everything before merging.

## Additional Guidelines

- Prefer composition over inheritance
- Use dependency injection
- Keep cyclomatic complexity low
- Remove dead code regularly
- Update documentation when changing behavior

## Summary


Following these conventions creates a better codebase. The team appreciates consistency and the patterns
above help achieve that goal. Apply them judiciously based on context and team agreement.
