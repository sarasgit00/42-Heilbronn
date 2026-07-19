*This project has been created as part of the 42 curriculum by sabo-gla.*

## Description
Codexion is a multi-threaded concurrency simulation modeled after the classic "Dining Philosophers" problem, adapted for a modern collaborative co-working hub. A group of coders sits at a circular desk sharing a limited number of hardware USB dongles. Each coder is represented by an independent POSIX thread and must continuously cycle through three sequential states: compiling, debugging, and refactoring.

To compile their quantum code, a coder must simultaneously acquire both the left and right USB dongles assigned to their workstation. After compiling, dongles enter a mandatory cooldown period before they can be acquired again. The program simulates strict resource arbitration using either a First-In-First-Out (FIFO) or an Earliest Deadline First (EDF) scheduling policy. The goal is to coordinate thread access to shared resources efficiently, prevent deadlocks, ensure fair access, and prevent any coder from burning out before the required compilation target is met.

---

## Instructions

### Compilation
The project includes a standard `Makefile` that compiles the C source files without unnecessary relinking. Run the following command at the root of the repository to build the binary using the mandatory compiler flags (`-Wall -Wextra -Werror -pthread`):

```bash
make
```

### Execution
The program requires exactly 8 mandatory arguments in the following order:

```bash
./codexion <number_of_coders> <time_to_burnout> <time_to_compile> <time_to_debug> <time_to_refactor> <number_of_compiles_required> <dongle_cooldown> <scheduler>
```

* **`number_of_coders`**: The number of coders and USB dongles sitting at the desk.
* **`time_to_burnout`**: Time in milliseconds a coder can survive without starting a new compile before burning out.
* **`time_to_compile`**: Time in milliseconds required to compile code while holding two dongles.
* **`time_to_debug`**: Time in milliseconds spent debugging after releasing dongles.
* **`time_to_refactor`**: Time in milliseconds spent refactoring before attempting to compile again.
* **`number_of_compiles_required`**: Target number of compiles each coder must reach for the simulation to stop successfully.
* **`dongle_cooldown`**: Mandatory cooldown delay in milliseconds before a released dongle can be acquired again.
* **`scheduler`**: The resource arbitration policy, which must be set to either `fifo` or `edf`.

### Example Usage
To run a simulation with 4 coders under FIFO scheduling:

```bash
./codexion 4 800 200 200 200 5 10 fifo
```

To run a stress test with 5 coders under Earliest Deadline First (EDF) scheduling:

```bash
./codexion 5 800 200 200 200 7 10 edf
```

---

## Resources

### Reference Documentation & Theory
* **POSIX Threads:** Standard C library documentation for `<pthread.h>`, focusing on thread lifecycle (`pthread_create`, `pthread_join`) and synchronization primitives.
* **Concurrency & Deadlock Theory:** Dijkstra's Dining Philosophers problem and Coffman's four conditions for deadlock (Mutual Exclusion, Hold and Wait, No Preemption, and Circular Wait).
* **Real-Time Scheduling Theory:** Principles of Earliest Deadline First (EDF) dynamic priority scheduling in operating systems and resource allocation.

### AI Usage
Artificial Intelligence tools were utilized during the development of this project for specific, targeted tasks to assist workflow and verification:
* **Memory Management & Valgrind Analysis:** Assisting in interpreting Valgrind heap execution traces to ensure zero memory leaks and clean destruction of mutexes and condition variables.
* **Norminette Refactoring:** Restructuring complex variable declarations, tab alignments, and line-length limits to ensure 100% compliance with the strict 42 C coding standard without altering logic.
* **Test Case Verification:** Helping calculate exact mathematical bounds for cycle durations (`time_to_compile + time_to_debug + time_to_refactor`) to construct feasible vs. inevitable-burnout test commands for defense preparation.
* **Documentation & Formatting:** Assisting with the structural organization, professional Markdown formatting, and clear English wording of this README file to ensure all technical and theoretical requirements are presented cleanly.


