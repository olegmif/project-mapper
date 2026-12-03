Split the provided task into exactly two independent Markdown task documents:

1. A task for implementing the functionality.
2. A task for writing tests.

Rules:

- Both tasks must be self-contained and executable independently.
- Preserve the original language.
- Copy the complete public interface and functional requirements into both tasks without modification.
- Preserve all technical constraints and expected behavior.
- Preserve all test scenarios in the testing task.
- The implementation task must not require writing or modifying tests.
- The testing task must not require writing or modifying the implementation.
- Tests must verify the specified behavior, not the current implementation.
- Do not require new tests to pass before the implementation is completed.
- Do not introduce new functional requirements.
- Do not include status, dependencies, allowed file lists, acceptance criteria, or verification commands in either document.
- Do not discard functional requirements that appear in the original acceptance criteria.

Only generate task documents. Do not write implementation code or test code.

Use exactly the two paths provided in the allowed new files list, in the specified order:

- First path: implementation task.
- Second path: testing task.

Return both documents using the required JSON response format. Include exactly two entries in `newFiles`. Keep `edits` empty.
