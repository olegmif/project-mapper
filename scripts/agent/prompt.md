Split the task in docs/tasks/TASK-015.002.md into two tasks to be executed in parallel by two independent developers.

One developer will write the implementation, the other will write the tests.

Requirements:
- Both tasks must be self-contained.
- Neither task may depend on the completion of the other.
- Include the complete public interface and functional requirements in both tasks.
- Preserve all original requirements, constraints, and test scenarios.
- Developers must not modify the same files.
- The test developer may read the existing implementation but must not modify it.
- Tests must verify the specified behavior, not the current implementation.
- New tests may fail until the implementation is merged. Do not weaken tests to make them pass.
- Existing tests must pass after implementation.
- All tests must pass after merging both tasks.
- Preserve the original task document format.
- Do not implement the tasks. Only produce the two task documents.