---

## Blocking cases handled

### Deadlock Prevention & Coffman's Conditions
Deadlocks occur when threads wait indefinitely for resources held by each other in a circular chain. This project actively breaks Coffman's "Circular Wait" and "Hold and Wait" conditions using two strict techniques:
1. **Resource Ordering:** When acquiring dongles, coders always attempt to lock the dongle with the lower index first before locking the higher index. This eliminates circular wait dependencies across the circular desk.
2. **Start-Time Staggering:** Even-indexed coders are delayed by 1 millisecond at simulation start (`usleep(1000)`). This prevents an immediate startup gridlock where every coder grabs one dongle simultaneously and waits indefinitely for the second.

### Starvation Prevention
Under high resource contention, certain coders could be continuously bypassed by faster threads. To prevent starvation, every dongle maintains an internal priority queue (`t_line`). When multiple coders request the same dongle, access is strictly granted based on the active scheduler:
* Under `fifo`, requests are served strictly by arrival timestamp.
* Under `edf`, the priority queue elevates the coder with the earliest impending burnout deadline (`last_compile_start + time_to_burnout`), ensuring vulnerable threads get immediate access to prevent failure. When deadlines tie, the scheduler prefers the coder with the higher coder ID (`dev_id`).

### Cooldown Handling
When a coder releases a dongle, its `cooldown_until` timestamp is updated by adding `dongle_cooldown` to the current system time. If another coder requests that dongle before the cooldown expires, the thread does not busy-wait; instead, it utilizes `pthread_cond_timedwait` to sleep precisely until the cooldown timestamp is reached.

### Precise Burnout Detection
To satisfy the strict requirement of logging burnout within 10ms of occurrence, a dedicated monitor thread (`monitor_run`) continuously tracks coder deadlines. Instead of polling continuously and wasting CPU cycles, the monitor uses `pthread_cond_timedwait` to sleep until the exact timestamp of the earliest expiring coder deadline. If a coder misses their compile window, the monitor flags the simulation as ended (`sim_ended = 1`) and broadcasts a shutdown signal immediately.

### Log Serialization
To guarantee that terminal log output is never mixed up or interleaved across multiple threads, all display operations in `output_state` are protected by a dedicated mutex (`lock_print`). Once a `burned out` message is printed, an internal flag mutes all further logging to preserve output cleanliness.

---

## Thread synchronization mechanisms

### Threading Primitives Used
The simulation relies strictly on allowed POSIX primitives:
* **`pthread_mutex_t`**: Used to enforce mutual exclusion on shared resources.
* **`pthread_cond_t`**: Used as event triggers to wake up sleeping threads when state transitions occur without CPU-heavy busy-waiting.

### Coordination of Shared Resources
1. **USB Dongles (`usb_list`)**: Each dongle structure contains its own `pthread_mutex_t lock` and `pthread_cond_t cond`. A thread must acquire the mutex before checking or modifying the dongle's `owner_index`, cooldown timer, or waiting line.
2. **Global Simulation State (`lock_state`)**: A shared mutex protects all global counters, including coder compilation counts (`count`), coder expiration timestamps (`expiry`), and the global termination flag (`sim_ended`).
3. **Monitor Alerts (`cond_monitor`)**: A condition variable paired with `lock_state` allows the monitor thread to sleep until a coder updates their deadline or finishes their required compiles.

### Race Condition Prevention & Thread-Safe Communication
Race conditions are eliminated by ensuring that no thread reads or writes shared memory without holding the corresponding mutex. When a coder finishes compiling and releases their dongles in `free_usb`, it resets the owner index, updates the cooldown time, and calls `pthread_cond_broadcast(&d->cond)`. This thread-safe event alert immediately wakes up any neighboring coders waiting in the queue for that specific dongle. Similarly, when the monitor detects a burnout, it sets `sim_ended = 1` under a mutex lock and broadcasts to all condition variables, cleanly terminating all active coder threads without memory leaks or crashes.